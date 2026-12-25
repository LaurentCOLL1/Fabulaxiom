//! TEST-ONLY / OPT-IN: non-migrating inspection of an ALREADY-OPEN fictional RAM source.
//!
//! No on-disk file paths, no Tauri state/IPC, no migrations, no backup output,
//! no private source, no operator authorization. Neither query_only nor total_changes
//! authenticates another process or proves absence of a real SQLite writer.

use rusqlite::{params, Connection, Error, Result};

const FICTIONAL_VERSIONS: [i64; 2] = [6, 7];

#[derive(Debug, PartialEq, Eq)]
struct FictionalReading {
    version: i64,
    invented_event_count: i64,
}

/// Holds ONLY a borrow. No source opener is reachable through this API.
struct PreopenedFictionalReader<'a> {
    source: &'a Connection,
    version: i64,
    change_count_before: i64,
}

fn total_changes(source: &Connection) -> Result<i64> {
    source.query_row("SELECT total_changes()", [], |r| r.get(0))
}

/// Every inspection rechecks query-only, all attached schemas, and the
/// fictional version lineage. No call to database::open_database/migrations.
fn inspect_fictional_ram_source(source: &Connection, version: i64) -> Result<FictionalReading> {
    if !FICTIONAL_VERSIONS.contains(&version) {
        return Err(Error::InvalidQuery);
    }
    inspect_ram_lineage(source, version)
}

// M1.5 used schema version 3. Only the R5 synthetic audit may request
// this prefix. The ordinary fictional reader remains limited to 6 and 7.
#[cfg(test)]
const R5_LINEAGES: [i64; 3] = [3, 6, 7];

#[cfg(test)]
fn inspect_ram_lineage(source: &Connection, version: i64) -> Result<FictionalReading> {
    if !R5_LINEAGES.contains(&version) {
        return Err(Error::InvalidQuery);
    }
    let query_only: i64 = source.query_row("PRAGMA query_only", [], |r| r.get(0))?;
    if query_only != 1 {
        return Err(Error::InvalidQuery);
    }

    let databases = source
        .prepare("PRAGMA database_list")?
        .query_map([], |row| Ok((row.get::<_, String>(1)?, row.get::<_, String>(2)?)))?
        .collect::<Result<Vec<_>>>()?;
    let mut main_count = 0;
    let mut temp_count = 0;
    for (name, path) in databases {
        if !path.is_empty() {
            return Err(Error::InvalidQuery);
        }
        match name.as_str() {
            "main" => main_count += 1,
            "temp" => temp_count += 1,
            _ => return Err(Error::InvalidQuery),
        }
    }
    if main_count != 1 || temp_count > 1 {
        return Err(Error::InvalidQuery);
    }

    let versions = source
        .prepare("SELECT version FROM schema_migrations ORDER BY version")?
        .query_map([], |r| r.get::<_, i64>(0))?
        .collect::<Result<Vec<_>>>()?;
    if versions != (1..=version).collect::<Vec<_>>() {
        return Err(Error::InvalidQuery);
    }
    let integrity: String = source.query_row("PRAGMA integrity_check", [], |r| r.get(0))?;
    let bad_fk: i64 = source.query_row(
        "SELECT count(*) FROM pragma_foreign_key_check", [], |r| r.get(0)
    )?;
    if integrity != "ok" || bad_fk != 0 {
        return Err(Error::InvalidQuery);
    }

    let count: i64 = source.query_row("SELECT count(*) FROM imaginary_events", [], |r| r.get(0))?;
    if count != 1 {
        return Err(Error::InvalidQuery);
    }
    Ok(FictionalReading { version, invented_event_count: count })
}

impl<'a> PreopenedFictionalReader<'a> {
    fn new(source: &'a Connection, version: i64) -> Result<Self> {
        inspect_fictional_ram_source(source, version)?;
        Ok(Self { source, version, change_count_before: total_changes(source)? })
    }

    fn read_again(&self) -> Result<FictionalReading> {
        if total_changes(self.source)? != self.change_count_before {
            return Err(Error::InvalidQuery);
        }
        let reading = inspect_fictional_ram_source(self.source, self.version)?;
        if total_changes(self.source)? != self.change_count_before {
            return Err(Error::InvalidQuery);
        }
        Ok(reading)
    }
}

#[cfg(test)]
fn imagined_connection(version: i64) -> Result<Connection> {
    if !FICTIONAL_VERSIONS.contains(&version) {
        return Err(Error::InvalidQuery);
    }
    build_ram_lineage(version)
}

#[cfg(test)]
fn build_ram_lineage(version: i64) -> Result<Connection> {
    if !R5_LINEAGES.contains(&version) {
        return Err(Error::InvalidQuery);
    }
    let source = Connection::open_in_memory()?;
    source.execute_batch(
        "PRAGMA foreign_keys=ON;
         CREATE TABLE schema_migrations(version INTEGER PRIMARY KEY, name TEXT NOT NULL);
         CREATE TABLE imaginary_events(id INTEGER PRIMARY KEY, description TEXT NOT NULL);
         INSERT INTO imaginary_events VALUES (1, 'completely invented');",
    )?;
    for n in 1..=version {
        source.execute(
            "INSERT INTO schema_migrations VALUES (?1, ?2)",
            params![n, RAM_LINEAGE[(n - 1) as usize]],
        )?;
    }
    source.execute_batch("PRAGMA query_only=ON;")?;
    Ok(source)
}

#[test]
fn toy_01_preopened_v6_reads_without_migration() -> Result<()> {
    let c = imagined_connection(6)?;
    let before = total_changes(&c)?;
    let r = PreopenedFictionalReader::new(&c, 6)?;
    assert_eq!(r.read_again()?, FictionalReading { version: 6, invented_event_count: 1 });
    assert_eq!(total_changes(&c)?, before);
    Ok(())
}

#[test]
fn toy_02_preopened_v7_reads_without_migration() -> Result<()> {
    let c = imagined_connection(7)?;
    let r = PreopenedFictionalReader::new(&c, 7)?;
    assert_eq!(r.read_again()?.version, 7);
    Ok(())
}

#[test]
fn toy_03_wrong_expected_lineage_stops() -> Result<()> {
    let c = imagined_connection(6)?;
    assert!(PreopenedFictionalReader::new(&c, 7).is_err());
    Ok(())
}

#[test]
fn toy_04_unknown_version_stops() -> Result<()> {
    let c = imagined_connection(6)?;
    assert!(PreopenedFictionalReader::new(&c, 8).is_err());
    Ok(())
}

#[test]
fn toy_05_query_only_disabled_stops() -> Result<()> {
    let c = imagined_connection(6)?;
    c.execute_batch("PRAGMA query_only=OFF;")?;
    assert!(PreopenedFictionalReader::new(&c, 6).is_err());
    Ok(())
}

#[test]
fn toy_06_insert_rejected_by_query_only() -> Result<()> {
    let c = imagined_connection(6)?;
    let r = PreopenedFictionalReader::new(&c, 6)?;
    assert!(c.execute("INSERT INTO imaginary_events VALUES (2, 'wrong')", []).is_err());
    assert!(r.read_again().is_ok());
    Ok(())
}

#[test]
fn toy_07_update_and_drop_rejected_by_query_only() -> Result<()> {
    let c = imagined_connection(6)?;
    assert!(c.execute("UPDATE imaginary_events SET description='wrong'", []).is_err());
    assert!(c.execute_batch("DROP TABLE imaginary_events").is_err());
    Ok(())
}

#[cfg(test)]
fn imagined_r5_connection(version: i64) -> Result<Connection> {
    let db = build_ram_lineage(version)?;
    db.execute_batch(
        "PRAGMA query_only=OFF;
         CREATE TABLE app_metadata(key TEXT PRIMARY KEY NOT NULL, value TEXT NOT NULL);
         INSERT INTO app_metadata VALUES ('schema_owner','fictional-fabulaxiom');
         CREATE TABLE imaginary_origin(
            owner TEXT NOT NULL, profile TEXT NOT NULL, database_id TEXT PRIMARY KEY NOT NULL,
            event_id INTEGER NOT NULL REFERENCES imaginary_events(id));
         INSERT INTO imaginary_origin VALUES ('fictional-owner','profile-A','db-A',1);",
    )?;
    db.execute_batch("PRAGMA query_only=ON;")?;
    Ok(db)
}

// M32-022: total_changes alone cannot establish that the schema was untouched.
#[cfg(test)]
#[derive(Debug, PartialEq, Eq)]
struct R5ReadState {
    changes: i64,
    schema_version: i64,
    user_version: i64,
    query_only: i64,
    temp_schema_version: i64,
    read_uncommitted: i64,
    migrations: Vec<(i64, String)>,
    schemas: Vec<String>,
}

#[cfg(test)]
fn r5_read_state(db: &Connection) -> Result<R5ReadState> {
    let migrations = db
        .prepare("SELECT version, name FROM main.schema_migrations ORDER BY version")?
        .query_map([], |r| Ok((r.get(0)?, r.get(1)?)))?
        .collect::<Result<Vec<_>>>()?;
    // Materialize the TEMP schema before recording the list of schemas.
    let temp_schema_version = db.query_row("PRAGMA temp.schema_version", [], |r| r.get(0))?;
    let schemas = db
        .prepare("PRAGMA database_list")?
        .query_map([], |r| r.get(1))?
        .collect::<Result<Vec<_>>>()?;
    Ok(R5ReadState {
        changes: total_changes(db)?,
        schema_version: db.query_row("PRAGMA main.schema_version", [], |r| r.get(0))?,
        user_version: db.query_row("PRAGMA main.user_version", [], |r| r.get(0))?,
        query_only: db.query_row("PRAGMA query_only", [], |r| r.get(0))?,
        temp_schema_version,
        read_uncommitted: db.query_row("PRAGMA read_uncommitted", [], |r| r.get(0))?,
        migrations,
        schemas,
    })
}

#[test]
fn toy_08_unexpected_attached_ram_schema_stops() -> Result<()> {
    let c = imagined_r5_connection(6)?;
    let inspect = |version, id: &str| inspect_r5_fixture(&c, version, "profile-A", id, 1);
    // A valid control rules out refusal due to an incomplete fixture.
    assert_eq!(inspect(6, "db-A")?.version, 6);
    let initial = r5_read_state(&c)?;
    assert!(matches!(inspect(7, "db-A"), Err(Error::InvalidQuery)));
    assert_eq!(r5_read_state(&c)?, initial);
    assert!(matches!(inspect(6, "db-B"), Err(Error::InvalidQuery)));
    assert_eq!(r5_read_state(&c)?, initial);

    // Refusal must not end a transaction owned by the caller.
    c.execute_batch("BEGIN DEFERRED;")?;
    assert!(matches!(inspect(6, "db-A"), Err(Error::InvalidQuery)));
    assert!(!c.is_autocommit());
    assert_eq!(r5_read_state(&c)?, initial);
    c.execute_batch("ROLLBACK;")?;

    c.execute_batch("PRAGMA read_uncommitted=ON;")?;
    let dirty = r5_read_state(&c)?;
    assert!(matches!(inspect(6, "db-A"), Err(Error::InvalidQuery)));
    assert_eq!(r5_read_state(&c)?, dirty);
    assert_eq!(c.query_row("PRAGMA read_uncommitted", [], |r| r.get::<_, i64>(0))?, 1);
    c.execute_batch("PRAGMA read_uncommitted=OFF;")?;

    // A shadow returning exactly the right rows still invalidates admission.
    c.execute_batch("PRAGMA query_only=OFF;
        CREATE TEMP VIEW schema_migrations AS SELECT * FROM main.schema_migrations;
        PRAGMA query_only=ON;")?;
    let shadowed = r5_read_state(&c)?;
    assert!(matches!(inspect(6, "db-A"), Err(Error::InvalidQuery)));
    assert_eq!(r5_read_state(&c)?, shadowed);
    assert_eq!(c.query_row("SELECT count(*) FROM temp.schema_migrations", [],
        |r| r.get::<_, i64>(0))?, 6);
    c.execute_batch("PRAGMA query_only=OFF; DROP VIEW temp.schema_migrations; PRAGMA query_only=ON;")?;
    assert_eq!(inspect(6, "db-A")?.version, 6);

    c.execute_batch("ATTACH DATABASE ':memory:' AS extra;")?;
    let attached = r5_read_state(&c)?;
    assert!(attached.schemas.iter().any(|name| name == "extra"));
    assert!(PreopenedFictionalReader::new(&c, 6).is_err());
    assert!(matches!(inspect(6, "db-A"), Err(Error::InvalidQuery)));
    assert_eq!(r5_read_state(&c)?, attached);
    Ok(())
}

#[test]
fn toy_09_missing_version_row_stops() -> Result<()> {
    let c = imagined_r5_connection(6)?;
    assert_eq!(inspect_r5_fixture(&c, 6, "profile-A", "db-A", 1)?.version, 6);
    c.execute_batch("PRAGMA query_only=OFF; DELETE FROM schema_migrations WHERE version=6; PRAGMA query_only=ON;")?;
    let incomplete = r5_read_state(&c)?;
    assert_eq!(incomplete.migrations.len(), 5);
    assert!(PreopenedFictionalReader::new(&c, 6).is_err());
    assert!(matches!(inspect_r5_fixture(&c, 6, "profile-A", "db-A", 1), Err(Error::InvalidQuery)));
    assert_eq!(r5_read_state(&c)?, incomplete);
    Ok(())
}

#[test]
fn toy_10_same_version_content_rewrite_invalidates_existing_borrow() -> Result<()> {
    let c = imagined_connection(6)?;
    let r = PreopenedFictionalReader::new(&c, 6)?;
    c.execute_batch("PRAGMA query_only=OFF;
      UPDATE imaginary_events SET description='mutated invented data' WHERE id=1;
      PRAGMA query_only=ON;")?;
    assert!(r.read_again().is_err());
    Ok(())
}

#[test]
fn toy_11_disabling_query_only_invalidates_existing_borrow() -> Result<()> {
    let c = imagined_connection(6)?;
    let r = PreopenedFictionalReader::new(&c, 6)?;
    c.execute_batch("PRAGMA query_only=OFF;")?;
    assert!(r.read_again().is_err());
    Ok(())
}

#[test]
fn toy_12_no_invented_source_version_zero() {
    assert!(imagined_connection(0).is_err());
}

#[test]
fn toy_13_late_attached_ram_schema_invalidates_existing_borrow() -> Result<()> {
    let c = imagined_connection(7)?;
    let r = PreopenedFictionalReader::new(&c, 7)?;
    c.execute_batch("ATTACH DATABASE ':memory:' AS extra;")?;
    assert!(r.read_again().is_err());
    Ok(())
}

#[cfg(test)]
fn invented_shared_ram_pair(version: i64) -> Result<(Connection, Connection)> {
    use std::sync::atomic::{AtomicU64, Ordering};
    static NEXT_INVENTED_RAM: AtomicU64 = AtomicU64::new(1);
    let id = NEXT_INVENTED_RAM.fetch_add(1, Ordering::Relaxed);
    // SQLite URI mode=memory keeps both connections OFF DISK. Distinct ID for
    // parallel tests. Never substitute a protected original path or Tauri opener.
    let uri = format!("file:m32-invented-foreign-writer-{id}?mode=memory&cache=shared");
    let flags = rusqlite::OpenFlags::SQLITE_OPEN_READ_WRITE
        | rusqlite::OpenFlags::SQLITE_OPEN_CREATE
        | rusqlite::OpenFlags::SQLITE_OPEN_URI;
    let reader = Connection::open_with_flags(&uri, flags)?;
    reader.execute_batch(
        "CREATE TABLE schema_migrations(version INTEGER PRIMARY KEY);
         CREATE TABLE imaginary_events(id INTEGER PRIMARY KEY, description TEXT NOT NULL);
         INSERT INTO imaginary_events VALUES (1, 'fictitious initial event');",
    )?;
    for n in 1..=version {
        reader.execute("INSERT INTO schema_migrations VALUES (?1)", params![n])?;
    }
    let other_writer = Connection::open_with_flags(&uri, flags)?;
    reader.execute_batch("PRAGMA query_only=ON;")?;
    Ok((reader, other_writer))
}

#[test]
fn toy_14_query_only_and_total_changes_do_not_exclude_independent_writer() -> Result<()> {
    let (reader, other_writer) = invented_shared_ram_pair(6)?;
    let lease = PreopenedFictionalReader::new(&reader, 6)?;
    let initial_changes = total_changes(&reader)?;
    let initial_value: String = reader.query_row(
        "SELECT description FROM imaginary_events WHERE id=1", [], |row| row.get(0),
    )?;
    assert_eq!(initial_value, "fictitious initial event");

    // This independently opened connection updates the same invented RAM DB.
    // query_only is connection-scoped; total_changes is also connection-local.
    other_writer.execute(
        "UPDATE imaginary_events SET description='fictitious external rewrite' WHERE id=1", [],
    )?;
    assert_eq!(total_changes(&reader)?, initial_changes);
    assert_eq!(
        lease.read_again()?,
        FictionalReading { version: 6, invented_event_count: 1 },
    );
    let after: String = reader.query_row(
        "SELECT description FROM imaginary_events WHERE id=1", [], |row| row.get(0),
    )?;
    assert_eq!(after, "fictitious external rewrite");
    assert_ne!(after, initial_value);
    // TEST PASSES by reproducing a SECURITY GAP. This is NOT a real owner,
    // writer absence certificate, protected SQLite inspection or G3 permit.
    Ok(())
}

#[test]
fn toy_15_query_only_guard_can_detect_count_drift_but_not_all_foreign_writes() -> Result<()> {
    let (reader, other_writer) = invented_shared_ram_pair(7)?;
    let lease = PreopenedFictionalReader::new(&reader, 7)?;
    other_writer.execute("DELETE FROM imaginary_events WHERE id=1", [])?;
    assert_eq!(total_changes(&reader)?, 8); // 1 invented event + 7 migration rows
    assert!(lease.read_again().is_err()); // Detects this count drift, not all writes.
    assert_eq!(reader.query_row("PRAGMA query_only", [], |r| r.get::<_, i64>(0))?, 1);
    Ok(())
}


/// TEST-ONLY retrospective invalidation signal for cross-connection commits.
/// This is not an atomic snapshot, writer exclusion, source provenance, or
/// a connection to an operator filesystem. It preserves the original weaker
/// PreopenedFictionalReader for the explicit counterexample in toy_14.
struct VersionedFictionalReader<'a> {
    old_guard: PreopenedFictionalReader<'a>,
    observed_data_version: i64,
}

fn local_data_version(source: &Connection) -> Result<i64> {
    source.query_row("PRAGMA data_version", [], |r| r.get(0))
}

impl<'a> VersionedFictionalReader<'a> {
    fn new(source: &'a Connection, version: i64) -> Result<Self> {
        let before = local_data_version(source)?;
        let old_guard = PreopenedFictionalReader::new(source, version)?;
        // A commit that raced with initialization must not quietly become
        // the trusted initial observation for this test-only guard.
        if local_data_version(source)? != before {
            return Err(Error::InvalidQuery);
        }
        Ok(Self { old_guard, observed_data_version: before })
    }

    fn read_again(&self) -> Result<FictionalReading> {
        // Comparing PRAGMA data_version only from the SAME connection matters.
        if local_data_version(self.old_guard.source)? != self.observed_data_version {
            return Err(Error::InvalidQuery);
        }
        let value = self.old_guard.read_again()?;
        if local_data_version(self.old_guard.source)? != self.observed_data_version {
            return Err(Error::InvalidQuery);
        }
        Ok(value)
    }
}

#[test]
fn toy_16_data_version_rejects_foreign_same_count_rewrite() -> Result<()> {
    let (reader, writer) = invented_shared_ram_pair(6)?;
    let weak = PreopenedFictionalReader::new(&reader, 6)?;
    let stronger = VersionedFictionalReader::new(&reader, 6)?;
    let initial_data_version = local_data_version(&reader)?;
    let initial_changes = total_changes(&reader)?;
    writer.execute("UPDATE imaginary_events SET description='other invented words' WHERE id=1", [])?;

    assert_eq!(total_changes(&reader)?, initial_changes);
    assert_ne!(local_data_version(&reader)?, initial_data_version);
    assert!(weak.read_again().is_ok()); // Historical false negative preserved.
    assert!(stronger.read_again().is_err()); // Catches THIS completed commit.
    Ok(())
}

#[test]
fn toy_17_data_version_detects_fictional_rewrite_and_restore() -> Result<()> {
    let (reader, writer) = invented_shared_ram_pair(7)?;
    let weak = PreopenedFictionalReader::new(&reader, 7)?;
    let stronger = VersionedFictionalReader::new(&reader, 7)?;
    let original: String = reader.query_row(
        "SELECT description FROM imaginary_events WHERE id=1", [], |r| r.get(0)
    )?;
    let version_before = local_data_version(&reader)?;
    writer.execute(
        "UPDATE imaginary_events SET description='ephemeral invented value' WHERE id=1", [],
    )?;
    writer.execute(
        "UPDATE imaginary_events SET description=?1 WHERE id=1", [&original],
    )?;
    let restored: String = reader.query_row(
        "SELECT description FROM imaginary_events WHERE id=1", [], |r| r.get(0)
    )?;

    assert_eq!(restored, original);
    assert!(weak.read_again().is_ok());
    assert_ne!(local_data_version(&reader)?, version_before);
    assert!(stronger.read_again().is_err());
    Ok(())
}

#[test]
fn toy_18_data_version_accepts_unchanged_invented_snapshot() -> Result<()> {
    let (reader, _writer) = invented_shared_ram_pair(6)?;
    let stronger = VersionedFictionalReader::new(&reader, 6)?;
    assert_eq!(
        stronger.read_again()?,
        FictionalReading { version: 6, invented_event_count: 1 },
    );
    assert!(stronger.read_again().is_ok());
    Ok(())
}

#[test]
fn toy_19_data_version_alone_ignores_same_connection_mutation() -> Result<()> {
    let (reader, _writer) = invented_shared_ram_pair(6)?;
    let stronger = VersionedFictionalReader::new(&reader, 6)?;
    let version_before = local_data_version(&reader)?;
    reader.execute_batch(
        "PRAGMA query_only=OFF;
         UPDATE imaginary_events SET description='same connection invented mutation' WHERE id=1;
         PRAGMA query_only=ON;",
    )?;
    assert_eq!(local_data_version(&reader)?, version_before);
    // The older local total_changes guard still rejects this write.
    assert!(stronger.read_again().is_err());
    Ok(())
}


#[test]
fn toy_20_data_version_postflight_is_not_a_future_write_barrier() -> Result<()> {
    let (reader, writer) = invented_shared_ram_pair(6)?;
    let checked = VersionedFictionalReader::new(&reader, 6)?;
    let report = checked.read_again()?;
    assert_eq!(report, FictionalReading { version: 6, invented_event_count: 1 });
    let before = local_data_version(&reader)?;
    // Deterministically commit AFTER the last guard check: no timer or race.
    writer.execute(
        "UPDATE imaginary_events SET description='invented postflight write' WHERE id=1", [],
    )?;
    assert_ne!(local_data_version(&reader)?, before);
    assert!(checked.read_again().is_err());
    // The previously accepted report was not a lease, lock or immutable snapshot.
    assert_eq!(report.invented_event_count, 1);
    Ok(())
}

#[test]
fn toy_21_shared_ram_read_transaction_holds_lock_only_until_release() -> Result<()> {
    let (reader, writer) = invented_shared_ram_pair(7)?;
    let initial_version = local_data_version(&reader)?;
    // In SQLite shared-cache mode a SELECT in this transaction obtains a
    // table read lock. This toy says NOTHING about a general Windows writer
    // exclusion or an actual protected original's journal/OS lock state.
    reader.execute_batch("BEGIN DEFERRED TRANSACTION;")?;
    let original: String = reader.query_row(
        "SELECT description FROM imaginary_events WHERE id=1", [], |r| r.get(0),
    )?;
    assert_eq!(original, "fictitious initial event");
    let blocked = writer.execute(
        "UPDATE imaginary_events SET description='invented concurrent write' WHERE id=1", [],
    ).expect_err("shared-cache read table lock must reject the writer");
    match blocked {
        Error::SqliteFailure(code, _) => {
            assert_eq!(code.code, rusqlite::ErrorCode::DatabaseLocked);
        }
        other => panic!("expected SQLite table-lock failure, got {other:?}"),
    }
    let still_original: String = reader.query_row(
        "SELECT description FROM imaginary_events WHERE id=1", [], |r| r.get(0),
    )?;
    assert_eq!(still_original, original);
    reader.execute_batch("ROLLBACK;")?; // only the invented read transaction
    assert_eq!(writer.execute(
        "UPDATE imaginary_events SET description='invented after-release write' WHERE id=1", [],
    )?, 1);
    let changed: String = reader.query_row(
        "SELECT description FROM imaginary_events WHERE id=1", [], |r| r.get(0),
    )?;
    assert_eq!(changed, "invented after-release write");
    assert_ne!(local_data_version(&reader)?, initial_version);
    Ok(())
}


#[test]
fn toy_22_shared_ram_read_lock_is_table_scoped_not_database_wide() -> Result<()> {
    let (reader, writer) = invented_shared_ram_pair(6)?;
    // This extra table exists ONLY in a disposable, invented shared RAM cache.
    writer.execute_batch(
        "CREATE TABLE imaginary_other_events(id INTEGER PRIMARY KEY, description TEXT NOT NULL);
         INSERT INTO imaginary_other_events VALUES (1, 'invented separate table');",
    )?;
    reader.execute_batch("BEGIN DEFERRED TRANSACTION;")?;
    let observed: String = reader.query_row(
        "SELECT description FROM imaginary_events WHERE id=1", [], |r| r.get(0),
    )?;
    assert_eq!(observed, "fictitious initial event");
    // The reader locked imaginary_events, not every table in the shared cache.
    assert_eq!(writer.execute(
        "UPDATE imaginary_other_events SET description='invented other-table write' WHERE id=1",
        [],
    )?, 1);
    let updated_other: String = writer.query_row(
        "SELECT description FROM imaginary_other_events WHERE id=1", [], |r| r.get(0),
    )?;
    assert_eq!(updated_other, "invented other-table write");
    let blocked = writer.execute(
        "UPDATE imaginary_events SET description='invented locked-table write' WHERE id=1", [],
    ).expect_err("read-locked table must reject concurrent UPDATE in shared cache");
    match blocked {
        Error::SqliteFailure(code, _) => {
            assert_eq!(code.code, rusqlite::ErrorCode::DatabaseLocked);
        }
        other => panic!("expected SQLite table-lock failure, got {other:?}"),
    }
    reader.execute_batch("ROLLBACK;")?;
    Ok(())
}

#[test]
fn toy_23_read_uncommitted_does_not_hold_shared_ram_table_read_lock() -> Result<()> {
    let (reader, writer) = invented_shared_ram_pair(7)?;
    reader.execute_batch("PRAGMA read_uncommitted=ON; BEGIN DEFERRED TRANSACTION;")?;
    let enabled: i64 = reader.query_row("PRAGMA read_uncommitted", [], |r| r.get(0))?;
    assert_eq!(enabled, 1);
    let original: String = reader.query_row(
        "SELECT description FROM imaginary_events WHERE id=1", [], |r| r.get(0),
    )?;
    assert_eq!(original, "fictitious initial event");
    // Unlike toy_21's default isolation, read_uncommitted bypasses the
    // shared-cache table read-lock. This says NOTHING about real Windows files.
    assert_eq!(writer.execute(
        "UPDATE imaginary_events SET description='invented uncommitted-mode write' WHERE id=1",
        [],
    )?, 1);
    let changed: String = reader.query_row(
        "SELECT description FROM imaginary_events WHERE id=1", [], |r| r.get(0),
    )?;
    assert_eq!(changed, "invented uncommitted-mode write");
    reader.execute_batch("ROLLBACK;")?;
    Ok(())
}


#[test]
fn toy_24_read_uncommitted_sees_uncommitted_value_then_rollback() -> Result<()> {
    let (reader, writer) = invented_shared_ram_pair(6)?;
    reader.execute_batch("PRAGMA read_uncommitted=ON;")?;
    let initial_version = local_data_version(&reader)?;
    let original: String = reader.query_row(
        "SELECT description FROM imaginary_events WHERE id=1", [], |r| r.get(0),
    )?;
    assert_eq!(original, "fictitious initial event");
    // ONLY an invented shared-cache RAM connection can see this dirty value.
    writer.execute_batch(
        "BEGIN IMMEDIATE TRANSACTION;
         UPDATE imaginary_events SET description='invented dirty transient value' WHERE id=1;",
    )?;
    let dirty: String = reader.query_row(
        "SELECT description FROM imaginary_events WHERE id=1", [], |r| r.get(0),
    )?;
    assert_eq!(dirty, "invented dirty transient value");
    assert_eq!(local_data_version(&reader)?, initial_version);
    writer.execute_batch("ROLLBACK;")?;
    let restored: String = reader.query_row(
        "SELECT description FROM imaginary_events WHERE id=1", [], |r| r.get(0),
    )?;
    assert_eq!(restored, original);
    assert_eq!(local_data_version(&reader)?, initial_version);
    Ok(())
}

#[test]
fn toy_25_read_uncommitted_observes_rolled_back_cardinality() -> Result<()> {
    let (reader, writer) = invented_shared_ram_pair(7)?;
    reader.execute_batch("PRAGMA read_uncommitted=ON;")?;
    let initial_version = local_data_version(&reader)?;
    let initial_count: i64 = reader.query_row(
        "SELECT count(*) FROM imaginary_events", [], |r| r.get(0),
    )?;
    assert_eq!(initial_count, 1);
    // A dirty, never-committed insert is visible only in this disposable RAM lab.
    writer.execute_batch(
        "BEGIN IMMEDIATE TRANSACTION;
         INSERT INTO imaginary_events VALUES (2, 'invented rolled-back row');",
    )?;
    let uncommitted_count: i64 = reader.query_row(
        "SELECT count(*) FROM imaginary_events", [], |r| r.get(0),
    )?;
    assert_eq!(uncommitted_count, 2);
    assert_eq!(local_data_version(&reader)?, initial_version);
    writer.execute_batch("ROLLBACK;")?;
    let after_rollback: i64 = reader.query_row(
        "SELECT count(*) FROM imaginary_events", [], |r| r.get(0),
    )?;
    assert_eq!(after_rollback, 1);
    assert_eq!(local_data_version(&reader)?, initial_version);
    Ok(())
}


#[test]
fn toy_26_repeated_dirty_read_stable_guards_do_not_prove_commit() -> Result<()> {
    let (reader, writer) = invented_shared_ram_pair(6)?;
    // The invented reader remains read-only; read_uncommitted changes visibility,
    // NOT writer exclusion or the commit status of another RAM connection.
    reader.execute_batch("PRAGMA read_uncommitted=ON;")?;
    let query_only: i64 = reader.query_row("PRAGMA query_only", [], |r| r.get(0))?;
    assert_eq!(query_only, 1);
    let initial_version = local_data_version(&reader)?;
    let initial_changes = total_changes(&reader)?;
    let original: String = reader.query_row(
        "SELECT description FROM imaginary_events WHERE id=1", [], |r| r.get(0),
    )?;
    assert_eq!(original, "fictitious initial event");

    writer.execute_batch(
        "BEGIN IMMEDIATE TRANSACTION;
         UPDATE imaginary_events SET description='invented twice-observed dirty value' WHERE id=1;",
    )?;
    // Two identical source reads and unchanged reader-local metadata still
    // do NOT establish a committed SQLite state or quiescence on real Windows.
    for _sample in 0..2 {
        let observed: String = reader.query_row(
            "SELECT description FROM imaginary_events WHERE id=1", [], |r| r.get(0),
        )?;
        assert_eq!(observed, "invented twice-observed dirty value");
        assert_eq!(local_data_version(&reader)?, initial_version);
        assert_eq!(total_changes(&reader)?, initial_changes);
    }
    writer.execute_batch("ROLLBACK;")?;
    let restored: String = reader.query_row(
        "SELECT description FROM imaginary_events WHERE id=1", [], |r| r.get(0),
    )?;
    assert_eq!(restored, original);
    assert_eq!(local_data_version(&reader)?, initial_version);
    assert_eq!(total_changes(&reader)?, initial_changes);
    Ok(())
}

// M32-021. These labels describe invented RAM history, not executable migrations.
// The expected profile and stable IDs come from the caller, never from the source.
#[cfg(test)]
const RAM_LINEAGE: [&str; 7] = [
    "001_create_app_metadata",
    "002_create_project_hierarchy",
    "003_create_scene_text_revisions",
    "004_create_narrative_entity_registry",
    "005_create_narrative_fact_provenance",
    "006_create_human_fact_review_log",
    "fictional-chronology-extension",
];

// This allow-list is deliberately exact for the tiny RAM schema. Do not
// resolve an application object before ruling out views and TEMP shadows.
// Matching DDL alone does not authenticate a source or a durable history.
#[cfg(test)]
fn r5_schema_matches(db: &Connection) -> Result<bool> {
    let query_only: i64 = db.query_row("PRAGMA query_only", [], |r| r.get(0))?;
    let dirty: i64 = db.query_row("PRAGMA read_uncommitted", [], |r| r.get(0))?;
    let user_version: i64 = db.query_row("PRAGMA main.user_version", [], |r| r.get(0))?;
    if query_only != 1 || dirty != 0 || user_version != 0 {
        return Ok(false);
    }
    let shadow: bool = db.query_row(
        "SELECT EXISTS(SELECT 1 FROM temp.sqlite_schema)", [], |r| r.get(0),
    )?;
    if shadow {
        return Ok(false);
    }
    let mut statement = db.prepare(
        "SELECT type, name, sql FROM main.sqlite_schema
         WHERE name NOT GLOB 'sqlite_*' ORDER BY name",
    )?;
    let mut rows = statement.query([])?;
    for (name, ddl) in [
        ("app_metadata", "CREATE TABLE app_metadata(key TEXT PRIMARY KEY NOT NULL, value TEXT NOT NULL)"),
        ("imaginary_events", "CREATE TABLE imaginary_events(id INTEGER PRIMARY KEY, description TEXT NOT NULL)"),
        ("imaginary_origin", "CREATE TABLE imaginary_origin(
            owner TEXT NOT NULL, profile TEXT NOT NULL, database_id TEXT PRIMARY KEY NOT NULL,
            event_id INTEGER NOT NULL REFERENCES imaginary_events(id))"),
        ("schema_migrations", "CREATE TABLE schema_migrations(version INTEGER PRIMARY KEY, name TEXT NOT NULL)"),
    ] {
        let Some(row) = rows.next()? else { return Ok(false); };
        if row.get::<_, String>(0)? != "table" || row.get::<_, String>(1)? != name
            || row.get::<_, String>(2)? != ddl
        {
            return Ok(false);
        }
    }
    Ok(rows.next()?.is_none())
}

#[cfg(test)]
fn inspect_r5_fixture(
    source: &Connection,
    version: i64,
    profile: &str,
    database_id: &str,
    event_id: i64,
) -> Result<FictionalReading> {
    if !source.is_autocommit() {
        return Err(Error::InvalidQuery);
    }
    if !R5_LINEAGES.contains(&version) || !r5_schema_matches(source)? {
        return Err(Error::InvalidQuery);
    }
    let reading = inspect_ram_lineage(source, version)?;
    let fk: i64 = source.query_row("PRAGMA foreign_keys", [], |r| r.get(0))?;
    let journal: String = source.query_row("PRAGMA main.journal_mode", [], |r| r.get(0))?;
    if fk != 1 || journal != "memory" {
        return Err(Error::InvalidQuery);
    }

    let names = source
        .prepare("SELECT name FROM main.schema_migrations ORDER BY version")?
        .query_map([], |r| r.get::<_, String>(0))?
        .collect::<Result<Vec<_>>>()?;
    // The existing reader already requires the exact numeric sequence and version 6 or 7.
    if !names.iter().map(String::as_str).eq(RAM_LINEAGE[..version as usize].iter().copied()) {
        return Err(Error::InvalidQuery);
    }
    let bound: bool = source.query_row(
        "SELECT (SELECT count(*) FROM main.app_metadata) = 1
            AND EXISTS (SELECT 1 FROM main.app_metadata
                        WHERE key='schema_owner' AND value='fictional-fabulaxiom')
            AND (SELECT count(*) FROM main.imaginary_origin) = 1
            AND EXISTS (SELECT 1 FROM main.imaginary_origin AS o
                        JOIN main.imaginary_events AS e ON e.id = o.event_id
                        WHERE o.owner = 'fictional-owner' AND o.profile = ?1
                          AND o.database_id = ?2 AND e.id = ?3)
            AND EXISTS (SELECT 1 FROM pragma_foreign_key_list('imaginary_origin', 'main')
                        WHERE [table]='imaginary_events' AND [from]='event_id' AND [to]='id')",
        params![profile, database_id, event_id],
        |r| r.get(0),
    )?;
    if !bound {
        return Err(Error::InvalidQuery);
    }
    Ok(reading)
}

#[test]
fn m32_r5_intact_ram_database_requires_independent_profile_and_lineage() -> Result<()> {
    for version in R5_LINEAGES {
        for (case, mutation) in [
            ("baseline", ""),
            ("schema owner", "UPDATE app_metadata SET value='other';"),
            ("ambiguous version", "PRAGMA user_version=9;"),
            ("migration view", "ALTER TABLE schema_migrations RENAME TO stored_migrations;
                CREATE VIEW schema_migrations AS SELECT * FROM stored_migrations;"),
            ("origin without key", "ALTER TABLE imaginary_origin RENAME TO old_origin;
                CREATE TABLE imaginary_origin(
                    owner TEXT NOT NULL, profile TEXT NOT NULL, database_id TEXT NOT NULL,
                    event_id INTEGER NOT NULL REFERENCES imaginary_events(id));
                INSERT INTO imaginary_origin SELECT * FROM old_origin;
                DROP TABLE old_origin;"),
            ("owner", "UPDATE imaginary_origin SET owner='other';"),
            ("profile", "UPDATE imaginary_origin SET profile='other';"),
            ("database id", "UPDATE imaginary_origin SET database_id='other';"),
            ("event key", "UPDATE imaginary_events SET id=2; UPDATE imaginary_origin SET event_id=2;"),
            ("lineage", "UPDATE schema_migrations SET name='other' WHERE version=3;"),
            ("missing step", "DELETE FROM schema_migrations WHERE version=3;"),
            ("orphan", "UPDATE imaginary_origin SET event_id=2;"),
            ("foreign keys disabled", "PRAGMA foreign_keys=OFF;"),
            ("unknown journal", "PRAGMA journal_mode=OFF;"),
        ] {
            let db = imagined_r5_connection(version)?;
            db.execute_batch("PRAGMA query_only=OFF;")?;
            if matches!(case, "event key" | "orphan") {
                db.execute_batch("PRAGMA foreign_keys=OFF;")?;
            }
            if case == "unknown journal" {
                let mode: String = db.query_row(mutation, [], |r| r.get(0))?;
                assert_eq!(mode, "off");
            } else if !mutation.is_empty() {
                db.execute_batch(mutation)?;
            }
            if matches!(case, "event key" | "orphan") {
                db.execute_batch("PRAGMA foreign_keys=ON;")?;
            }
            db.execute_batch("PRAGMA query_only=ON;")?;
            let integrity: String = db.query_row("PRAGMA main.integrity_check", [], |r| r.get(0))?;
            assert_eq!(integrity, "ok", "{case} at {version}");
            if version == 3 && case == "baseline" {
                assert!(PreopenedFictionalReader::new(&db, 3).is_err());
            }
            let before = r5_read_state(&db)?;
            let result = inspect_r5_fixture(&db, version, "profile-A", "db-A", 1);
            if case == "baseline" {
                assert_eq!(result?.version, version);
            } else {
                assert!(matches!(result, Err(Error::InvalidQuery)), "{case} at {version}");
            }
            assert_eq!(r5_read_state(&db)?, before, "{case} at {version}");
        }
    }
    Ok(())
}

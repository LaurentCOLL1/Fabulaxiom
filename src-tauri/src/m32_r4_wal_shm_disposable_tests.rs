//! R4 stock Win32 SQLite VFS reference ONLY: a fresh disposable %TEMP% fixture.
//! NOT the preopened R3 VFS, xShm* admission, operator data or runtime writer.
use rusqlite::{Connection, OpenFlags, TransactionState};
use std::{
    ffi::c_void, fs::{self, File, OpenOptions},
    os::windows::{fs::OpenOptionsExt, io::AsRawHandle},
    path::{Path, PathBuf}, process,
    sync::atomic::{AtomicUsize, Ordering},
    time::{SystemTime, UNIX_EPOCH},
};
const PREFIX: &str = "fabulaxiom-r4-default-win32-fixture-";
type Identity = (u64, [u8; 16]);
#[repr(C)] struct FileIdInfo { volume: u64, id: [u8; 16] }
#[link(name="kernel32")]
unsafe extern "system" {
    fn GetFileInformationByHandleEx(file:*mut c_void,class:i32,info:*mut c_void,size:u32)->i32;
    fn CreateFileMappingW(file:*mut c_void, attr:*mut c_void, protect:u32, hi:u32, lo:u32, name:*const u16)->*mut c_void;
    fn MapViewOfFile(mapping:*mut c_void, access:u32, hi:u32, lo:u32, bytes:usize)->*mut c_void;
    fn UnmapViewOfFile(view:*const c_void)->i32;
    fn CloseHandle(h:*mut c_void)->i32;
}
struct OwnedFixture(PathBuf);
impl OwnedFixture {
    fn new()->Self {
        static SEQ:AtomicUsize=AtomicUsize::new(0);
        let tick=SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_nanos();
        let root=std::env::temp_dir().join(format!("{PREFIX}{}-{tick}-{}",
            process::id(),SEQ.fetch_add(1,Ordering::Relaxed)));
        fs::create_dir(&root).expect("create new fixture root");
        Self(root)
    }
    fn main(&self)->PathBuf {self.0.join("invented.sqlite3")}
    fn sidecar(&self,suffix:&str)->PathBuf {self.0.join(format!("invented.sqlite3{suffix}"))}
    fn create_fresh_main(&self) {
        let file=OpenOptions::new().read(true).write(true).create_new(true)
            .open(self.main()).expect("CREATE_NEW only in new fixture root");
        drop(file);
    }
}
impl Drop for OwnedFixture {
    fn drop(&mut self) {
        assert!(self.0.starts_with(std::env::temp_dir()));
        assert!(self.0.file_name().unwrap().to_string_lossy().starts_with(PREFIX));
        fs::remove_dir_all(&self.0).expect("remove only owned fixture");
    }
}
fn held_identity(file:&File)->Identity {
    let mut info=std::mem::MaybeUninit::<FileIdInfo>::uninit();
    let ok=unsafe{GetFileInformationByHandleEx(file.as_raw_handle().cast(),0x12,
        info.as_mut_ptr().cast(),std::mem::size_of::<FileIdInfo>() as u32)};
    assert_ne!(ok,0,"FileId128 must be observable");
    let info=unsafe{info.assume_init()};
    (info.volume,info.id)
}
fn hold_read(path:&Path)->File {
    OpenOptions::new().read(true).share_mode(1|2|4)
        .open(path).expect("CI-owned file only")
}
fn pinned_identity(path:&Path)->Identity {
    held_identity(&hold_read(path))
}

// External read-only view of a live SQLite-created disposable SHM.
// NOT the opaque mapping privately owned by SQLite xShmMap. No concurrent
// calls while sampling the header; this is not a WAL-index consistency proof.
struct LiveShmView {
    held: File,
    identity: Identity,
    mapping: *mut c_void,
    view: *mut c_void,
}
impl LiveShmView {
    fn open(shm: &Path) -> Self {
        let held = hold_read(shm);
        assert!(held.metadata().unwrap().len() >= 136);
        let identity = held_identity(&held);
        let mapping = unsafe { CreateFileMappingW(held.as_raw_handle().cast(),
            std::ptr::null_mut(), 0x02, 0, 0, std::ptr::null()) };
        assert!(!mapping.is_null(), "PAGE_READONLY mapping on held fixture SHM");
        let view = unsafe { MapViewOfFile(mapping, 0x0004, 0, 0, 136) };
        if view.is_null() {
            assert_ne!(unsafe { CloseHandle(mapping) }, 0);
            panic!("FILE_MAP_READ on live WAL-index");
        }
        Self { held, identity, mapping, view }
    }
    fn observe(&self, shm: &Path) {
        assert_eq!(held_identity(&self.held), self.identity);
        assert_eq!(pinned_identity(shm), self.identity);
        let version = unsafe { std::ptr::read_volatile(self.view.cast::<u32>()) };
        let copy_version = unsafe {
            std::ptr::read_volatile(self.view.cast::<u8>().add(48).cast::<u32>())
        };
        let is_init = unsafe { std::ptr::read_volatile(self.view.cast::<u8>().add(12)) };
        assert_eq!(version, 3_007_000);
        assert_eq!(copy_version, 3_007_000);
        assert_eq!(is_init, 1);
    }
    fn release(mut self) {
        let unmap = unsafe { UnmapViewOfFile(self.view) };
        if unmap != 0 { self.view = std::ptr::null_mut(); }
        let close = unsafe { CloseHandle(self.mapping) };
        if close != 0 { self.mapping = std::ptr::null_mut(); }
        assert_ne!(unmap, 0, "external view released");
        assert_ne!(close, 0, "external mapping handle released");
        assert_eq!(held_identity(&self.held), self.identity);
    }
}
impl Drop for LiveShmView {
    fn drop(&mut self) {
        if !self.view.is_null() { unsafe { UnmapViewOfFile(self.view) }; }
        if !self.mapping.is_null() { unsafe { CloseHandle(self.mapping) }; }
    }
}

// A successful close can implicitly roll back work. Check the transaction
// state first and require the close result on this same owned connection.
fn close_idle(connection: Connection) {
    assert!(connection.is_autocommit());
    assert_eq!(
        connection.transaction_state::<&str>(None).unwrap(),
        TransactionState::None
    );
    connection.close().expect("explicit disposable SQLite close");
}

// Separate fresh DELETE-mode fixture; not a hot journal or crash/recovery.
fn observe_rollback_journal_identity_disposable() {
    let owned = OwnedFixture::new();
    owned.create_fresh_main();
    let main = owned.main();
    let journal = owned.sidecar("-journal");
    let db = Connection::open(&main).unwrap();
    let mode: String = db.query_row("PRAGMA journal_mode=DELETE", [], |r| r.get(0)).unwrap();
    assert_eq!(mode.to_ascii_lowercase(), "delete");
    let locking: String = db.query_row("PRAGMA locking_mode=NORMAL", [], |r| r.get(0)).unwrap();
    assert_eq!(locking.to_ascii_lowercase(), "normal");
    db.execute_batch("CREATE TABLE invented_journal (value INTEGER NOT NULL);
        INSERT INTO invented_journal VALUES (41);").unwrap();
    assert!(!journal.exists());
    let held_main = hold_read(&main);
    let main_id = held_identity(&held_main);
    db.execute_batch("BEGIN IMMEDIATE; UPDATE invented_journal SET value=42;").unwrap();
    assert_eq!(db.transaction_state(Some("main")).unwrap(), TransactionState::Write);
    let held_journal = hold_read(&journal);
    assert!(held_journal.metadata().unwrap().len() > 0);
    let journal_id = held_identity(&held_journal);
    assert_ne!(main_id, journal_id, "rollback journal is a distinct native object");
    assert_eq!(pinned_identity(&journal), journal_id);
    assert_eq!(held_identity(&held_main), main_id);
    assert_eq!(pinned_identity(&main), main_id);
    assert_eq!(db.query_row("SELECT value FROM invented_journal", [], |r| r.get::<_, i64>(0)).unwrap(), 42);
    assert_eq!(held_identity(&held_journal), journal_id);
    assert_eq!(pinned_identity(&journal), journal_id);
    assert!(!owned.sidecar("-wal").exists());
    assert!(!owned.sidecar("-shm").exists());
    // Release observer before SQLite deletes the journal on normal rollback.
    drop(held_journal);
    db.execute_batch("ROLLBACK;").unwrap();
    assert_eq!(db.query_row("SELECT value FROM invented_journal", [], |r| r.get::<_, i64>(0)).unwrap(), 41);
    assert!(!journal.exists(), "DELETE-mode rollback removes its journal");
    assert_eq!(held_identity(&held_main), main_id);
    drop(held_main);
    close_idle(db);
    assert!(!owned.sidecar("-wal").exists());
    assert!(!owned.sidecar("-shm").exists());
}

// Compare the engine behind the already-open fixture with the upstream
// 3.53.2 release, not with a version inferred from the Rust package name.
// This identifies the reported SQLite source, not a database or binary.
pub(crate) fn assert_fixture_sqlite_source(db: &Connection) {
    const SOURCE: &str = concat!(
        "2026-06-03 19:12:13 ",
        "d6e03d8c777cfa2d35e3b60d8ec3e0187f3e9f99d8e2ee9cac695fd6fcdf1a24"
    );
    let (version, source): (String, String) = db
        .query_row("SELECT sqlite_version(), sqlite_source_id()", [], |row| {
            Ok((row.get(0)?, row.get(1)?))
        })
        .expect("SQLite source on the disposable connection");
    assert_eq!(version, "3.53.2");
    assert_eq!(source, SOURCE);
    assert_eq!(rusqlite::version_number(), 3_053_002);
}

#[test]
fn m32_r4_default_win32_wal_shm_sidecar_identity_and_reader_snapshot_disposable() {
    let owned=OwnedFixture::new();
    owned.create_fresh_main();
    let main=owned.main();
    let wal=owned.sidecar("-wal");
    let shm=owned.sidecar("-shm");
    // All test-only SQLite reads and writes use the stock Win32 VFS.
    let writer=Connection::open(&main).expect("fresh test-only SQLite writer");
    let mode:String=writer.query_row("PRAGMA journal_mode=WAL",[],|r|r.get(0)).unwrap();
    assert_eq!(mode.to_ascii_lowercase(),"wal");
    assert_fixture_sqlite_source(&writer);
    // Observe the effective setting after switching to WAL. Do not set it
    // here or infer that a power interruption has been exercised.
    let sync: i64 = writer.query_row("PRAGMA main.synchronous", [], |row| row.get(0)).unwrap();
    assert_eq!(sync, 2, "expected FULL on the disposable WAL connection");
    writer.execute_batch("PRAGMA wal_autocheckpoint=0;
        CREATE TABLE invented_r4 (value INTEGER NOT NULL);
        INSERT INTO invented_r4(value) VALUES (1);").unwrap();
    let reader=Connection::open_with_flags(&main,OpenFlags::SQLITE_OPEN_READ_ONLY)
        .expect("test-only WAL reader");
    reader.execute_batch("BEGIN").unwrap();
    let first:i64=reader.query_row("SELECT COUNT(*) FROM invented_r4",[],|r|r.get(0)).unwrap();
    assert_eq!(first,1);
    let held_main=hold_read(&main);
    let held_wal=hold_read(&wal);
    let main_id=held_identity(&held_main);
    let wal_id=held_identity(&held_wal);
    let live=LiveShmView::open(&shm);
    let shm_id=live.identity;
    assert_ne!(main_id,wal_id);
    assert_ne!(main_id,shm_id);
    assert_ne!(wal_id,shm_id);
    live.observe(&shm);
    writer.execute("INSERT INTO invented_r4(value) VALUES (2)",[]).unwrap();
    live.observe(&shm);
    // PASSIVE can succeed without reaching the last frame while this reader
    // holds its earlier snapshot. The third column is a cumulative count.
    let passive = || -> (i64, i64, i64) {
        writer
            .query_row("PRAGMA main.wal_checkpoint(PASSIVE)", [], |row| {
                Ok((row.get(0)?, row.get(1)?, row.get(2)?))
            })
            .expect("passive checkpoint of the disposable WAL")
    };
    assert_eq!(reader.transaction_state(Some("main")).unwrap(), TransactionState::Read);
    let (busy, total, done) = passive();
    assert_eq!(busy, 0);
    assert!(
        total > 0 && done >= 0 && done < total,
        "expected incomplete checkpoint with old reader, got {done}/{total}"
    );
    let old:i64=reader.query_row("SELECT COUNT(*) FROM invented_r4",[],|r|r.get(0)).unwrap();
    assert_eq!(old,1,"reader end-mark must remain unchanged after writer commit");
    let writer_count:i64=writer.query_row("SELECT COUNT(*) FROM invented_r4",[],|r|r.get(0)).unwrap();
    assert_eq!(writer_count,2);
    assert!(fs::metadata(&wal).unwrap().len()>0);
    assert!(fs::metadata(&shm).unwrap().len()>0);
    assert_eq!(held_identity(&held_main),main_id);
    assert_eq!(held_identity(&held_wal),wal_id);
    assert_eq!(pinned_identity(&main),main_id);
    assert_eq!(pinned_identity(&wal),wal_id);
    assert_eq!(pinned_identity(&shm),shm_id);
    assert_ne!(main_id,wal_id);
    assert_ne!(main_id,shm_id);
    assert_ne!(wal_id,shm_id);
    live.observe(&shm);
    reader.execute_batch("COMMIT").unwrap();
    assert_eq!(reader.transaction_state(Some("main")).unwrap(), TransactionState::None);
    let (busy_after, total_after, done_after) = passive();
    assert_eq!(busy_after, 0);
    assert_eq!(total_after, total, "no intervening writes");
    assert_eq!(done_after, total_after, "reader released its snapshot");
    let new:i64=reader.query_row("SELECT COUNT(*) FROM invented_r4",[],|r|r.get(0)).unwrap();
    assert_eq!(new,2);
    live.observe(&shm);
    close_idle(reader);
    // Writer is still open; observe same mapping after reader close.
    live.observe(&shm);
    assert_eq!(held_identity(&held_main),main_id);
    assert_eq!(held_identity(&held_wal),wal_id);
    assert_eq!(pinned_identity(&main),main_id);
    assert_eq!(pinned_identity(&wal),wal_id);
    live.release();
    drop(held_wal);
    drop(held_main);
    close_idle(writer);
    observe_rollback_journal_identity_disposable();
    // These observations are NOT custom xShm*, atomic custody, R4, or recovery admission.
}

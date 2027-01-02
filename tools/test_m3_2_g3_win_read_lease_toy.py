"""Windows G3 original-source read-lease qualification: toy files ONLY."""
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from m3_2_g3_win_read_lease_toy import (
    ERROR_SHARING_VIOLATION, FILE_ATTRIBUTE_NORMAL, FILE_SHARE_READ,
    FILE_SHARE_WRITE, GENERIC_WRITE, OPEN_EXISTING, PREFIX, TOY_NAME, ToySafetyStop,
    _ancestors_and_role, _sidecars, _toy_v6, _windows_read_lease,
    header_info, toy_guarded_audit, write_open_while_lease,
)


class ToyLeaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix=PREFIX)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = _toy_v6(self.root)

    def test_header_rollback_and_migration_identity_separate(self):
        h = header_info(self.source)
        self.assertEqual(h["journal"], 1)
        self.assertEqual(h["user_version"], 0)
        with closing(sqlite3.connect(self.source)) as db:
            self.assertEqual(db.execute("SELECT MAX(version) FROM schema_migrations").fetchone()[0], 6)

    @unittest.skipUnless(os.name == "nt", "Win32 lease is Windows-only")
    def test_read_lease_complete_toy_audit(self):
        result = toy_guarded_audit(self.root, self.source)
        self.assertEqual(result["status"], "TOY_ONLY_PASS")

    @unittest.skipUnless(os.name == "nt", "Win32 sharing is Windows-only")
    def test_read_lease_blocks_write_open(self):
        self.assertEqual(ERROR_SHARING_VIOLATION, 32)
        with _windows_read_lease(self.source):
            error = write_open_while_lease(self.source)
            self.assertEqual(error, ERROR_SHARING_VIOLATION)
        print("M32_039_READ_FIRST_WRITE_REFUSED_32_LEASE_CLOSED_PASS", flush=True)

    @unittest.skipUnless(os.name == "nt", "Win32 sharing is Windows-only")
    def test_existing_writer_blocks_read_lease(self):
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        f = kernel.CreateFileW
        f.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                      ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
        f.restype = wintypes.HANDLE
        close = kernel.CloseHandle
        close.argtypes = [wintypes.HANDLE]
        close.restype = wintypes.BOOL
        # Allow reads on this handle. The conflict must come from the
        # incoming lease denying write sharing to the existing writer.
        h = f(str(self.source), GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE,
              None, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, None)
        if h in (None, ctypes.c_void_p(-1).value):
            self.fail("cannot open disposable writer fixture")
        try:
            with self.assertRaises(ToySafetyStop) as refused:
                with _windows_read_lease(self.source):
                    self.fail("read lease granted despite existing writer")
            self.assertEqual(str(refused.exception), "Windows read lease refused: error=32")
        finally:
            self.assertTrue(close(h), "disposable writer handle did not close")
        print("M32_039_WRITE_FIRST_LEASE_REFUSED_32_WRITER_CLOSED_PASS", flush=True)

    def test_hot_journal_sentinel_refused_before_sqlite(self):
        journal = Path(str(self.source) + "-journal")
        journal.write_bytes(b"TOY HOT JOURNAL SENTINEL")
        with self.assertRaisesRegex(ToySafetyStop, "sidecar"):
            _sidecars(self.source)
        if os.name == "nt":
            with self.assertRaisesRegex(ToySafetyStop, "sidecar"):
                toy_guarded_audit(self.root, self.source)

        # An inaccessible sidecar cannot be classified as absent.
        with patch.object(Path, "lstat", side_effect=PermissionError()):
            with self.assertRaisesRegex(ToySafetyStop, "sidecar status unknown"):
                _sidecars(self.source)

        # M32-022: keep the sentinel above, then exercise the same veto on
        # a real interrupted rollback transaction in a fresh, unrelated toy.
        # No profile schema, no external pathname, no SQLite reopen after interruption.
        with tempfile.TemporaryDirectory(prefix=PREFIX) as directory:
            root = Path(directory)
            source = root / TOY_NAME
            source.touch(exist_ok=False)
            with closing(sqlite3.connect(source)) as db, db:
                db.execute("PRAGMA page_size=4096")
                self.assertEqual(db.execute("PRAGMA journal_mode=DELETE").fetchone(), ("delete",))
                db.execute("CREATE TABLE sample(payload BLOB)")
                db.executemany("INSERT INTO sample VALUES (zeroblob(3000))", [()] * 96)
            clean = source.read_bytes()
            _sidecars(source)

            def assert_untouched(sidecar):
                def snapshot():
                    return [(p.name, p.stat().st_ino, p.stat().st_mtime_ns, p.read_bytes())
                            for p in sorted(root.iterdir())]

                self.assertEqual(set(root.iterdir()), {source, sidecar})
                before = snapshot()
                with patch.object(sqlite3, "connect", side_effect=AssertionError("unexpected open")) as connect:
                    with self.assertRaisesRegex(ToySafetyStop, "sidecar detected"):
                        toy_guarded_audit(root, source)
                    connect.assert_not_called()
                self.assertEqual(snapshot(), before)

            # A truncated WAL beside a rollback-format database is ambiguous.
            wal = root / (TOY_NAME + "-wal")
            with wal.open("xb") as stream:
                stream.write(bytes.fromhex("377f0682 002de218 00001000"))
            assert_untouched(wal)
            wal.unlink()  # only our inert sentinel, before the child starts
            _sidecars(source)

            # Dirty more pages than the cache can hold. The child exits
            # inside the transaction, without running sqlite3_close.
            child = r"""
import os, sqlite3
db = sqlite3.connect("file:synthetic-guard.sqlite3?mode=rw", uri=True, timeout=0)
db.execute("PRAGMA synchronous=FULL")
db.execute("PRAGMA cache_size=5")
db.execute("PRAGMA cache_spill=ON")
db.execute("BEGIN IMMEDIATE")
db.execute("UPDATE sample SET payload = replace(hex(zeroblob(1500)), '0', 'x')")
os._exit(73 if db.in_transaction and db.total_changes == 96 else 74)
"""
            result = subprocess.run([sys.executable, "-I", "-B", "-S", "-c", child],
                                    cwd=root, stdin=subprocess.DEVNULL, timeout=30, check=False)
            self.assertEqual(result.returncode, 73)
            # Never ask SQLite to inspect this pair: even a read could roll back.
            journal = root / (TOY_NAME + "-journal")
            data = journal.read_bytes()
            self.assertGreater(len(data), 512)
            magic, count, _, initial, sector, page = struct.unpack_from(">8s5I", data)
            self.assertEqual(magic, bytes.fromhex("d9d505f920a163d7"))
            self.assertGreater(count, 0)
            self.assertEqual(page, 4096)
            self.assertEqual(initial * page, len(clean))
            self.assertTrue(512 <= sector <= 65536 and sector & (sector - 1) == 0)
            self.assertGreaterEqual(len(data), sector + (page + 8) * (1 if count == 0xffffffff else count))
            number, = struct.unpack_from(">I", data, sector)
            self.assertTrue(1 <= number <= initial)
            self.assertEqual(data[sector + 4:sector + 4 + page], clean[(number - 1) * page:number * page])
            self.assertNotEqual(source.read_bytes(), clean)
            # Single database, no ATTACH or super-journal. On Windows also
            # witness that the departed child left no lock in SQLite's range.
            if os.name == "nt":
                import msvcrt
                with source.open("rb", buffering=0) as raw:
                    raw.seek(0x40000000)
                    msvcrt.locking(raw.fileno(), msvcrt.LK_NBLCK, 512)
                    msvcrt.locking(raw.fileno(), msvcrt.LK_UNLCK, 512)
            assert_untouched(journal)
            if os.name == "nt":
                print("M32_022_HOT_JOURNAL_AND_TRUNCATED_WAL_REFUSED_BEFORE_OPEN_PASS", flush=True)

    def test_wal_header_refused_even_without_sidecars(self):
        with closing(sqlite3.connect(self.source)) as db:
            self.assertEqual(db.execute("PRAGMA journal_mode=WAL").fetchone()[0].lower(), "wal")
        self.assertEqual(self.source.read_bytes()[18:20], b"\x02\x02")
        with self.assertRaisesRegex(ToySafetyStop, "WAL/unknown"):
            header_info(self.source)

    def test_invalid_magic_refused(self):
        with self.source.open("r+b") as stream:
            stream.seek(0)
            stream.write(b"X")
        with self.assertRaisesRegex(ToySafetyStop, "magic"):
            header_info(self.source)

    def test_missing_source_rejected(self):
        self.source.unlink()
        with self.assertRaisesRegex(ToySafetyStop, "missing"):
            _ancestors_and_role(self.root, self.source)

    def test_unrecognized_filename_rejected(self):
        renamed = self.root / "operator.sqlite3"
        self.source.rename(renamed)
        with self.assertRaisesRegex(ToySafetyStop, "not a synthetic"):
            _ancestors_and_role(self.root, renamed)

    def test_invalid_fixture_root_rejected(self):
        with self.assertRaisesRegex(ToySafetyStop, "not a synthetic"):
            _ancestors_and_role(self.root.parent, self.source)

    def test_symlinked_source_rejected_if_possible(self):
        real = self.root / "other-toy.sqlite3"
        self.source.rename(real)
        try:
            self.source.symlink_to(real)
        except (OSError, NotImplementedError):
            self.skipTest("OS denies symlink creation")
        with self.assertRaisesRegex(ToySafetyStop, "reparse"):
            _ancestors_and_role(self.root, self.source)

    def test_source_is_fictional_and_contains_no_real_app_schema(self):
        with closing(sqlite3.connect(self.source)) as db:
            tables = [x[0] for x in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            )]
        self.assertEqual(tables, ["imaginary_events", "schema_migrations"])


if __name__ == "__main__":
    unittest.main()

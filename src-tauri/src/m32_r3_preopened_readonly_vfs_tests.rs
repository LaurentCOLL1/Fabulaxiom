//! R3 test-only Windows read-only sqlite3_file backed by a pre-held Win32 HANDLE.
//! Every fixture is freshly created under %TEMP%; no operator file, runtime
//! VFS registration, writer admission, WAL, or production locking semantics.
//! R3 read-only SHARED admission briefly locks PENDING_BYTE before the SHARED range.
//! No write-lock upgrade, multi-process recovery or R4 WAL is supported.

use rusqlite::{ffi, Connection, OpenFlags};
use std::{
    ffi::{c_int, c_void, CString},
    fs::{self, File, OpenOptions},
    os::windows::{fs::{OpenOptionsExt, FileExt}, io::{AsRawHandle, FromRawHandle}},
    path::{Path, PathBuf},
    process, ptr, io,
    sync::atomic::{AtomicUsize, Ordering},
    time::{SystemTime, UNIX_EPOCH},
};

type Identity = (u64, [u8; 16]);
const SHARE_ALL: u32 = 1 | 2 | 4;
const READ_ACCESS: u32 = 0x8000_0000;
// Standard SQLite Windows lock-byte locations; read-only SHARED only.
const PENDING_BYTE: u32 = 0x4000_0000;
const RESERVED_BYTE: u32 = PENDING_BYTE + 1;
const SHARED_FIRST: u32 = PENDING_BYTE + 2;
const SHARED_SIZE: u32 = 510;
const LOCKFILE_FAIL_IMMEDIATELY: u32 = 1;
const LOCKFILE_EXCLUSIVE_LOCK: u32 = 2;
const ERROR_LOCK_VIOLATION: i32 = 33;

#[repr(C)]
struct WinFileIdInfo { volume: u64, id: [u8; 16] }

#[repr(C)]
struct WinOverlapped {
    internal: usize, internal_high: usize,
    offset: u32, offset_high: u32, event: *mut c_void,
}

fn lock_overlapped(byte: u32) -> WinOverlapped {
    WinOverlapped { internal: 0, internal_high: 0,
        offset: byte, offset_high: 0, event: ptr::null_mut() }
}

fn lock_bytes(file: &File, byte: u32, count: u32, exclusive: bool) -> io::Result<()> {
    let mut overlapped = lock_overlapped(byte);
    let flags = LOCKFILE_FAIL_IMMEDIATELY |
        if exclusive { LOCKFILE_EXCLUSIVE_LOCK } else { 0 };
    let ok = unsafe { LockFileEx(file.as_raw_handle().cast(), flags, 0,
        count, 0, &mut overlapped) };
    if ok == 0 { Err(io::Error::last_os_error()) } else { Ok(()) }
}

fn unlock_bytes(file: &File, byte: u32, count: u32) -> io::Result<()> {
    let mut overlapped = lock_overlapped(byte);
    let ok = unsafe { UnlockFileEx(file.as_raw_handle().cast(), 0,
        count, 0, &mut overlapped) };
    if ok == 0 { Err(io::Error::last_os_error()) } else { Ok(()) }
}

#[link(name = "kernel32")]
unsafe extern "system" {
    fn GetFileInformationByHandleEx(handle: *mut c_void, class: i32,
        data: *mut c_void, size: u32) -> i32;
    fn ReOpenFile(original: *mut c_void, access: u32, share: u32, flags: u32) -> *mut c_void;
    fn LockFileEx(handle: *mut c_void, flags: u32, reserved: u32,
        low: u32, high: u32, overlapped: *mut WinOverlapped) -> i32;
    fn UnlockFileEx(handle: *mut c_void, reserved: u32,
        low: u32, high: u32, overlapped: *mut WinOverlapped) -> i32;
}

fn id_of(file: &File) -> Option<Identity> {
    let mut info = std::mem::MaybeUninit::<WinFileIdInfo>::uninit();
    let status = unsafe {
        GetFileInformationByHandleEx(file.as_raw_handle().cast(), 0x12,
            info.as_mut_ptr().cast(), std::mem::size_of::<WinFileIdInfo>() as u32)
    };
    if status == 0 { return None; }
    let info = unsafe { info.assume_init() };
    Some((info.volume, info.id))
}

fn reopen_readonly(held: &File) -> Option<File> {
    let handle = unsafe { ReOpenFile(held.as_raw_handle().cast(), READ_ACCESS, SHARE_ALL, 0) };
    if handle.is_null() || handle as isize == -1 { return None; }
    Some(unsafe { File::from_raw_handle(handle.cast()) })
}

// sqlite3_file is the first member, as required by SQLite's VFS ABI.
#[repr(C)]
struct ReadOnlySqliteFile {
    base: ffi::sqlite3_file,
    file: *mut File, // owned Box<File>, dropped exactly once by xClose
    lock_state: c_int, // NONE or SHARED only; no writer upgrade or R4
}

unsafe extern "C" fn ro_close(file: *mut ffi::sqlite3_file) -> c_int {
    if file.is_null() { return ffi::SQLITE_IOERR_CLOSE; }
    let opened = unsafe { &mut *(file as *mut ReadOnlySqliteFile) };
    let owned = std::mem::replace(&mut opened.file, ptr::null_mut());
    let previous_lock = std::mem::replace(&mut opened.lock_state, ffi::SQLITE_LOCK_NONE);
    opened.base.pMethods = ptr::null();
    if owned.is_null() {
        return if previous_lock == ffi::SQLITE_LOCK_NONE { ffi::SQLITE_OK }
               else { ffi::SQLITE_IOERR_CLOSE };
    }
    // Consume ownership once, even when releasing the recorded native lock fails.
    let handle = unsafe { Box::from_raw(owned) };
    let rc = if previous_lock == ffi::SQLITE_LOCK_SHARED {
        if unlock_bytes(&handle, SHARED_FIRST, SHARED_SIZE).is_err() {
            ffi::SQLITE_IOERR_CLOSE
        } else { ffi::SQLITE_OK }
    } else if previous_lock == ffi::SQLITE_LOCK_NONE { ffi::SQLITE_OK }
    else { ffi::SQLITE_IOERR_CLOSE };
    drop(handle);
    rc
}

unsafe extern "C" fn ro_read(
    file: *mut ffi::sqlite3_file, buf: *mut c_void, size: c_int, offset: ffi::sqlite3_int64,
) -> c_int {
    if file.is_null() || buf.is_null() || size < 0 || offset < 0 { return ffi::SQLITE_IOERR_READ; }
    if size == 0 { return ffi::SQLITE_OK; }
    let opened = unsafe { &*(file as *const ReadOnlySqliteFile) };
    if opened.file.is_null() { return ffi::SQLITE_IOERR_READ; }
    let data = unsafe { std::slice::from_raw_parts_mut(buf.cast::<u8>(), size as usize) };
    // SQLite requires zero-fill for the unread suffix on a short read.
    data.fill(0);
    let native = unsafe { &*opened.file };
    match native.seek_read(data, offset as u64) {
        Ok(n) if n == size as usize => ffi::SQLITE_OK,
        Ok(_) => ffi::SQLITE_IOERR_SHORT_READ,
        Err(_) => ffi::SQLITE_IOERR_READ,
    }
}

unsafe extern "C" fn ro_write(_: *mut ffi::sqlite3_file, _: *const c_void,
    _: c_int, _: ffi::sqlite3_int64) -> c_int { ffi::SQLITE_READONLY }
unsafe extern "C" fn ro_truncate(_: *mut ffi::sqlite3_file,
    _: ffi::sqlite3_int64) -> c_int { ffi::SQLITE_READONLY }
unsafe extern "C" fn ro_sync(_: *mut ffi::sqlite3_file, _: c_int) -> c_int {
    // No writes can occur through this adapter. Not a durability proof.
    ffi::SQLITE_OK
}
unsafe extern "C" fn ro_file_size(
    file: *mut ffi::sqlite3_file, out: *mut ffi::sqlite3_int64,
) -> c_int {
    if out.is_null() || file.is_null() { return ffi::SQLITE_IOERR_FSTAT; }
    let opened = unsafe { &*(file as *const ReadOnlySqliteFile) };
    if opened.file.is_null() { return ffi::SQLITE_IOERR_FSTAT; }
    let native = unsafe { &*opened.file };
    match native.metadata() {
        Ok(meta) if meta.len() <= i64::MAX as u64 => {
            unsafe { *out = meta.len() as ffi::sqlite3_int64 };
            ffi::SQLITE_OK
        }
        _ => ffi::SQLITE_IOERR_FSTAT,
    }
}

// Read-only R3: acquire real Win32 SHARED range, release on SQLite NONE.
// Refuse ALL writer upgrades. SQLite WAL and recovery remain STOP.
unsafe extern "C" fn ro_lock(file: *mut ffi::sqlite3_file, lock: c_int) -> c_int {
    if file.is_null() { return ffi::SQLITE_IOERR_LOCK; }
    let opened = unsafe { &mut *(file as *mut ReadOnlySqliteFile) };
    if opened.file.is_null() { return ffi::SQLITE_IOERR_LOCK; }
    if lock != ffi::SQLITE_LOCK_SHARED { return ffi::SQLITE_BUSY; }
    if opened.lock_state == ffi::SQLITE_LOCK_SHARED { return ffi::SQLITE_OK; }
    if opened.lock_state != ffi::SQLITE_LOCK_NONE { return ffi::SQLITE_IOERR_LOCK; }
    let native = unsafe { &*opened.file };
    // Read-only rollback-mode admission: a brief shared PENDING-byte lock
    // prevents a new SHARED reader when another handle holds PENDING exclusively.
    // This never upgrades to SQLite RESERVED/PENDING/EXCLUSIVE writer locks.
    match lock_bytes(native, PENDING_BYTE, 1, false) {
        Ok(()) => (),
        Err(err) if err.raw_os_error() == Some(ERROR_LOCK_VIOLATION) => return ffi::SQLITE_BUSY,
        Err(_) => return ffi::SQLITE_IOERR_LOCK,
    }
    let shared = lock_bytes(native, SHARED_FIRST, SHARED_SIZE, false);
    if unlock_bytes(native, PENDING_BYTE, 1).is_err() {
        if shared.is_ok() {
            let _ = unlock_bytes(native, SHARED_FIRST, SHARED_SIZE);
        }
        return ffi::SQLITE_IOERR_LOCK;
    }
    match shared {
        Ok(()) => { opened.lock_state = ffi::SQLITE_LOCK_SHARED; ffi::SQLITE_OK }
        Err(err) if err.raw_os_error() == Some(ERROR_LOCK_VIOLATION) => ffi::SQLITE_BUSY,
        Err(_) => ffi::SQLITE_IOERR_LOCK,
    }
}
unsafe extern "C" fn ro_unlock(file: *mut ffi::sqlite3_file, lock: c_int) -> c_int {
    if file.is_null() { return ffi::SQLITE_IOERR_UNLOCK; }
    let opened = unsafe { &mut *(file as *mut ReadOnlySqliteFile) };
    if opened.file.is_null() { return ffi::SQLITE_IOERR_UNLOCK; }
    if lock == ffi::SQLITE_LOCK_SHARED { return ffi::SQLITE_OK; }
    if lock != ffi::SQLITE_LOCK_NONE { return ffi::SQLITE_IOERR_UNLOCK; }
    if opened.lock_state == ffi::SQLITE_LOCK_NONE { return ffi::SQLITE_OK; }
    let native = unsafe { &*opened.file };
    if unlock_bytes(native, SHARED_FIRST, SHARED_SIZE).is_err() {
        return ffi::SQLITE_IOERR_UNLOCK;
    }
    opened.lock_state = ffi::SQLITE_LOCK_NONE;
    ffi::SQLITE_OK
}
unsafe extern "C" fn ro_reserved(file: *mut ffi::sqlite3_file, out: *mut c_int) -> c_int {
    if file.is_null() || out.is_null() { return ffi::SQLITE_IOERR_CHECKRESERVEDLOCK; }
    let opened = unsafe { &*(file as *const ReadOnlySqliteFile) };
    if opened.file.is_null() { return ffi::SQLITE_IOERR_CHECKRESERVEDLOCK; }
    let native = unsafe { &*opened.file };
    match lock_bytes(native, RESERVED_BYTE, 1, true) {
        Ok(()) => {
            if unlock_bytes(native, RESERVED_BYTE, 1).is_err() {
                return ffi::SQLITE_IOERR_CHECKRESERVEDLOCK;
            }
            unsafe { *out = 0 };
            ffi::SQLITE_OK
        }
        Err(err) if err.raw_os_error() == Some(ERROR_LOCK_VIOLATION) => {
            unsafe { *out = 1 };
            ffi::SQLITE_OK
        }
        Err(_) => ffi::SQLITE_IOERR_CHECKRESERVEDLOCK,
    }
}
unsafe extern "C" fn ro_control(_: *mut ffi::sqlite3_file, _: c_int,
    _: *mut c_void) -> c_int { ffi::SQLITE_NOTFOUND }
unsafe extern "C" fn ro_sector(_: *mut ffi::sqlite3_file) -> c_int { 4096 }
unsafe extern "C" fn ro_device(_: *mut ffi::sqlite3_file) -> c_int { 0 }

static READONLY_IO: ffi::sqlite3_io_methods = ffi::sqlite3_io_methods {
    iVersion: 1,
    xClose: Some(ro_close),
    xRead: Some(ro_read),
    xWrite: Some(ro_write),
    xTruncate: Some(ro_truncate),
    xSync: Some(ro_sync),
    xFileSize: Some(ro_file_size),
    xLock: Some(ro_lock),
    xUnlock: Some(ro_unlock),
    xCheckReservedLock: Some(ro_reserved),
    xFileControl: Some(ro_control),
    xSectorSize: Some(ro_sector),
    xDeviceCharacteristics: Some(ro_device),
    xShmMap: None,
    xShmLock: None,
    xShmBarrier: None,
    xShmUnmap: None,
    xFetch: None,
    xUnfetch: None,
};

#[repr(C)]
struct ReadOnlyVfs {
    dispatch: ffi::sqlite3_vfs,
    held: File,
    expected: Identity,
    accepted: AtomicUsize,
    refused: AtomicUsize,
    // No default-VFS xOpen delegation exists in this adapter.
}

unsafe extern "C" fn ro_xopen(
    vfs: *mut ffi::sqlite3_vfs, name: ffi::sqlite3_filename,
    file: *mut ffi::sqlite3_file, flags: c_int, out_flags: *mut c_int,
) -> c_int {
    if file.is_null() { return ffi::SQLITE_CANTOPEN; }
    unsafe { (*file).pMethods = ptr::null() };
    if vfs.is_null() { return ffi::SQLITE_CANTOPEN; }
    let gate = unsafe { &*(vfs as *const ReadOnlyVfs) };
    if name.is_null() || flags & ffi::SQLITE_OPEN_MAIN_DB == 0
        || flags & ffi::SQLITE_OPEN_READONLY == 0
        || flags & (ffi::SQLITE_OPEN_READWRITE | ffi::SQLITE_OPEN_CREATE) != 0
    {
        gate.refused.fetch_add(1, Ordering::SeqCst);
        return ffi::SQLITE_CANTOPEN;
    }
    let Some(native) = reopen_readonly(&gate.held) else {
        gate.refused.fetch_add(1, Ordering::SeqCst);
        return ffi::SQLITE_CANTOPEN;
    };
    if id_of(&native) != Some(gate.expected) {
        gate.refused.fetch_add(1, Ordering::SeqCst);
        return ffi::SQLITE_CANTOPEN;
    }
    // This successful xOpen owns the cloned File via its sqlite3_file.
    // The original held File stays with the registered test-only VFS.
    unsafe {
        ptr::write(file.cast::<ReadOnlySqliteFile>(), ReadOnlySqliteFile {
            base: ffi::sqlite3_file { pMethods: &READONLY_IO },
            file: Box::into_raw(Box::new(native)),
            lock_state: ffi::SQLITE_LOCK_NONE,
        });
        if !out_flags.is_null() { *out_flags = ffi::SQLITE_OPEN_READONLY; }
    }
    gate.accepted.fetch_add(1, Ordering::SeqCst);
    ffi::SQLITE_OK
}

struct RegisteredReadOnlyVfs {
    state: Box<ReadOnlyVfs>,
    _name: CString,
}
impl RegisteredReadOnlyVfs {
    fn new(held: File) -> Self {
        static NEXT: AtomicUsize = AtomicUsize::new(0);
        let expected = id_of(&held).expect("new CI-owned FileIdInfo");
        let name = CString::new(format!("fabulaxiom-r3-readonly-test-{}-{}",
            process::id(), NEXT.fetch_add(1, Ordering::Relaxed))).unwrap();
        let default = unsafe { ffi::sqlite3_vfs_find(ptr::null()) };
        assert!(!default.is_null());
        let mut state = Box::new(ReadOnlyVfs {
            dispatch: unsafe { ptr::read(default) },
            held,
            expected,
            accepted: AtomicUsize::new(0),
            refused: AtomicUsize::new(0),
        });
        state.dispatch.pNext = ptr::null_mut();
        state.dispatch.zName = name.as_ptr();
        state.dispatch.szOsFile = state.dispatch.szOsFile.max(
            std::mem::size_of::<ReadOnlySqliteFile>() as c_int
        );
        state.dispatch.xOpen = Some(ro_xopen);
        assert_eq!(unsafe { ffi::sqlite3_vfs_register(&mut state.dispatch, 0) }, ffi::SQLITE_OK);
        Self { state, _name: name }
    }
    fn name(&self) -> &str { self._name.to_str().unwrap() }
}
impl Drop for RegisteredReadOnlyVfs {
    fn drop(&mut self) {
        assert_eq!(unsafe { ffi::sqlite3_vfs_unregister(&mut self.state.dispatch) }, ffi::SQLITE_OK);
    }
}

struct OwnedRoot(PathBuf);
impl OwnedRoot {
    fn new() -> Self {
        static NEXT: AtomicUsize = AtomicUsize::new(0);
        let tick = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_nanos();
        let path = std::env::temp_dir().join(format!("fabulaxiom-r3-ro-test-{}-{tick}-{}",
            process::id(), NEXT.fetch_add(1, Ordering::Relaxed)));
        fs::create_dir(&path).expect("unique CI scratch directory");
        Self(path)
    }
    fn database(&self) -> PathBuf { self.0.join("invented.sqlite3") }
}
impl Drop for OwnedRoot {
    fn drop(&mut self) {
        assert!(self.0.starts_with(std::env::temp_dir()));
        assert!(self.0.file_name().unwrap().to_string_lossy().starts_with("fabulaxiom-r3-ro-test-"));
        fs::remove_dir_all(&self.0).expect("only CI-owned disposable scratch");
    }
}

fn seed_invented_database(path: &Path, value: i64) {
    // Only after newly creating the test-owned %TEMP% directory, never an
    // existing operator profile. Seed with the ordinary SQLite VFS and CLOSE.
    let db = Connection::open(path).expect("fresh test-only database");
    db.execute("CREATE TABLE invented_r3 (value INTEGER NOT NULL)", []).unwrap();
    db.execute("INSERT INTO invented_r3(value) VALUES (?1)", [value]).unwrap();
    drop(db); // no concurrent writer when the read-only adapter runs
}

fn open_readonly(path: &Path, gate: &RegisteredReadOnlyVfs) -> Connection {
    Connection::open_with_flags_and_vfs(
        path, OpenFlags::SQLITE_OPEN_READ_ONLY, gate.name()
    ).expect("read-only custom sqlite3_file must open a disposable SQLite image")
}

fn readonly_count(path: &Path, gate: &RegisteredReadOnlyVfs) -> i64 {
    let db = open_readonly(path, gate);
    db.query_row("SELECT value FROM invented_r3", [], |row| row.get(0)).unwrap()
}

#[test]
fn m32_r3_preopened_readonly_file_adapter_reads_invented_sqlite_content() {
    let root = OwnedRoot::new();
    let path = root.database();
    seed_invented_database(&path, 17);
    let held = OpenOptions::new().read(true).share_mode(SHARE_ALL)
        .open(&path).expect("held CI-owned database file");
    let expected = id_of(&held).unwrap();
    let gate = RegisteredReadOnlyVfs::new(held);
    assert_eq!(readonly_count(&path, &gate), 17);
    assert_eq!(gate.state.accepted.load(Ordering::SeqCst), 1);
    assert_eq!(gate.state.refused.load(Ordering::SeqCst), 0);
    assert_eq!(id_of(&File::open(&path).unwrap()), Some(expected));
    assert!(!path.with_file_name("invented.sqlite3-wal").exists());
    assert!(!path.with_file_name("invented.sqlite3-shm").exists());
}

#[test]
fn m32_r3_preopened_readonly_file_adapter_reads_original_after_name_substitution() {
    let root = OwnedRoot::new();
    let path = root.database();
    seed_invented_database(&path, 23);
    let held = OpenOptions::new().read(true).share_mode(SHARE_ALL)
        .open(&path).expect("held preapproved CI fixture");
    let original = id_of(&held).unwrap();
    let displaced = root.0.join("original-after-controlled-rename.sqlite3");
    fs::rename(&path, &displaced).expect("controlled rename of CI-owned file");
    seed_invented_database(&path, 99);
    let replacement = File::open(&path).unwrap();
    assert_ne!(id_of(&replacement), Some(original));
    let gate = RegisteredReadOnlyVfs::new(held);
    assert_eq!(readonly_count(&path, &gate), 23, "read original held File, never substituted path");
    assert_eq!(gate.state.accepted.load(Ordering::SeqCst), 1);
    assert_eq!(gate.state.refused.load(Ordering::SeqCst), 0);
    assert_eq!(id_of(&File::open(&displaced).unwrap()), Some(original));
    drop(replacement);
}

#[test]
fn m32_r3_preopened_readonly_file_adapter_refuses_write_open_before_dispatch() {
    let root = OwnedRoot::new();
    let path = root.database();
    seed_invented_database(&path, 31);
    let held = OpenOptions::new().read(true).share_mode(SHARE_ALL)
        .open(&path).expect("new disposable fixture");
    let gate = RegisteredReadOnlyVfs::new(held);
    let attempt = Connection::open_with_flags_and_vfs(
        &path, OpenFlags::SQLITE_OPEN_READ_WRITE, gate.name()
    );
    assert!(attempt.is_err(), "writeable SQLite xOpen must fail before any delegation");
    assert_eq!(gate.state.accepted.load(Ordering::SeqCst), 0);
    assert!(gate.state.refused.load(Ordering::SeqCst) >= 1);
    // Invalid ABI arguments cannot acquire a File or publish methods.
    let mut refused = ffi::sqlite3_file { pMethods: &READONLY_IO };
    let mut out_flags = -1;
    let flags = ffi::SQLITE_OPEN_MAIN_DB | ffi::SQLITE_OPEN_READONLY;
    assert_eq!(unsafe { ro_xopen(ptr::null_mut(), ptr::null(), &mut refused,
                                 flags, &mut out_flags) }, ffi::SQLITE_CANTOPEN);
    assert!(refused.pMethods.is_null());
    assert_eq!(out_flags, -1);
    assert_eq!(unsafe { ro_xopen(ptr::null_mut(), ptr::null(), ptr::null_mut(),
                                 flags, &mut out_flags) }, ffi::SQLITE_CANTOPEN);
    assert_eq!(gate.state.accepted.load(Ordering::SeqCst), 0);
    assert!(!path.with_file_name("invented.sqlite3-wal").exists());
    assert!(!path.with_file_name("invented.sqlite3-shm").exists());
}

#[test]
fn m32_r3_win32_shared_byte_range_blocks_competing_exclusive_until_commit() {
    let root = OwnedRoot::new();
    let path = root.database();
    seed_invented_database(&path, 41);
    let held = OpenOptions::new().read(true).share_mode(SHARE_ALL)
        .open(&path).expect("CI-owned read-only file");
    let gate = RegisteredReadOnlyVfs::new(held);
    let db = open_readonly(&path, &gate);
    db.execute_batch("BEGIN").unwrap();
    let value: i64 = db.query_row("SELECT value FROM invented_r3", [], |row| row.get(0)).unwrap();
    assert_eq!(value, 41);
    // Independent HANDLE, not SQLite: OS must reject overlapping exclusive.
    let competitor = OpenOptions::new().read(true).share_mode(SHARE_ALL)
        .open(&path).unwrap();
    let denied = lock_bytes(&competitor, SHARED_FIRST, SHARED_SIZE, true).unwrap_err();
    assert_eq!(denied.raw_os_error(), Some(ERROR_LOCK_VIOLATION));
    // Native SHARED locks may coexist.
    lock_bytes(&competitor, SHARED_FIRST, SHARED_SIZE, false).unwrap();
    unlock_bytes(&competitor, SHARED_FIRST, SHARED_SIZE).unwrap();
    db.execute_batch("COMMIT").unwrap();
    // After SQLite's xUnlock, exclusive lock is possible on same FileId.
    lock_bytes(&competitor, SHARED_FIRST, SHARED_SIZE, true).unwrap();
    unlock_bytes(&competitor, SHARED_FIRST, SHARED_SIZE).unwrap();
    drop(db);
    assert_eq!(gate.state.accepted.load(Ordering::SeqCst), 1);
    assert!(!path.with_file_name("invented.sqlite3-wal").exists());
    assert!(!path.with_file_name("invented.sqlite3-shm").exists());
}

#[test]
fn m32_r3_win32_pending_lock_vetoes_new_reader_reserved_still_allows_reader() {
    let root = OwnedRoot::new();
    let path = root.database();
    seed_invented_database(&path, 73);
    let held = OpenOptions::new().read(true).share_mode(SHARE_ALL)
        .open(&path).expect("new test-owned SQLite file");
    let expected = id_of(&held).unwrap();
    let gate = RegisteredReadOnlyVfs::new(held);
    // Native byte-range witness only: no SQLite writer or changed database.
    let competitor = OpenOptions::new().read(true).share_mode(SHARE_ALL)
        .open(&path).unwrap();
    assert_eq!(id_of(&competitor), Some(expected));
    lock_bytes(&competitor, PENDING_BYTE, 1, true).unwrap();
    let blocked = open_readonly(&path, &gate);
    let error = blocked.query_row("SELECT value FROM invented_r3", [], |r| r.get::<_, i64>(0))
        .unwrap_err();
    assert!(matches!(error, rusqlite::Error::SqliteFailure(e, _)
        if e.code == rusqlite::ErrorCode::DatabaseBusy),
        "exclusive PENDING must prevent a new SHARED SQLite reader");
    drop(blocked);
    unlock_bytes(&competitor, PENDING_BYTE, 1).unwrap();
    lock_bytes(&competitor, RESERVED_BYTE, 1, true).unwrap();
    assert_eq!(readonly_count(&path, &gate), 73);
    unlock_bytes(&competitor, RESERVED_BYTE, 1).unwrap();
    assert_eq!(readonly_count(&path, &gate), 73);
    for suffix in ["-wal", "-shm", "-journal"] {
        assert!(!path.with_file_name(format!("invented.sqlite3{suffix}")).exists());
    }
}

// M32-014: reuse the existing test entry point as the exact child selector.
// No additional standalone test, runtime IPC, writer VFS or operator path.
const R3_PHASE_CHILD_ROOT: &str = "FABULAXIOM_M32_R3_PHASE_CHILD_ROOT";
const R3_PHASE_CHILD_PID: &str = "FABULAXIOM_M32_R3_PHASE_PARENT_PID";
const R3_PHASE_CHILD_ID: &str = "FABULAXIOM_M32_R3_PHASE_MAIN_ID";
const R3_PHASE_TEST: &str = "m32_r3_preopened_readonly_vfs_tests::m32_r3_win32_native_reserved_pending_exclusive_phase_matrix_without_sqlite_writer";

struct R3PhaseChild(process::Child);
impl Drop for R3PhaseChild {
    fn drop(&mut self) {
        if !matches!(self.0.try_wait(), Ok(Some(_))) {
            let _ = self.0.kill();
            let _ = self.0.wait();
        }
    }
}

// Empty CREATE_NEW markers publish the phase atomically; no partial payload.
// These are only coordination witnesses in a newly owned test directory.
fn r3_phase_signal(root: &Path, name: &str) {
    OpenOptions::new().write(true).create_new(true)
        .open(root.join(name)).expect("new disposable phase marker");
}
fn r3_phase_wait(root: &Path, name: &str, mut child: Option<&mut process::Child>) {
    let end = std::time::Instant::now() + std::time::Duration::from_secs(20);
    loop {
        match fs::symlink_metadata(root.join(name)) {
            Ok(meta) => {
                assert!(meta.file_type().is_file() && meta.len() == 0);
                return;
            }
            Err(e) if e.kind() == io::ErrorKind::NotFound => {}
            Err(e) => panic!("R3 phase marker error {name}: {e}"),
        }
        if let Some(ref mut c) = child {
            if let Some(status) = c.try_wait().unwrap() {
                // The last marker can be published between metadata and try_wait.
                let published = fs::symlink_metadata(root.join(name)).ok()
                    .is_some_and(|m| m.file_type().is_file() && m.len() == 0);
                assert!(published && status.success(), "R3 child exited before {name}: {status}");
                return;
            }
        }
        assert!(std::time::Instant::now() < end, "R3 phase deadline: {name}");
        std::thread::sleep(std::time::Duration::from_millis(20));
    }
}
fn r3_phase_child(root: PathBuf) {
    let parent_pid: u32 = std::env::var(R3_PHASE_CHILD_PID).unwrap().parse().unwrap();
    assert_ne!(process::id(), parent_pid);
    let canonical = fs::canonicalize(&root).unwrap();
    let temp = fs::canonicalize(std::env::temp_dir()).unwrap();
    assert_eq!(canonical.parent(), Some(temp.as_path()));
    assert!(root.file_name().unwrap().to_string_lossy()
        .starts_with(&format!("fabulaxiom-r3-ro-test-{parent_pid}-")));
    assert!(fs::symlink_metadata(&root).unwrap().file_type().is_dir());
    r3_phase_wait(&root, "phase-parent-ready", None);
    let path = root.join("invented.sqlite3");
    assert!(fs::symlink_metadata(&path).unwrap().file_type().is_file());
    let owner = OpenOptions::new().read(true).share_mode(SHARE_ALL).open(&path).unwrap();
    let expected = id_of(&owner).unwrap();
    assert_eq!(format!("{expected:?}"), std::env::var(R3_PHASE_CHILD_ID).unwrap());
    // Parent holds a real SQLite read transaction. Child SHARED can coexist,
    // but child EXCLUSIVE on the same range must fail.
    assert_eq!(lock_bytes(&owner, SHARED_FIRST, SHARED_SIZE, true)
        .unwrap_err().raw_os_error(), Some(ERROR_LOCK_VIOLATION));
    lock_bytes(&owner, SHARED_FIRST, SHARED_SIZE, false).unwrap();
    r3_phase_signal(&root, "phase-child-shared");
    r3_phase_wait(&root, "phase-parent-observed-shared", None);
    unlock_bytes(&owner, SHARED_FIRST, SHARED_SIZE).unwrap();
    lock_bytes(&owner, RESERVED_BYTE, 1, true).unwrap();
    r3_phase_signal(&root, "phase-child-reserved");
    r3_phase_wait(&root, "phase-parent-observed-reserved", None);
    lock_bytes(&owner, PENDING_BYTE, 1, true).unwrap();
    assert_eq!(lock_bytes(&owner, SHARED_FIRST, SHARED_SIZE, true)
        .unwrap_err().raw_os_error(), Some(ERROR_LOCK_VIOLATION));
    r3_phase_signal(&root, "phase-child-pending");
    r3_phase_wait(&root, "phase-parent-committed", None);
    lock_bytes(&owner, SHARED_FIRST, SHARED_SIZE, true).unwrap();
    r3_phase_signal(&root, "phase-child-exclusive");
    r3_phase_wait(&root, "phase-parent-observed-exclusive", None);
    unlock_bytes(&owner, SHARED_FIRST, SHARED_SIZE).unwrap();
    unlock_bytes(&owner, PENDING_BYTE, 1).unwrap();
    unlock_bytes(&owner, RESERVED_BYTE, 1).unwrap();
    assert_eq!(id_of(&owner), Some(expected));
    drop(owner);
    r3_phase_signal(&root, "phase-child-released");
}

#[test]
fn m32_r3_win32_native_reserved_pending_exclusive_phase_matrix_without_sqlite_writer() {
    if let Some(root) = std::env::var_os(R3_PHASE_CHILD_ROOT) {
        r3_phase_child(PathBuf::from(root));
        return;
    }
    let root = OwnedRoot::new();
    let path = root.database();
    seed_invented_database(&path, 83);
    let held = OpenOptions::new().read(true).share_mode(SHARE_ALL)
        .open(&path).expect("CI-only held main SQLite handle");
    let expected = id_of(&held).unwrap();
    let gate = RegisteredReadOnlyVfs::new(held);
    let reader = open_readonly(&path, &gate);
    reader.execute_batch("BEGIN").unwrap();
    let first: i64 = reader.query_row("SELECT value FROM invented_r3", [], |r| r.get(0)).unwrap();
    assert_eq!(first, 83);
    let contender = OpenOptions::new().read(true).share_mode(SHARE_ALL).open(&path).unwrap();
    assert_eq!(id_of(&contender), Some(expected));
    r3_phase_signal(&root.0, "phase-parent-ready");
    let child = process::Command::new(std::env::current_exe().unwrap())
        .arg("--exact").arg(R3_PHASE_TEST).arg("--nocapture")
        .env(R3_PHASE_CHILD_ROOT, &root.0)
        .env(R3_PHASE_CHILD_PID, process::id().to_string())
        .env(R3_PHASE_CHILD_ID, format!("{expected:?}"))
        .spawn().expect("spawn current Rust test executable only");
    let mut child = R3PhaseChild(child);
    assert_ne!(child.0.id(), process::id());
    r3_phase_wait(&root.0, "phase-child-shared", Some(&mut child.0));
    // Child and parent SHARED are both live, with a second parent handle vetoed.
    assert_eq!(lock_bytes(&contender, SHARED_FIRST, SHARED_SIZE, true)
        .unwrap_err().raw_os_error(), Some(ERROR_LOCK_VIOLATION));
    assert_eq!(readonly_count(&path, &gate), 83);
    r3_phase_signal(&root.0, "phase-parent-observed-shared");
    r3_phase_wait(&root.0, "phase-child-reserved", Some(&mut child.0));
    assert_eq!(lock_bytes(&contender, RESERVED_BYTE, 1, true)
        .unwrap_err().raw_os_error(), Some(ERROR_LOCK_VIOLATION));
    assert_eq!(readonly_count(&path, &gate), 83);
    r3_phase_signal(&root.0, "phase-parent-observed-reserved");
    r3_phase_wait(&root.0, "phase-child-pending", Some(&mut child.0));
    let blocked = open_readonly(&path, &gate);
    let denied = blocked.query_row("SELECT value FROM invented_r3", [], |r| r.get::<_, i64>(0))
        .unwrap_err();
    assert!(matches!(denied, rusqlite::Error::SqliteFailure(e, _)
        if e.code == rusqlite::ErrorCode::DatabaseBusy));
    drop(blocked);
    let existing: i64 = reader.query_row("SELECT value FROM invented_r3", [], |r| r.get(0)).unwrap();
    assert_eq!(existing, 83, "existing SHARED reader survives PENDING");
    reader.execute_batch("COMMIT").unwrap();
    r3_phase_signal(&root.0, "phase-parent-committed");
    r3_phase_wait(&root.0, "phase-child-exclusive", Some(&mut child.0));
    assert_eq!(lock_bytes(&contender, SHARED_FIRST, SHARED_SIZE, false)
        .unwrap_err().raw_os_error(), Some(ERROR_LOCK_VIOLATION));
    let blocked = open_readonly(&path, &gate);
    let busy = blocked.query_row("SELECT value FROM invented_r3", [], |r| r.get::<_, i64>(0))
        .unwrap_err();
    assert!(matches!(busy, rusqlite::Error::SqliteFailure(e, _)
        if e.code == rusqlite::ErrorCode::DatabaseBusy));
    drop(blocked);
    r3_phase_signal(&root.0, "phase-parent-observed-exclusive");
    r3_phase_wait(&root.0, "phase-child-released", Some(&mut child.0));
    let end = std::time::Instant::now() + std::time::Duration::from_secs(20);
    let status = loop {
        if let Some(status) = child.0.try_wait().unwrap() { break status; }
        assert!(std::time::Instant::now() < end, "R3 child bounded completion");
        std::thread::sleep(std::time::Duration::from_millis(20));
    };
    assert!(status.success(), "separate Windows child must PASS");
    // All three ranges can be reacquired after the child explicitly releases.
    for (byte, count) in [(RESERVED_BYTE, 1), (PENDING_BYTE, 1), (SHARED_FIRST, SHARED_SIZE)] {
        lock_bytes(&contender, byte, count, true).unwrap();
        unlock_bytes(&contender, byte, count).unwrap();
    }
    assert_eq!(readonly_count(&path, &gate), 83);
    assert_eq!(id_of(&contender), Some(expected));
    assert_eq!(id_of(&File::open(&path).unwrap()), Some(expected));
    for suffix in ["-wal", "-shm", "-journal"] {
        assert!(!path.with_file_name(format!("invented.sqlite3{suffix}")).exists());
    }
}

#[test]
fn m32_r3_failed_shared_lock_drops_pending_gate_and_retry_succeeds() {
    let root = OwnedRoot::new();
    let path = root.database();
    seed_invented_database(&path, 97);
    let held = OpenOptions::new().read(true).share_mode(SHARE_ALL)
        .open(&path).expect("new disposable SQLite main");
    let identity = id_of(&held).unwrap();
    let gate = RegisteredReadOnlyVfs::new(held);
    let competitor = OpenOptions::new().read(true).share_mode(SHARE_ALL)
        .open(&path).unwrap();
    assert_eq!(id_of(&competitor), Some(identity));
    // A different HANDLE prevents a SHARED range lock after PENDING was
    // briefly acquired. This witnesses the failure cleanup, not a writer.
    lock_bytes(&competitor, SHARED_FIRST, SHARED_SIZE, true).unwrap();
    let blocked = open_readonly(&path, &gate);
    let error = blocked.query_row("SELECT value FROM invented_r3", [], |r| r.get::<_, i64>(0))
        .unwrap_err();
    assert!(matches!(error, rusqlite::Error::SqliteFailure(e, _)
        if e.code == rusqlite::ErrorCode::DatabaseBusy));
    // The earlier failed acquisition must not leave the temporary
    // PENDING-byte reader gate held on the VFS handle.
    lock_bytes(&competitor, PENDING_BYTE, 1, true).unwrap();
    unlock_bytes(&competitor, PENDING_BYTE, 1).unwrap();
    drop(blocked);
    unlock_bytes(&competitor, SHARED_FIRST, SHARED_SIZE).unwrap();
    assert_eq!(readonly_count(&path, &gate), 97);
    assert_eq!(id_of(&File::open(&path).unwrap()), Some(identity));
    for suffix in ["-wal", "-shm", "-journal"] {
        assert!(!path.with_file_name(format!("invented.sqlite3{suffix}")).exists());
    }
}

#[test]
fn m32_r3_sqlite_close_during_readonly_transaction_releases_native_shared() {
    let root = OwnedRoot::new();
    let path = root.database();
    seed_invented_database(&path, 101);
    let held = OpenOptions::new().read(true).share_mode(SHARE_ALL)
        .open(&path).expect("new disposable SQLite main");
    let identity = id_of(&held).unwrap();
    let gate = RegisteredReadOnlyVfs::new(held);
    let other = OpenOptions::new().read(true).share_mode(SHARE_ALL)
        .open(&path).unwrap();
    assert_eq!(id_of(&other), Some(identity));
    let reader = open_readonly(&path, &gate);
    reader.execute_batch("BEGIN").unwrap();
    let before: i64 = reader.query_row("SELECT value FROM invented_r3", [], |r| r.get(0)).unwrap();
    assert_eq!(before, 101);
    let denied = lock_bytes(&other, SHARED_FIRST, SHARED_SIZE, true).unwrap_err();
    assert_eq!(denied.raw_os_error(), Some(ERROR_LOCK_VIOLATION));
    // Dropping the read-only SQLite connection without COMMIT must run
    // xClose and release the native SHARED byte range.
    drop(reader);
    lock_bytes(&other, SHARED_FIRST, SHARED_SIZE, true).unwrap();
    unlock_bytes(&other, SHARED_FIRST, SHARED_SIZE).unwrap();
    assert_eq!(readonly_count(&path, &gate), 101);
    // Exercise the same close callback directly on owned, initialized ABI
    // storage. Deliberately record SHARED although only RESERVED is locked:
    // unlocking the absent SHARED range fails, and close must still release
    // the native File (including its actual RESERVED byte lock).
    let native = reopen_readonly(&gate.state.held).expect("owned disposable HANDLE");
    lock_bytes(&native, RESERVED_BYTE, 1, true).unwrap();
    assert_eq!(lock_bytes(&other, RESERVED_BYTE, 1, true).unwrap_err().raw_os_error(),
               Some(ERROR_LOCK_VIOLATION));
    let mut failed = ReadOnlySqliteFile {
        base: ffi::sqlite3_file { pMethods: &READONLY_IO },
        file: Box::into_raw(Box::new(native)),
        lock_state: ffi::SQLITE_LOCK_SHARED,
    };
    assert_eq!(unsafe { ro_close(ptr::null_mut()) }, ffi::SQLITE_IOERR_CLOSE);
    assert_eq!(unsafe { ro_close(&mut failed.base) }, ffi::SQLITE_IOERR_CLOSE);
    assert!(failed.file.is_null());
    assert!(failed.base.pMethods.is_null());
    assert_eq!(failed.lock_state, ffi::SQLITE_LOCK_NONE);
    lock_bytes(&other, RESERVED_BYTE, 1, true).unwrap();
    unlock_bytes(&other, RESERVED_BYTE, 1).unwrap();
    // Direct repeated invocation on the still-live synthetic storage is
    // harmless; SQLite is never handed a stale methods pointer.
    assert_eq!(unsafe { ro_close(&mut failed.base) }, ffi::SQLITE_OK);
    assert!(failed.file.is_null());
    assert!(failed.base.pMethods.is_null());
    assert_eq!(id_of(&File::open(&path).unwrap()), Some(identity));
    for suffix in ["-wal", "-shm", "-journal"] {
        assert!(!path.with_file_name(format!("invented.sqlite3{suffix}")).exists());
    }
}

#[test]
fn m32_r3_two_sqlite_readers_retain_shared_until_last_connection_closes() {
    let root = OwnedRoot::new();
    let path = root.database();
    seed_invented_database(&path, 103);
    let held = OpenOptions::new().read(true).share_mode(SHARE_ALL)
        .open(&path).expect("new CI-owned fictional SQLite");
    let expected = id_of(&held).unwrap();
    let gate = RegisteredReadOnlyVfs::new(held);
    let contender = OpenOptions::new().read(true).share_mode(SHARE_ALL)
        .open(&path).unwrap();
    assert_eq!(id_of(&contender), Some(expected));
    let first = open_readonly(&path, &gate);
    let second = open_readonly(&path, &gate);
    first.execute_batch("BEGIN").unwrap();
    second.execute_batch("BEGIN").unwrap();
    let a: i64 = first.query_row("SELECT value FROM invented_r3", [], |r| r.get(0)).unwrap();
    let b: i64 = second.query_row("SELECT value FROM invented_r3", [], |r| r.get(0)).unwrap();
    assert_eq!((a, b), (103, 103));
    assert_eq!(gate.state.accepted.load(Ordering::SeqCst), 2);
    // Native SHARED byte ranges on two different ReOpenFile handles coexist,
    // but neither may be mistaken for a released lock.
    let both = lock_bytes(&contender, SHARED_FIRST, SHARED_SIZE, true).unwrap_err();
    assert_eq!(both.raw_os_error(), Some(ERROR_LOCK_VIOLATION));
    drop(first);
    let still_shared = lock_bytes(&contender, SHARED_FIRST, SHARED_SIZE, true).unwrap_err();
    assert_eq!(still_shared.raw_os_error(), Some(ERROR_LOCK_VIOLATION));
    let remains: i64 = second.query_row("SELECT value FROM invented_r3", [], |r| r.get(0)).unwrap();
    assert_eq!(remains, 103);
    drop(second);
    lock_bytes(&contender, SHARED_FIRST, SHARED_SIZE, true).unwrap();
    unlock_bytes(&contender, SHARED_FIRST, SHARED_SIZE).unwrap();
    assert_eq!(readonly_count(&path, &gate), 103);
    assert_eq!(id_of(&File::open(&path).unwrap()), Some(expected));
    for suffix in ["-wal", "-shm", "-journal"] {
        assert!(!path.with_file_name(format!("invented.sqlite3{suffix}")).exists());
    }
}

#[test]
fn m32_r4_readonly_preopened_vfs_without_xshm_refuses_live_wal_disposable() {
    let root = OwnedRoot::new();
    let path = root.database();
    seed_invented_database(&path, 107);
    // Only a newly invented, CI-owned database uses the stock Win32 writer.
    // Retain its connection so WAL/SHM still exist when our test-only
    // read-only v1 io_methods adapter attempts a NORMAL WAL-mode read.
    let writer = Connection::open(&path).expect("test-only WAL seed connection");
    let mode: String = writer.query_row("PRAGMA journal_mode=WAL", [], |r| r.get(0)).unwrap();
    assert_eq!(mode.to_ascii_lowercase(), "wal");
    writer.execute("INSERT INTO invented_r3(value) VALUES (109)", []).unwrap();
    let wal = root.0.join("invented.sqlite3-wal");
    let shm = root.0.join("invented.sqlite3-shm");
    assert!(fs::metadata(&wal).unwrap().len() > 0);
    assert!(fs::metadata(&shm).unwrap().len() > 0);

    let held = OpenOptions::new().read(true).share_mode(SHARE_ALL)
        .open(&path).expect("new CI-owned WAL-mode main, held read-only");
    let identity = id_of(&held).unwrap();
    let gate = RegisteredReadOnlyVfs::new(held);
    // The custom VFS has iVersion=1 and no xShmMap/xShmLock methods.
    // SQLite may reject at xOpen or at first SELECT. Either is a refusal.
    let attempt = Connection::open_with_flags_and_vfs(
        &path, OpenFlags::SQLITE_OPEN_READ_ONLY, gate.name()
    );
    if let Ok(reader) = attempt {
        let result: rusqlite::Result<i64> =
            reader.query_row("SELECT COUNT(*) FROM invented_r3", [], |r| r.get(0));
        assert!(result.is_err(), "NORMAL WAL must not silently bypass absent xShm methods");
        drop(reader);
    }
    assert_eq!(id_of(&File::open(&path).unwrap()), Some(identity));
    let count: i64 = writer.query_row(
        "SELECT COUNT(*) FROM invented_r3", [], |r| r.get(0)
    ).unwrap();
    assert_eq!(count, 2, "failed read-only WAL admission must not mutate the toy database");
    assert!(wal.exists());
    assert!(shm.exists());
    drop(writer);
    // No custom xShm forwarding, WAL recovery, marker or production admission.
}

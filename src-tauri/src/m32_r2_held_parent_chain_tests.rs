//! P1 R2 held-ancestor witness on disposable Windows CI file objects.
//! Complements #223's lexical/mutex/FileId prefix without changing its
//! five historical tests. Never opens SQLite or an existing operator profile.
//! A successful check stops at R4: WAL/SHM mapping and V7 admission remain
//! independently unproven. Held-directory IDs do NOT seal an arbitrary later
//! pathname-based SQLite xOpen or attest a predecessor after crash.

use std::{
    ffi::{c_void, OsStr, OsString},
    fs::{self, File, OpenOptions},
    io::{self, Write},
    os::windows::{ffi::{OsStrExt, OsStringExt}, fs::{MetadataExt, OpenOptionsExt}, io::AsRawHandle},
    path::{Path, PathBuf},
    process,
    ptr,
    sync::atomic::{AtomicUsize, Ordering},
    time::{SystemTime, UNIX_EPOCH},
};

const ROOT_PREFIX: &str = "fabulaxiom-r2-held-chain-";
const PROFILE: &str = "fictional-profile";
const DB_DIR: &str = "database";
const DB_FILE: &str = "new.sqlite3";
const FILE_ATTRIBUTE_REPARSE_POINT: u32 = 0x400;
const FILE_FLAG_BACKUP_SEMANTICS: u32 = 0x0200_0000;
const FILE_FLAG_OPEN_REPARSE_POINT: u32 = 0x0020_0000;
const FILE_READ_ATTRIBUTES: u32 = 0x0000_0080;
const FILE_SHARE_READ: u32 = 1;
const FILE_SHARE_WRITE: u32 = 2;
const WAIT_OBJECT_0: u32 = 0;
const ERROR_ALREADY_EXISTS: u32 = 183;

#[link(name = "kernel32")]
unsafe extern "system" {
    fn GetFinalPathNameByHandleW(handle: *mut c_void, path: *mut u16, size: u32, flags: u32) -> u32;
    fn GetFileInformationByHandleEx(handle: *mut c_void, class: i32, data: *mut c_void, size: u32) -> i32;
    fn CreateMutexW(attrs: *mut c_void, initial_owner: i32, name: *const u16) -> *mut c_void;
    fn WaitForSingleObject(handle: *mut c_void, timeout: u32) -> u32;
    fn ReleaseMutex(handle: *mut c_void) -> i32;
    fn CloseHandle(handle: *mut c_void) -> i32;
    fn GetLastError() -> u32;
}

#[repr(C)]
struct FileIdInfo { volume: u64, id: [u8; 16] }
type Identity = (u64, [u8; 16]);

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Refusal {
    NotCooperativelyOwned,
    UnsafeDirectory,
    UnexpectedPath,
    DirectoryChanged,
    MainFileChanged,
    UnknownSidecar,
    R4ShmMappingUnproven,
}

fn file_id(file: &File) -> Result<Identity, Refusal> {
    let mut info = std::mem::MaybeUninit::<FileIdInfo>::uninit();
    let ok = unsafe {
        GetFileInformationByHandleEx(file.as_raw_handle().cast(), 0x12,
            info.as_mut_ptr().cast(), std::mem::size_of::<FileIdInfo>() as u32)
    };
    if ok == 0 { return Err(Refusal::UnsafeDirectory); }
    let info = unsafe { info.assume_init() };
    Ok((info.volume, info.id))
}

// Normalized DOS name of this exact open object. Never open the returned
// string. Unknown or truncated names cannot authorize a fixture path.
fn final_name(file: &File) -> Result<PathBuf, Refusal> {
    let mut buffer = vec![0u16; 32_768];
    let len = unsafe {
        GetFinalPathNameByHandleW(file.as_raw_handle().cast(), buffer.as_mut_ptr(),
            buffer.len() as u32, 0)
    } as usize;
    if len == 0 || len >= buffer.len() { return Err(Refusal::UnexpectedPath); }
    Ok(PathBuf::from(OsString::from_wide(&buffer[..len])))
}

fn check_name(file: &File, expected: &Path) -> Result<(), Refusal> {
    let meta = file.metadata().map_err(|_| Refusal::UnexpectedPath)?;
    if meta.file_attributes() & FILE_ATTRIBUTE_REPARSE_POINT != 0
        || final_name(file)?.as_os_str() != expected.as_os_str()
    {
        return Err(Refusal::UnexpectedPath);
    }
    Ok(())
}

struct Root(PathBuf);
impl Root {
    fn fresh() -> Self {
        static SEQ: AtomicUsize = AtomicUsize::new(0);
        let tick = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_nanos();
        let root = std::env::temp_dir().join(format!("{ROOT_PREFIX}{}-{tick}-{}",
            process::id(), SEQ.fetch_add(1, Ordering::Relaxed)));
        fs::create_dir(&root).expect("new unique test-owned root");
        fs::create_dir(root.join(PROFILE)).unwrap();
        fs::create_dir(root.join(PROFILE).join(DB_DIR)).unwrap();
        Self(root)
    }
    fn profile(&self) -> PathBuf { self.0.join(PROFILE) }
    fn db_dir(&self) -> PathBuf { self.profile().join(DB_DIR) }
    fn main(&self) -> PathBuf { self.db_dir().join(DB_FILE) }
    fn parents(&self) -> [PathBuf; 3] { [self.0.clone(), self.profile(), self.db_dir()] }
    fn new_main(&self) -> File {
        OpenOptions::new().read(true).write(true).create_new(true).open(self.main())
            .expect("new-only fictional main, not a SQLite profile")
    }
    fn claim_name(&self) -> String {
        format!("Local\\Fabulaxiom-R2-Held-{}", self.0.file_name().unwrap().to_string_lossy())
    }
}
impl Drop for Root {
    fn drop(&mut self) {
        assert!(self.0.starts_with(std::env::temp_dir()));
        assert!(self.0.file_name().unwrap().to_string_lossy().starts_with(ROOT_PREFIX));
        fs::remove_dir_all(&self.0).expect("delete fixture root after handles are dropped");
    }
}

struct CooperativeClaim { handle: *mut c_void, held: bool }
impl CooperativeClaim {
    fn new(root: &Root) -> Self {
        let name = root.claim_name();
        assert!(name.starts_with("Local\\Fabulaxiom-R2-Held-"));
        let wide: Vec<u16> = OsStr::new(&name).encode_wide().chain(Some(0)).collect();
        let handle = unsafe { CreateMutexW(ptr::null_mut(), 0, wide.as_ptr()) };
        assert!(!handle.is_null(), "test-only Win32 mutex");
        assert_ne!(unsafe { GetLastError() }, ERROR_ALREADY_EXISTS, "unexpected preexisting fixture claim");
        let held = unsafe { WaitForSingleObject(handle, 0) } == WAIT_OBJECT_0;
        assert!(held, "fixture mutex claim must be uncontended");
        Self { handle, held }
    }
}
impl Drop for CooperativeClaim {
    fn drop(&mut self) {
        if self.held { assert_ne!(unsafe { ReleaseMutex(self.handle) }, 0); }
        assert_ne!(unsafe { CloseHandle(self.handle) }, 0);
    }
}

fn directory_handle(path: &Path) -> Result<File, Refusal> {
    let m = fs::symlink_metadata(path).map_err(|_| Refusal::UnsafeDirectory)?;
    if !m.is_dir() || m.file_attributes() & FILE_ATTRIBUTE_REPARSE_POINT != 0 {
        return Err(Refusal::UnsafeDirectory);
    }
    // Deny delete-sharing to make attempted rename observable. Names must
    // still be revalidated; this is NOT an atomic OS open proof for SQLite.
    OpenOptions::new()
        .access_mode(FILE_READ_ATTRIBUTES)
        .share_mode(FILE_SHARE_READ | FILE_SHARE_WRITE)
        .custom_flags(FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT)
        .open(path).map_err(|_| Refusal::UnsafeDirectory)
}

struct PinnedChain(Vec<(PathBuf, File, Identity)>);
impl PinnedChain {
    fn acquire(root: &Root) -> Result<Self, Refusal> {
        let mut pins = Vec::with_capacity(3);
        for path in root.parents() {
            let handle = directory_handle(&path)?;
            let id = file_id(&handle)?;
            let reopened = directory_handle(&path)?;
            if file_id(&reopened)? != id { return Err(Refusal::DirectoryChanged); }
            drop(reopened);
            pins.push((path, handle, id));
        }
        let chain = Self(pins);
        chain.revalidate(root)?;
        Ok(chain)
    }
    fn revalidate(&self, root: &Root) -> Result<(), Refusal> {
        if self.0.len() != 3 { return Err(Refusal::DirectoryChanged); }
        let expected_paths = root.parents();
        let anchor = final_name(&self.0[0].1)?;
        let canonical = [anchor.clone(), anchor.join(PROFILE), anchor.join(PROFILE).join(DB_DIR)];
        for (((path, held, id), expected), name) in self.0.iter().zip(&expected_paths).zip(&canonical) {
            if path != expected || file_id(held)? != *id {
                return Err(Refusal::DirectoryChanged);
            }
            check_name(held, name)?;
            let reopened = directory_handle(path).map_err(|_| Refusal::DirectoryChanged)?;
            if file_id(&reopened)? != *id { return Err(Refusal::DirectoryChanged); }
            check_name(&reopened, name)?;
        }
        Ok(())
    }
}

fn sidecars_absent(path: &Path) -> bool {
    ["-wal", "-shm", "-journal"].iter().all(|suffix| {
        path.with_file_name(format!("{DB_FILE}{suffix}")).symlink_metadata()
            .is_err_and(|e| e.kind() == io::ErrorKind::NotFound)
    })
}

fn boundary(root: &Root, claim: &CooperativeClaim, pins: &PinnedChain,
    expected_main_id: Identity) -> Result<(), Refusal>
{
    boundary_at(root, claim, pins, expected_main_id, &root.main())
}

fn boundary_at(root: &Root, claim: &CooperativeClaim, pins: &PinnedChain,
    expected_main_id: Identity, candidate: &Path) -> Result<(), Refusal>
{
    if !claim.held { return Err(Refusal::NotCooperativelyOwned); }
    // Only the exact generated spelling is allowed. No normalization of input,
    // device lookup, or alternate data stream open before this comparison.
    if candidate.as_os_str() != root.main().as_os_str() {
        return Err(Refusal::UnexpectedPath);
    }
    pins.revalidate(root)?;
    if !sidecars_absent(candidate) { return Err(Refusal::UnknownSidecar); }
    let main = OpenOptions::new().read(true).custom_flags(FILE_FLAG_OPEN_REPARSE_POINT)
        .open(candidate).map_err(|_| Refusal::MainFileChanged)?;
    if file_id(&main)? != expected_main_id { return Err(Refusal::MainFileChanged); }
    let expected = final_name(&pins.0[0].1)?.join(PROFILE).join(DB_DIR).join(DB_FILE);
    check_name(&main, &expected)?;
    pins.revalidate(root)?;
    Ok(())
}

fn stop_after_bound_fixture_prefix(root: &Root, claim: &CooperativeClaim,
    pins: &PinnedChain, expected: Identity) -> Refusal
{
    match boundary(root, claim, pins, expected) {
        Err(e) => e,
        Ok(()) => Refusal::R4ShmMappingUnproven,
    }
}

#[test]
fn m32_p1_r2_held_parent_handles_and_main_id_stop_at_unmapped_shm() {
    let root = Root::fresh();
    let main = root.new_main();
    let expected = file_id(&main).unwrap();
    let claim = CooperativeClaim::new(&root);
    let pins = PinnedChain::acquire(&root).unwrap();
    assert_eq!(boundary(&root, &claim, &pins, expected), Ok(()));
    assert_eq!(stop_after_bound_fixture_prefix(&root, &claim, &pins, expected),
        Refusal::R4ShmMappingUnproven);
    let mut stream = root.main().into_os_string();
    stream.push(":fictional-stream");
    for candidate in [PathBuf::from(stream), PathBuf::from(r"\\.\NUL"),
        PathBuf::from(r"\\?\C:\fictional-profile\database\new.sqlite3")]
    {
        assert_eq!(boundary_at(&root, &claim, &pins, expected, &candidate),
            Err(Refusal::UnexpectedPath));
    }
    // An identity alone must not make an unrelated path acceptable.
    assert_eq!(check_name(&main, &final_name(&pins.0[2].1).unwrap().join("other.sqlite3")),
        Err(Refusal::UnexpectedPath));
    drop(pins);
    drop(main);

    // Both ends of the junction stay inside this fresh TEMP fixture. Use
    // fixed relative names only. Never interpolate a path into the shell.
    let target = root.0.join("owned-target");
    fs::rename(root.profile(), &target).unwrap();
    let cmd = PathBuf::from(std::env::var_os("SystemRoot").expect("Windows system root"))
        .join("System32").join("cmd.exe");
    let status = process::Command::new(cmd)
        .current_dir(&root.0)
        .args(["/D", "/C", "mklink", "/J", PROFILE, "owned-target"])
        .status().expect("create a local, disposable junction");
    assert!(status.success(), "fixture junction required");
    let meta = fs::symlink_metadata(root.profile()).unwrap();
    assert_ne!(meta.file_attributes() & FILE_ATTRIBUTE_REPARSE_POINT, 0);
    let refused = matches!(PinnedChain::acquire(&root), Err(Refusal::UnsafeDirectory));
    fs::remove_dir(root.profile()).expect("unlink only the disposable junction");
    assert!(refused, "reject the junction before looking up its child");
    assert_eq!(file_id(&File::open(target.join(DB_DIR).join(DB_FILE)).unwrap()), Ok(expected));
}

#[test]
fn m32_p1_r2_parent_rename_while_held_is_denied_or_detected() {
    let root = Root::fresh();
    let main = root.new_main();
    let expected = file_id(&main).unwrap();
    let claim = CooperativeClaim::new(&root);
    let pins = PinnedChain::acquire(&root).unwrap();
    let profile = root.profile();
    let moved = root.0.join("profile-displaced");
    match fs::rename(&profile, &moved) {
        Err(_) => {
            assert_eq!(boundary(&root, &claim, &pins, expected), Ok(()));
        }
        Ok(()) => {
            // A filesystem accepting a move must not be mistaken for an
            // authenticated old pathname. Close pins before restoring.
            assert!(boundary(&root, &claim, &pins, expected).is_err());
            drop(pins);
            drop(main);
            fs::rename(&moved, &profile).expect("restore only disposable fixture");
            return;
        }
    }
    assert_eq!(stop_after_bound_fixture_prefix(&root, &claim, &pins, expected),
        Refusal::R4ShmMappingUnproven);
}

#[test]
fn m32_p1_r2_parent_pins_do_not_authenticate_replaced_main_name() {
    let root = Root::fresh();
    let first = root.new_main();
    let old_id = file_id(&first).unwrap();
    drop(first);
    let displaced = root.db_dir().join("displaced-fiction.sqlite3");
    fs::rename(root.main(), &displaced).expect("move new empty fixture main");
    let mut replacement = root.new_main();
    replacement.write_all(b"fiction only").unwrap();
    assert_ne!(file_id(&replacement).unwrap(), old_id);
    let claim = CooperativeClaim::new(&root);
    let pins = PinnedChain::acquire(&root).unwrap();
    assert_eq!(boundary(&root, &claim, &pins, old_id),
        Err(Refusal::MainFileChanged));
    assert!(fs::read(&displaced).unwrap().is_empty());
}

#[test]
fn m32_p1_r2_pinned_chain_refuses_unexpected_sidecar_without_editing_it() {
    for suffix in ["-wal", "-shm", "-journal"] {
        let root = Root::fresh();
        let main = root.new_main();
        let expected = file_id(&main).unwrap();
        let claim = CooperativeClaim::new(&root);
        let pins = PinnedChain::acquire(&root).unwrap();
        let sentinel = root.db_dir().join(format!("{DB_FILE}{suffix}"));
        fs::write(&sentinel, b"untrusted-fixture-sentinel").unwrap();
        assert_eq!(boundary(&root, &claim, &pins, expected), Err(Refusal::UnknownSidecar));
        assert_eq!(fs::read(&sentinel).unwrap(), b"untrusted-fixture-sentinel");
    }

    // M32-022: reject an ambiguous pair before any SQLite open. Inert bytes
    // only. No live WAL, valid hot journal or recovery is exercised here.
    let root = Root::fresh();
    let mut main = root.new_main();
    main.write_all(b"fictional-main-only").unwrap();
    let expected = file_id(&main).unwrap();
    let claim = CooperativeClaim::new(&root);
    let pins = PinnedChain::acquire(&root).unwrap();
    assert_eq!(boundary(&root, &claim, &pins, expected), Ok(()));

    let journal = root.db_dir().join(format!("{DB_FILE}-journal"));
    let wal = root.db_dir().join(format!("{DB_FILE}-wal"));
    let journal_bytes = [0x5a_u8; 1024];
    let truncated_wal = b"incomplete-wal";
    fs::write(&journal, journal_bytes).unwrap();
    // Matching bytes alone would miss replacement with a different object.
    // Keep the original file objects alive across both refusal decisions.
    let journal_handle = File::open(&journal).unwrap();
    let journal_id = file_id(&journal_handle).unwrap();
    assert_ne!(journal_id, expected);
    assert_eq!(boundary(&root, &claim, &pins, expected), Err(Refusal::UnknownSidecar));
    assert_eq!(file_id(&File::open(&journal).unwrap()), Ok(journal_id));
    assert_eq!(fs::read(&journal).unwrap(), journal_bytes.as_slice());
    fs::write(&wal, truncated_wal).unwrap();
    let wal_handle = File::open(&wal).unwrap();
    let wal_id = file_id(&wal_handle).unwrap();
    assert_ne!(wal_id, expected);
    assert_ne!(wal_id, journal_id);
    assert_eq!(stop_after_bound_fixture_prefix(&root, &claim, &pins, expected),
        Refusal::UnknownSidecar);
    assert_eq!(file_id(&File::open(&wal).unwrap()), Ok(wal_id));
    assert_eq!(file_id(&File::open(&journal).unwrap()), Ok(journal_id));
    assert_eq!(fs::read(&wal).unwrap(), truncated_wal.as_slice());
    assert_eq!(fs::read(&journal).unwrap(), journal_bytes.as_slice());
    assert_eq!(fs::read(root.main()).unwrap(), b"fictional-main-only");
    assert_eq!(file_id(&File::open(root.main()).unwrap()), Ok(expected));
    assert_eq!(fs::read_dir(root.db_dir()).unwrap().count(), 3);
}

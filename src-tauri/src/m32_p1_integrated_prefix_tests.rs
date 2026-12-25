//! P1 bounded R1–R4 *pre-admission* Windows CI test chain.
//! Every file is created under a new %TEMP% root by this Rust test binary.
//! There is no SQLite open, recovery, Tauri registration or writer token.
//! This integrates real Win32 mutex and FILE_ID_INFO checks, but deliberately
//! leaves R2 ancestor pinning and R4 WAL/SHM mapping NOT_PROVEN.
//! Passing a preflight never grants EXISTING_PROFILE or v7 writer admission.

use std::{
    ffi::{c_void, OsStr},
    fs::{self, File, OpenOptions},
    io::{self, Write},
    os::windows::{ffi::OsStrExt, fs::MetadataExt, io::AsRawHandle},
    path::{Path, PathBuf},
    process,
    ptr,
    sync::atomic::{AtomicUsize, Ordering},
    time::{SystemTime, UNIX_EPOCH},
};

const ROOT_PREFIX: &str = "fabulaxiom-p1-prefix-fixture-";
const WAIT_OBJECT_0: u32 = 0;
const WAIT_ABANDONED: u32 = 0x80;
const ERROR_ALREADY_EXISTS: u32 = 183;
const FILE_ATTRIBUTE_REPARSE_POINT: u32 = 0x400;

#[link(name = "kernel32")]
unsafe extern "system" {
    fn CreateMutexW(attributes: *mut c_void, initial_owner: i32, name: *const u16) -> *mut c_void;
    fn WaitForSingleObject(handle: *mut c_void, milliseconds: u32) -> u32;
    fn ReleaseMutex(handle: *mut c_void) -> i32;
    fn CloseHandle(handle: *mut c_void) -> i32;
    fn GetLastError() -> u32;
    fn GetFileInformationByHandleEx(handle: *mut c_void, class: i32, data: *mut c_void, size: u32) -> i32;
}

#[repr(C)]
struct FileIdInfo { volume: u64, id: [u8; 16] }

type Identity = (u64, [u8; 16]);

fn file_id(file: &File) -> Result<Identity, &'static str> {
    let mut info = std::mem::MaybeUninit::<FileIdInfo>::uninit();
    let code = unsafe {
        GetFileInformationByHandleEx(file.as_raw_handle().cast(), 0x12,
            info.as_mut_ptr().cast(), std::mem::size_of::<FileIdInfo>() as u32)
    };
    if code == 0 { return Err("FILE_ID_INFO_UNAVAILABLE"); }
    let info = unsafe { info.assume_init() };
    Ok((info.volume, info.id))
}

struct Disposable(PathBuf);
impl Disposable {
    fn new() -> Self {
        static SEQ: AtomicUsize = AtomicUsize::new(0);
        let tick = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_nanos();
        let root = std::env::temp_dir().join(format!("{ROOT_PREFIX}{}-{tick}-{}",
            process::id(), SEQ.fetch_add(1, Ordering::Relaxed)));
        fs::create_dir(&root).expect("create a new, fixture-owned %TEMP% directory");
        Self(root)
    }
    fn main(&self) -> PathBuf { self.0.join("new.sqlite3") }
    fn new_main(&self) -> File {
        OpenOptions::new().read(true).write(true).create_new(true)
            .open(self.main()).expect("CREATE_NEW only in a fresh fixture root")
    }
    fn mutex_name(&self) -> String {
        format!("Local\\Fabulaxiom-P1-Prefix-{}",
            self.0.file_name().unwrap().to_string_lossy())
    }
}
impl Drop for Disposable {
    fn drop(&mut self) {
        assert!(self.0.starts_with(std::env::temp_dir()));
        assert!(self.0.file_name().unwrap().to_string_lossy().starts_with(ROOT_PREFIX));
        fs::remove_dir_all(&self.0).expect("cleanup only own disposable fixture root");
    }
}

// M32-010. Both principals are invented. The descriptors are parsed in memory
// and never applied to the file, the mutex or any user account.
const FIXTURE_OWNER: &str = "S-1-5-21-101-202-303-1001";
const OTHER_OWNER: &str = "S-1-5-21-101-202-303-1002";
const OWNER_INFO: u32 = 1;
const DACL_INFO: u32 = 4;

#[link(name = "advapi32")]
unsafe extern "system" {
    fn ConvertStringSecurityDescriptorToSecurityDescriptorW(
        sddl: *const u16, revision: u32, descriptor: *mut *mut c_void, size: *mut u32,
    ) -> i32;
    fn ConvertSecurityDescriptorToStringSecurityDescriptorW(
        descriptor: *mut c_void, revision: u32, fields: u32, sddl: *mut *mut u16, size: *mut u32,
    ) -> i32;
}

#[link(name = "kernel32")]
unsafe extern "system" {
    fn LocalFree(buffer: *mut c_void) -> *mut c_void;
    fn lstrlenW(text: *const u16) -> i32;
}

struct LocalBuffer(*mut c_void);
impl Drop for LocalBuffer {
    fn drop(&mut self) {
        // Only successful SDDL conversion outputs are wrapped here.
        unsafe { LocalFree(self.0); }
    }
}

fn descriptor_field(sddl: &str, fields: u32) -> Vec<u16> {
    assert!(!sddl.contains('\0'));
    let input: Vec<u16> = sddl.encode_utf16().chain(Some(0)).collect();
    let mut raw = ptr::null_mut();
    let ok = unsafe {
        ConvertStringSecurityDescriptorToSecurityDescriptorW(input.as_ptr(), 1, &mut raw, ptr::null_mut())
    };
    assert!(ok != 0 && !raw.is_null(), "fixture descriptor must parse");
    let descriptor = LocalBuffer(raw);
    let mut output = ptr::null_mut();
    let ok = unsafe {
        ConvertSecurityDescriptorToStringSecurityDescriptorW(
            descriptor.0, 1, fields, &mut output, ptr::null_mut(),
        )
    };
    assert!(ok != 0 && !output.is_null(), "fixture field must convert");
    let _text = LocalBuffer(output.cast());
    // Win32 returns a NUL-terminated UTF-16 string. Copy before LocalFree.
    let len = unsafe { lstrlenW(output) };
    assert!(len > 0);
    unsafe { std::slice::from_raw_parts(output, len as usize) }.to_vec()
}

fn fixture_sddl(owner: &str, trustee: &str, flags: &str) -> String {
    format!("O:{owner}D:P(A;{flags};GA;;;{trustee})")
}

// Exact allow-list for a protected single-ACE fixture, not an access check
// against the caller's token or a proof of the live object's security.
fn check_fixture_claim(root: &Disposable, mutex: &ClaimedMutex, sddl: &str) -> Result<(), Refusal> {
    if mutex.name != root.mutex_name() { return Err(Refusal::ForeignProfile); }
    if mutex.preexisting { return Err(Refusal::SessionNameCollision); }
    if !mutex.held { return Err(Refusal::MutexNotClaimed); }
    let expected = fixture_sddl(FIXTURE_OWNER, FIXTURE_OWNER, "");
    if descriptor_field(sddl, OWNER_INFO) != descriptor_field(&expected, OWNER_INFO) {
        return Err(Refusal::ForeignOwner);
    }
    if descriptor_field(sddl, DACL_INFO) != descriptor_field(&expected, DACL_INFO) {
        return Err(Refusal::UnexpectedDacl);
    }
    Ok(())
}

struct ClaimedMutex { handle: *mut c_void, held: bool, name: String, preexisting: bool }
impl ClaimedMutex {
    fn fresh(name: &str) -> (Self, bool) {
        assert!(name.starts_with("Local\\Fabulaxiom-P1-Prefix-"));
        let session_name = name.to_owned();
        let name: Vec<u16> = OsStr::new(name).encode_wide().chain(Some(0)).collect();
        let handle = unsafe { CreateMutexW(ptr::null_mut(), 0, name.as_ptr()) };
        let preexisting = unsafe { GetLastError() == ERROR_ALREADY_EXISTS };
        assert!(!handle.is_null(), "test-owned CreateMutexW");
        (Self { handle, held: false, name: session_name, preexisting }, preexisting)
    }
    fn claim(&mut self) -> Result<u32, Refusal> {
        if self.preexisting || self.held { return Err(Refusal::SessionNameCollision); }
        let code = unsafe { WaitForSingleObject(self.handle, 0) };
        if code == WAIT_ABANDONED {
            // An abandoned wait transfers ownership, but cannot establish a clean claim.
            assert_ne!(unsafe { ReleaseMutex(self.handle) }, 0);
        }
        if code != WAIT_OBJECT_0 { return Err(Refusal::MutexNotClaimed); }
        self.held = true;
        Ok(code)
    }
}
impl Drop for ClaimedMutex {
    fn drop(&mut self) {
        if self.held {
            assert_ne!(unsafe { ReleaseMutex(self.handle) }, 0);
        }
        assert_ne!(unsafe { CloseHandle(self.handle) }, 0);
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Refusal {
    UntrustedNamespace, Sidecar, IdentityMismatch, MutexNotClaimed,
    R2AncestorsNotPinned, R4MappingNotProven, R5SchemaUnverified,
    R7PredecessorUnknown,
    ForeignProfile, SessionNameCollision, ForeignOwner, UnexpectedDacl,
    ExistingProfileDenied, ForeignSession, UnexpectedIntegrity, ForeignThread,
}

fn safe_path(root: &Disposable, path: &Path) -> bool {
    if path != root.main() || path.file_name() != Some(OsStr::new("new.sqlite3")) {
        return false;
    }
    if !root.0.starts_with(std::env::temp_dir()) ||
        !root.0.file_name().unwrap().to_string_lossy().starts_with(ROOT_PREFIX) {
        return false;
    }
    for p in [root.0.as_path(), path] {
        match p.symlink_metadata() {
            Ok(metadata) if metadata.file_attributes() & FILE_ATTRIBUTE_REPARSE_POINT == 0 => {}
            _ => return false,
        }
    }
    true
}

fn sidecars_absent(path: &Path) -> bool {
    // Missing means absent, any other I/O error or dangling link means STOP.
    ["-wal", "-shm", "-journal"].iter().all(|suffix| {
        path.with_file_name(format!("new.sqlite3{suffix}")).symlink_metadata()
            .is_err_and(|error| error.kind() == io::ErrorKind::NotFound)
    })
}

/// Observes R1/R3 real objects and a limited R2/R4 lexical preflight.
/// This is NOT pre-xOpen atomic identity and not a schema/actor proof.
fn observed_prefix(root: &Disposable, held: bool, file: &File,
    expected: Identity) -> Result<(), Refusal>
{
    if !held { return Err(Refusal::MutexNotClaimed); }
    if !safe_path(root, &root.main()) { return Err(Refusal::UntrustedNamespace); }
    if !sidecars_absent(&root.main()) { return Err(Refusal::Sidecar); }
    if file_id(file).ok() != Some(expected) { return Err(Refusal::IdentityMismatch); }
    Ok(())
}

fn next_gate_after_observation(root: &Disposable, held: bool, file: &File,
    expected: Identity) -> Refusal
{
    match observed_prefix(root, held, file, expected) {
        Err(reason) => reason,
        // A successful lexical preflight/handle observation is deliberately
        // NOT an R2 ancestor-handle pin and certainly not R5–R9 admission.
        Ok(()) => Refusal::R2AncestorsNotPinned,
    }
}

fn restart_without_durable_predecessor_evidence() -> Refusal {
    Refusal::R7PredecessorUnknown
}

// M32-009: cooperative same-SID model only. The identity, session and mandatory
// integrity RID are invented inputs. No account lookup or ACL modification.
// A hostile equal-SID process is outside this model. Local mutex uniqueness
// alone cannot establish identity or exclude another Windows session.
#[derive(Clone, Copy)]
enum ProfileScope { NewOnly, ExistingProfile }

#[derive(Clone, Copy)]
struct FixturePrincipal {
    sid: &'static str,
    session: u32,
    integrity_rid: u32,
    scope: ProfileScope,
}

const NEW_FIXTURE_PRINCIPAL: FixturePrincipal = FixturePrincipal {
    sid: FIXTURE_OWNER, session: 17, integrity_rid: 0x2000, scope: ProfileScope::NewOnly,
};

fn check_new_principal(caller: FixturePrincipal) -> Result<(), Refusal> {
    if matches!(caller.scope, ProfileScope::ExistingProfile) {
        return Err(Refusal::ExistingProfileDenied);
    }
    if caller.sid != NEW_FIXTURE_PRINCIPAL.sid { return Err(Refusal::ForeignOwner); }
    if caller.session != NEW_FIXTURE_PRINCIPAL.session { return Err(Refusal::ForeignSession); }
    if caller.integrity_rid != NEW_FIXTURE_PRINCIPAL.integrity_rid {
        return Err(Refusal::UnexpectedIntegrity);
    }
    Ok(())
}

// Keep the original file and borrowed mutex together for the entire check.
// Success advances only to the next refusal, never to an SQLite opener.
struct NewFixtureOwner<'a> {
    root: &'a Disposable,
    mutex: &'a ClaimedMutex,
    creator: std::thread::ThreadId,
    file: File,
    identity: Identity,
}

impl<'a> NewFixtureOwner<'a> {
    fn create(root: &'a Disposable, mutex: &'a ClaimedMutex,
        caller: FixturePrincipal, descriptor: &str) -> Result<Self, Refusal>
    {
        check_new_principal(caller)?;
        check_fixture_claim(root, mutex, descriptor)?;
        let file = root.new_main(); // CREATE_NEW, no adoption of an existing profile
        let identity = file_id(&file).expect("native FILE_ID_INFO on created fixture main");
        Ok(Self { root, mutex, creator: std::thread::current().id(), file, identity })
    }

    fn next_gate(&self, caller: FixturePrincipal, descriptor: &str) -> Refusal {
        if let Err(reason) = check_new_principal(caller) { return reason; }
        if std::thread::current().id() != self.creator { return Refusal::ForeignThread; }
        if let Err(reason) = check_fixture_claim(self.root, self.mutex, descriptor) {
            return reason;
        }
        next_gate_after_observation(self.root, self.mutex.held, &self.file, self.identity)
    }
}

#[test]
fn m32_p1_prefix_fresh_claim_fileid_still_stops_before_sqlite() {
    let root = Disposable::new();
    let (mut mutex, existed) = ClaimedMutex::fresh(&root.mutex_name());
    assert!(!existed);
    assert_eq!(mutex.claim(), Ok(WAIT_OBJECT_0));
    let descriptor = fixture_sddl(FIXTURE_OWNER, FIXTURE_OWNER, "");
    let valid = NEW_FIXTURE_PRINCIPAL;
    let existing = FixturePrincipal { scope: ProfileScope::ExistingProfile, ..valid };
    assert!(matches!(NewFixtureOwner::create(&root, &mutex, existing, &descriptor),
        Err(Refusal::ExistingProfileDenied)));
    assert!(!root.main().try_exists().unwrap());
    let owner = NewFixtureOwner::create(&root, &mutex, valid, &descriptor).unwrap();
    assert_eq!(observed_prefix(&root, mutex.held, &owner.file, owner.identity), Ok(()));
    assert_eq!(owner.next_gate(valid, &descriptor), Refusal::R2AncestorsNotPinned);
    for (caller, refusal) in [
        (existing, Refusal::ExistingProfileDenied),
        (FixturePrincipal { sid: OTHER_OWNER, ..valid }, Refusal::ForeignOwner),
        (FixturePrincipal { session: 18, ..valid }, Refusal::ForeignSession),
        (FixturePrincipal { integrity_rid: 0x1000, ..valid }, Refusal::UnexpectedIntegrity),
        (FixturePrincipal { integrity_rid: 0x3000, ..valid }, Refusal::UnexpectedIntegrity),
    ] {
        assert_eq!(owner.next_gate(caller, &descriptor), refusal);
    }
    let foreign_dacl = fixture_sddl(FIXTURE_OWNER, OTHER_OWNER, "");
    assert_eq!(owner.next_gate(valid, &foreign_dacl), Refusal::UnexpectedDacl);
    assert_eq!(owner.next_gate(valid, &descriptor), Refusal::R2AncestorsNotPinned);
    assert_eq!(restart_without_durable_predecessor_evidence(), Refusal::R7PredecessorUnknown);
}

#[test]
fn m32_p1_prefix_file_identity_substitution_refuses_without_sqlite() {
    let root = Disposable::new();
    let original = root.new_main();
    let expected = file_id(&original).unwrap();
    drop(original);
    let moved = root.0.join("renamed-invented.sqlite3");
    fs::rename(root.main(), &moved).unwrap();
    let replacement = root.new_main();
    assert_ne!(file_id(&replacement).unwrap(), expected);
    let (mut mutex, existed) = ClaimedMutex::fresh(&root.mutex_name());
    assert!(!existed);
    assert_eq!(mutex.claim(), Ok(WAIT_OBJECT_0));
    assert_eq!(observed_prefix(&root, mutex.held, &replacement, expected),
        Err(Refusal::IdentityMismatch));
    assert_eq!(fs::read(&moved).unwrap(), Vec::<u8>::new());
}

#[test]
fn m32_p1_prefix_unknown_sidecars_refuse_and_preserve_sentinel() {
    for suffix in ["-wal", "-shm", "-journal"] {
        let root = Disposable::new();
        let file = root.new_main();
        let id = file_id(&file).unwrap();
        let sidecar = root.0.join(format!("new.sqlite3{suffix}"));
        File::create(&sidecar).unwrap().write_all(b"unknown-provenance").unwrap();
        let (mut mutex, existed) = ClaimedMutex::fresh(&root.mutex_name());
        assert!(!existed);
        assert_eq!(mutex.claim(), Ok(WAIT_OBJECT_0));
        assert_eq!(observed_prefix(&root, mutex.held, &file, id),
            Err(Refusal::Sidecar));
        assert_eq!(fs::read(&sidecar).unwrap(), b"unknown-provenance");
    }
}

#[test]
fn m32_p1_prefix_unclaimed_or_destroyed_mutex_never_attests_previous_owner() {
    let root = Disposable::new();
    let file = root.new_main();
    let id = file_id(&file).unwrap();
    let name = root.mutex_name();
    let (mut first, existed) = ClaimedMutex::fresh(&name);
    assert!(!existed);
    assert_eq!(observed_prefix(&root, first.held, &file, id),
        Err(Refusal::MutexNotClaimed));
    let valid = fixture_sddl(FIXTURE_OWNER, FIXTURE_OWNER, "");
    assert_eq!(check_fixture_claim(&root, &first, &valid), Err(Refusal::MutexNotClaimed));
    assert_eq!(first.claim(), Ok(WAIT_OBJECT_0));
    assert_eq!(check_fixture_claim(&root, &first, &valid), Ok(()));
    assert_eq!(check_fixture_claim(&Disposable::new(), &first, &valid), Err(Refusal::ForeignProfile));

    let foreign = fixture_sddl(OTHER_OWNER, FIXTURE_OWNER, "");
    assert_eq!(check_fixture_claim(&root, &first, &foreign), Err(Refusal::ForeignOwner));
    for dacl in [
        fixture_sddl(FIXTURE_OWNER, OTHER_OWNER, ""),
        fixture_sddl(FIXTURE_OWNER, FIXTURE_OWNER, "ID"),
        fixture_sddl(FIXTURE_OWNER, FIXTURE_OWNER, "OICI"),
    ] {
        assert_eq!(check_fixture_claim(&root, &first, &dacl), Err(Refusal::UnexpectedDacl));
    }

    // Reopening the same Local name returns a second handle. Never wait on it:
    // Windows mutex acquisition on this same thread could succeed recursively.
    let (mut collision, already_exists) = ClaimedMutex::fresh(&name);
    assert!(already_exists);
    assert_eq!(collision.claim(), Err(Refusal::SessionNameCollision));
    assert_eq!(check_fixture_claim(&root, &collision, &valid), Err(Refusal::SessionNameCollision));
    assert!(!collision.held);
    drop(collision);
    assert_eq!(check_fixture_claim(&root, &first, &valid), Ok(()));
    drop(first);
    let (mut successor, existed) = ClaimedMutex::fresh(&name);
    assert!(!existed, "a fresh free mutex cannot prove a predecessor cleanly closed SQLite");
    assert_eq!(successor.claim(), Ok(WAIT_OBJECT_0));
    assert_eq!(restart_without_durable_predecessor_evidence(),
        Refusal::R7PredecessorUnknown);
    assert_eq!(next_gate_after_observation(&root, successor.held, &file, id),
        Refusal::R2AncestorsNotPinned);
}

#[test]
fn m32_p1_prefix_rejects_path_escape_even_if_main_name_matches() {
    let root = Disposable::new();
    let file = root.new_main();
    let id = file_id(&file).unwrap();
    let (mut mutex, existed) = ClaimedMutex::fresh(&root.mutex_name());
    assert!(!existed);
    assert_eq!(mutex.claim(), Ok(WAIT_OBJECT_0));
    assert!(!safe_path(&root, &root.0.join("outside").join("new.sqlite3")));
    assert_eq!(observed_prefix(&root, mutex.held, &file, id), Ok(()));
    assert_eq!(next_gate_after_observation(&root, mutex.held, &file, id),
        Refusal::R2AncestorsNotPinned);
}

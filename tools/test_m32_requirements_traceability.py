"""104 M3.2 requirement-to-evidence rows and phase-scope checks; repository reads only."""
from pathlib import Path
import json
import re
import unittest
from m32_041_closure_contract import qualification_041
from m32_038_closure_contract import qualification_038
from m32_050_closure_contract import qualification, legacy_gate_valid, forged_checked
from m32_007_closure_contract import qualification_007
from m32_101_closure_contract import qualification_101
from m32_066_closure_contract import qualification_066
from m32_065_closure_contract import qualification_065
from m32_063_closure_contract import qualification_063
from m32_055_closure_contract import qualification_055
from m32_057_closure_contract import qualification_057
from m32_056_closure_contract import qualification_056
from m32_062_closure_contract import qualification_062
from m32_080_closure_contract import qualification_080
from m32_082_closure_contract import qualification_082
from m32_081_closure_contract import qualification_081
from m32_059_closure_contract import qualification_059
from m32_061_closure_contract import qualification_061
from m32_053_closure_contract import qualification_053
from m32_052_closure_contract import qualification_052
from m32_079_closure_contract import qualification_079
from m32_060_closure_contract import qualification_060
from m32_058_closure_contract import qualification_058
from m32_083_closure_contract import qualification_083
from m32_054_closure_contract import qualification_054
from m32_086_closure_contract import qualification_086
from m32_078_closure_contract import qualification_078
from m32_092_093_closure_contract import qualification_security
from m32_064_closure_contract import qualification_064
from m32_015_closure_contract import qualification_015
from m32_019_closure_contract import qualification_019
from m32_017_closure_contract import qualification_017
from m32_014_closure_contract import qualification_014
from m32_020_closure_contract import qualification_020
from m32_016_closure_contract import qualification_016
from m32_018_closure_contract import qualification_018
from m32_013_closure_contract import qualification_013
from m32_012_closure_contract import qualification_012
from m32_011_closure_contract import qualification_011
from m32_010_084_closure_contract import qualification_windows
from m32_024_029_closure_contract import qualification_refusals
from m32_023_028_closure_contract import qualification_lifetime

R7_TARGETS = {
    "M32-025": "src-tauri/src/m32_sqlite_vfs_preopen_tests.rs",
    "M32-026": "src-tauri/src/m32_d3b5_phase_matrix_tests.rs",
    "M32-027": "docs/qualification/M3_2_V7_P1_R7_SQLITE_NATIVE_RECOVERY_VS_PROFILE_ADMISSION_DECISION_20261029.md",
}

ROOT = Path(__file__).resolve().parents[1]
CHECK = (ROOT / "docs/continuity/M3_2_COMPLETION_MASTER_CHECKLIST_20261109.md").read_text(encoding="utf-8")
MATRIX = json.loads((ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json").read_text(encoding="utf-8"))
SCOPE = (ROOT / "docs/qualification/M3_2_SCOPE_BOUNDARY_20261111.md").read_text(encoding="utf-8")
ROADMAP = (ROOT / "docs/roadmap/FABULAXIOM_ROADMAP_V1.md").read_text(encoding="utf-8")
TASK = re.compile(r"^- \[([ x])\] \*\*(M32-\d{3})\*\* (.+?)\s*$", re.M)

SCOPED_CLOSED_IDS = frozenset({
    "M32-001", "M32-002", "M32-003", "M32-004", "M32-005", "M32-006", "M32-037", "M32-049", "M32-051",
    "M32-069", "M32-070", "M32-071", "M32-072", "M32-073", "M32-074", "M32-075", "M32-076", "M32-094", "M32-095", "M32-096", "M32-104",
})

M32_050_PROOF = qualification(CHECK, MATRIX)
if M32_050_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-050"}
M32_007_PROOF = qualification_007(CHECK, MATRIX)
if M32_007_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-007"}
M32_101_PROOF = qualification_101(CHECK, MATRIX)
if M32_101_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-101"}
M32_066_PROOF = qualification_066(CHECK, MATRIX)
if M32_066_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-066"}
M32_065_PROOF = qualification_065(CHECK, MATRIX)
if M32_065_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-065"}
M32_063_PROOF = qualification_063(CHECK, MATRIX)
if M32_063_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-063"}
M32_055_PROOF = qualification_055(CHECK, MATRIX)
if M32_055_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-055"}
M32_057_PROOF = qualification_057(CHECK, MATRIX)
if M32_057_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-057"}
M32_056_PROOF = qualification_056(CHECK, MATRIX)
if M32_056_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-056"}
M32_062_PROOF = qualification_062(CHECK, MATRIX)
if M32_062_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-062"}
M32_080_PROOF = qualification_080(CHECK, MATRIX)
if M32_080_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-080"}
M32_082_PROOF = qualification_082(CHECK, MATRIX)
if M32_082_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-082"}
M32_081_PROOF = qualification_081(CHECK, MATRIX)
if M32_081_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-081"}
M32_059_PROOF = qualification_059(CHECK, MATRIX)
if M32_059_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-059"}
M32_061_PROOF = qualification_061(CHECK, MATRIX)
if M32_061_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-061"}
M32_053_PROOF = qualification_053(CHECK, MATRIX)
if M32_053_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-053"}
M32_079_PROOF = qualification_079(CHECK, MATRIX)
if M32_079_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-079"}
M32_060_PROOF = qualification_060(CHECK, MATRIX)
if M32_060_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-060"}
M32_058_PROOF = qualification_058(CHECK, MATRIX)
if M32_058_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-058"}
M32_083_PROOF = qualification_083(CHECK, MATRIX)
if M32_083_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-083"}
M32_054_PROOF = qualification_054(CHECK, MATRIX)
if M32_054_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-054"}
M32_086_PROOF = qualification_086(CHECK, MATRIX)
if M32_086_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-086"}
M32_078_PROOF = qualification_078(CHECK, MATRIX)
if M32_078_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-078"}
SECURITY_PROOFS = {task: proof for task in ("M32-092", "M32-093")
                   if (proof := qualification_security(CHECK, task, MATRIX)) is not None}
SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | SECURITY_PROOFS.keys()
M32_064_PROOF = qualification_064(CHECK, MATRIX)
if M32_064_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-064"}
M32_015_PROOF = qualification_015(CHECK, MATRIX)
if M32_015_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-015"}
M32_019_PROOF = qualification_019(CHECK, MATRIX)
if M32_019_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-019"}
M32_017_PROOF = qualification_017(CHECK, MATRIX)
if M32_017_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-017"}
M32_014_PROOF = qualification_014(CHECK, MATRIX)
if M32_014_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-014"}
M32_013_PROOF = qualification_013(CHECK, MATRIX)
if M32_013_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-013"}
M32_012_PROOF = qualification_012(CHECK, MATRIX)
if M32_012_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-012"}
M32_011_PROOF = qualification_011(CHECK, MATRIX)
if M32_011_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-011"}
WINDOWS_PROOFS = {}
for task in ("M32-009", "M32-010", "M32-021", "M32-022", "M32-084"):
    observed = qualification_windows(CHECK, task, MATRIX)
    if observed is not None:
        WINDOWS_PROOFS[task] = observed
for task in ("M32-024", "M32-029"):
    observed = qualification_refusals(CHECK, task, MATRIX)
    if observed is not None:
        WINDOWS_PROOFS[task] = observed
for task in ("M32-023", "M32-028"):
    observed = qualification_lifetime(CHECK, task, MATRIX)
    if observed is not None:
        WINDOWS_PROOFS[task] = observed
observed = qualification_052(CHECK, MATRIX)
if observed is not None:
    WINDOWS_PROOFS["M32-052"] = observed
observed = qualification_038(CHECK, MATRIX)
if observed is not None:
    WINDOWS_PROOFS["M32-038"] = observed
observed = qualification_041(CHECK, MATRIX)
if observed is not None:
    WINDOWS_PROOFS["M32-041"] = observed
SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | frozenset(WINDOWS_PROOFS)
M32_018_PROOF = qualification_018(CHECK, MATRIX)
if M32_018_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-018"}
M32_016_PROOF = qualification_016(CHECK, MATRIX)
if M32_016_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-016"}
M32_020_PROOF = qualification_020(CHECK, MATRIX)
if M32_020_PROOF is not None:
    SCOPED_CLOSED_IDS = SCOPED_CLOSED_IDS | {"M32-020"}
EXPECTED_COUNTS = (104, len(SCOPED_CLOSED_IDS), 104-len(SCOPED_CLOSED_IDS))

class TraceabilityAndScope(unittest.TestCase):
    def test_exact_104_criteria_and_unique_order(self):
        declared = [(m.group(2),m.group(3).strip()) for m in TASK.finditer(CHECK)]
        stored = [(x["id"],x["criterion"]) for x in MATRIX["rows"]]
        self.assertEqual(stored,declared)
        self.assertEqual([x[0] for x in stored],[f"M32-{i:03d}" for i in range(1,105)])
        self.assertEqual(MATRIX["total"],104)

    def test_open_never_receives_a_false_proof(self):
        checked = {m.group(2):m.group(1) for m in TASK.finditer(CHECK)}
        for item in MATRIX["rows"]:
            expected = "CLOSED_SCOPED" if checked[item["id"]]=="x" else "OPEN_NOT_ACCEPTED"
            with self.subTest(item=item["id"]):
                self.assertEqual(item["status"],expected)
                if expected=="OPEN_NOT_ACCEPTED":
                    self.assertEqual(item["evidence"],"NONE_ACCEPTED")
                    self.assertTrue(item["next_proof"].strip())
                else:
                    self.assertRegex(item["evidence"],r"[0-9a-f]{40}")
                    self.assertRegex(item["evidence"],r"#[0-9]{7,}")
        closed = sum(x["status"]=="CLOSED_SCOPED" for x in MATRIX["rows"])
        self.assertEqual((closed,104-closed),(MATRIX["closed"],MATRIX["open"]))

    def test_old_pr331_sha_does_not_substitute_for_final_exact_ci(self):
        evidence = {x["id"]:x["evidence"] for x in MATRIX["rows"]}["M32-002"]
        self.assertIn("#42751838279",evidence)
        self.assertNotIn("#42674870251",evidence)

    def test_every_target_is_a_real_repo_file_and_every_gate_is_explicit(self):
        for row in MATRIX["rows"]:
            with self.subTest(row=row["id"]):
                self.assertTrue((ROOT/row["verification_target"]).is_file())
                self.assertTrue(row["track"] and row["gate"])
                if row["id"] in R7_TARGETS:
                    self.assertEqual(row["verification_target"], R7_TARGETS[row["id"]])
                if row["id"] == "M32-025":
                    self.assertEqual(set(row["open_points"]), {
                        "controlled_close", "commit_checkpoint_interruption",
                        "journal_wal_shm", "last_session",
                    })
                    self.assertTrue(all(value.strip() for value in row["open_points"].values()))

    def test_r1_r9_g2_and_later_release_not_falsely_closed(self):
        index={x["id"]:x for x in MATRIX["rows"]}
        for n in list(range(9,37))+list(range(38,49))+[52,63,64,88,89,90,97,98,99,100,102,103]:
            with self.subTest(requirement=n):
                if n == 63 and M32_063_PROOF is not None:
                    self.assertEqual(index["M32-063"]["status"], "CLOSED_SCOPED")
                    self.assertIs(M32_063_PROOF["source_fixture_only"], True)
                    self.assertIs(M32_063_PROOF["duplicate_refusal_only"], True)
                    for key in ("distributed_replay_proven", "native_writer_proven", "runtime_admission", "operator_acceptance"):
                        self.assertIs(M32_063_PROOF[key], False)
                elif n == 41 and "M32-041" in WINDOWS_PROOFS:
                    review = WINDOWS_PROOFS["M32-041"]
                    self.assertEqual(index["M32-041"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(review["decision"], "BLOCKED_BEFORE_OPEN")
                    self.assertEqual(review["writer_absence"], "NOT_PROVEN")
                    self.assertEqual(review["g2d"], "NOT_AUTHORIZED")
                    for key in ("windows_authorized", "source_opened", "backup_created",
                                "runtime_admission", "writer_admission", "operator_acceptance"):
                        self.assertIs(review[key], False)
                elif n == 38 and "M32-038" in WINDOWS_PROOFS:
                    decision = WINDOWS_PROOFS["M32-038"]
                    self.assertEqual(index["M32-038"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-038"]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    self.assertEqual(decision["decision"], "APPROVED_POLICY_ONLY")
                    self.assertEqual(decision["prospective"], "NOT_STARTED")
                    self.assertEqual(decision["historical"], "PENDING_EXTERNAL_ATTESTATION(21/3/2)")
                    for key in ("windows_authorized", "independent_review", "risk_signed",
                                "writer_admission", "runtime_admission"):
                        self.assertIs(decision[key], False)
                elif n == 15 and M32_015_PROOF is not None:
                    self.assertEqual(index["M32-015"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-015"]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    self.assertIs(M32_015_PROOF["disposable_readonly_only"], True)
                    for key in ("runtime_admission", "writer_admission", "operator_acceptance"):
                        self.assertIs(M32_015_PROOF[key], False)
                elif n in (23, 24, 28, 29) and f"M32-{n:03d}" in WINDOWS_PROOFS:
                    task = f"M32-{n:03d}"
                    refusal = WINDOWS_PROOFS[task]
                    self.assertEqual(index[task]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index[task]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    self.assertIs(refusal["disposable_only"], True)
                    limit = "global_r6_proven" if n in (23, 24) else "global_r8_proven"
                    if n in (23, 28):
                        self.assertIs(refusal["separate_fixtures"], True)
                    for key in (limit, "live_profile_verified", "runtime_admission",
                                "writer_admission", "operator_acceptance"):
                        self.assertIs(refusal[key], False)
                elif n == 52 and "M32-052" in WINDOWS_PROOFS:
                    service = WINDOWS_PROOFS["M32-052"]
                    self.assertEqual(index["M32-052"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-052"]["gate"], "RUNTIME_NOT_ADMITTED")
                    self.assertIs(service["disposable_only"], True)
                    self.assertIs(service["fixture_gate_only"], True)
                    for key in ("production_authority_proven", "live_profile_verified",
                                "runtime_admission", "writer_admission", "operator_acceptance"):
                        self.assertIs(service[key], False)
                elif n == 9 and "M32-009" in WINDOWS_PROOFS:
                    owner = WINDOWS_PROOFS["M32-009"]
                    self.assertEqual(index["M32-009"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-009"]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    for key in ("disposable_only", "hosted_process_token", "process_session_checked",
                                "integrity_sid_stable", "protected_file_dacl_verified",
                                "existing_profile_refused_before_create", "cooperative_same_sid_only", "writer_stop"):
                        self.assertIs(owner[key], True)
                    for key in ("live_profile_verified", "operator_identity_proven", "global_r1_proven",
                                "hostile_same_sid_isolation_proven", "runtime_admission",
                                "writer_admission", "operator_acceptance"):
                        self.assertIs(owner[key], False)
                elif n == 22 and "M32-022" in WINDOWS_PROOFS:
                    refusal = WINDOWS_PROOFS["M32-022"]
                    self.assertEqual(index["M32-022"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-022"]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    self.assertEqual([c["step"] for c in refusal["cases"]], [75, 55, 85, 85])
                    for key in ("disposable_only", "hot_journal_refused_before_open",
                                "truncated_wal_refused_before_open", "ambiguous_inspection_refused",
                                "unknown_attachment_refused", "missing_migration_refused",
                                "version_and_key_mismatch_refused", "writer_stop"):
                        self.assertIs(refusal[key], True)
                    for key in ("recovery_executed", "sqlite_reopen_after_interruption",
                                "live_wal_proven", "global_r5_proven", "live_profile_verified",
                                "runtime_admission", "writer_admission", "operator_acceptance"):
                        self.assertIs(refusal[key], False)
                elif n == 21 and "M32-021" in WINDOWS_PROOFS:
                    lineage = WINDOWS_PROOFS["M32-021"]
                    self.assertEqual(index["M32-021"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-021"]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    self.assertIs(lineage["disposable_only"], True)
                    self.assertEqual(lineage["fictional_versions"], [3, 6, 7])
                    self.assertEqual(lineage["ordinary_reader_versions"], [6, 7])
                    self.assertEqual(lineage["refused_despite_integrity_ok"], 39)
                    for key in ("real_history_authenticated", "live_profile_verified",
                                "durable_identity_proven", "real_journal_proven", "global_r5_proven",
                                "runtime_admission", "writer_admission", "operator_acceptance"):
                        self.assertIs(lineage[key], False)
                elif n == 10 and "M32-010" in WINDOWS_PROOFS:
                    owner = WINDOWS_PROOFS["M32-010"]
                    self.assertEqual(index["M32-010"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-010"]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    self.assertIs(owner["synthetic_security_descriptors"], True)
                    self.assertIs(owner["win32_mutex_collision"], True)
                    for key in ("acl_applied", "global_r1_proven", "live_profile_verified",
                                "runtime_admission", "writer_admission", "operator_acceptance"):
                        self.assertIs(owner[key], False)
                elif n == 11 and M32_011_PROOF is not None:
                    self.assertEqual(index["M32-011"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-011"]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    self.assertEqual(M32_011_PROOF["held_directories"], 3)
                    self.assertEqual(M32_011_PROOF["stop_at"], "R4ShmMappingUnproven")
                    for key in ("volume_and_file_id_128", "held_and_reopened_names_checked",
                                "opened_main_id_and_final_name_checked", "junction_creation_observed", "writer_stop"):
                        self.assertIs(M32_011_PROOF[key], True)
                    for key in ("atomic_custody_proven", "unobserved_aba_excluded", "global_r2_proven",
                                "runtime_admission", "writer_admission", "operator_acceptance"):
                        self.assertIs(M32_011_PROOF[key], False)
                elif n == 12 and M32_012_PROOF is not None:
                    self.assertEqual(index["M32-012"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-012"]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    for key in ("volume_and_parent_file_id_128", "initial_handles_released", "same_main_file_id",
                                "refused_before_xopen", "observed_restoration_refused", "writer_stop"):
                        self.assertIs(M32_012_PROOF[key], True)
                    for key in ("atomic_custody_proven", "unobserved_aba_excluded", "global_r2_proven",
                                "runtime_admission", "writer_admission", "operator_acceptance"):
                        self.assertIs(M32_012_PROOF[key], False)
                elif n == 13 and M32_013_PROOF is not None:
                    self.assertEqual(index["M32-013"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-013"]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    self.assertEqual(M32_013_PROOF["delegated_file_control"], "SQLITE_FCNTL_WIN32_GET_HANDLE")
                    for key in ("volume_and_file_id_128", "checked_before_xopen_success",
                                "substitution_vetoed", "path_precheck_counterexample", "writer_stop"):
                        self.assertIs(M32_013_PROOF[key], True)
                    for key in ("pathname_atomicity_proven", "unobserved_aba_excluded", "sidecar_binding_proven",
                                "global_r3_proven", "runtime_admission", "writer_admission", "operator_acceptance"):
                        self.assertIs(M32_013_PROOF[key], False)
                elif n == 18 and M32_018_PROOF is not None:
                    self.assertEqual(index["M32-018"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-018"]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    self.assertEqual(M32_018_PROOF["targets"], ["main", "-wal", "-shm"])
                    self.assertIs(M32_018_PROOF["writer_stop"], True)
                    self.assertIs(M32_018_PROOF["observed_restoration_refused"], True)
                    for key in ("triad_integrated_into_xopen", "atomic_custody_proven", "unobserved_aba_excluded",
                                "live_wal_index_proven", "global_r4_proven", "runtime_admission",
                                "writer_admission", "operator_acceptance"):
                        self.assertIs(M32_018_PROOF[key], False)
                elif n == 16 and M32_016_PROOF is not None:
                    self.assertEqual(index["M32-016"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-016"]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    self.assertIs(M32_016_PROOF["writer_stop"], True)
                    self.assertIs(M32_016_PROOF["stock_shm_external_view_only"], True)
                    for key in ("opaque_stock_mapping_proven", "exhaustive_lifetime_proven",
                                "atomic_custody_proven", "unobserved_aba_excluded", "live_wal_index_proven",
                                "global_r4_proven", "runtime_admission", "writer_admission", "operator_acceptance"):
                        self.assertIs(M32_016_PROOF[key], False)
                elif n == 20 and M32_020_PROOF is not None:
                    self.assertEqual(index["M32-020"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-020"]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    self.assertIs(M32_020_PROOF["documentary_alternative_only"], True)
                    self.assertIs(M32_020_PROOF["writer_stop"], True)
                    for key in ("unobserved_aba_excluded", "atomic_custody_proven", "live_wal_index_proven", "exclusive_non_shm_shortcut_authorized", "global_r4_proven", "runtime_admission", "writer_admission", "operator_acceptance"):
                        self.assertIs(M32_020_PROOF[key], False)
                elif n == 14 and M32_014_PROOF is not None:
                    self.assertEqual(index["M32-014"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-014"]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    self.assertIs(M32_014_PROOF["disposable_two_processes_only"], True)
                    self.assertIs(M32_014_PROOF["release_observed"], True)
                    for key in ("concurrent_sqlite_writer", "atomic_custody_proven", "aba_proven", "global_r3_proven", "runtime_admission", "writer_admission", "operator_acceptance"):
                        self.assertIs(M32_014_PROOF[key], False)
                elif n == 17 and M32_017_PROOF is not None:
                    self.assertEqual(index["M32-017"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-017"]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    self.assertIs(M32_017_PROOF["disposable_two_regions_only"], True)
                    self.assertIs(M32_017_PROOF["all_four_callbacks_exercised"], True)
                    for key in ("all_versions_lifetimes_proven", "dynamic_growth_proven", "atomic_custody_proven", "aba_proven", "global_r4_proven", "runtime_admission", "writer_admission", "operator_acceptance"):
                        self.assertIs(M32_017_PROOF[key], False)
                elif n == 19 and M32_019_PROOF is not None:
                    self.assertEqual(index["M32-019"]["status"], "CLOSED_SCOPED")
                    self.assertEqual(index["M32-019"]["gate"], "REQUIRES_INDEPENDENT_R1_G2_PROOFS")
                    self.assertIs(M32_019_PROOF["disposable_two_processes_only"], True)
                    self.assertIs(M32_019_PROOF["child_execution_observed"], True)
                    for key in ("atomic_custody_proven", "aba_proven", "global_r4_proven", "runtime_admission", "writer_admission", "operator_acceptance"):
                        self.assertIs(M32_019_PROOF[key], False)
                elif n == 64 and M32_064_PROOF is not None:
                    self.assertEqual(index["M32-064"]["status"], "CLOSED_SCOPED")
                    self.assertIs(M32_064_PROOF["new_only_disposable"], True)
                    for key in ("runtime_admission", "writer_admission", "operator_acceptance"):
                        self.assertIs(M32_064_PROOF[key], False)
                else:
                    self.assertEqual(index[f"M32-{n:03d}"]["status"],"OPEN_NOT_ACCEPTED")
        self.assertIn("PENDING_EXTERNAL_ATTESTATION(21/3/2)",CHECK)
        self.assertIn("OPEN_NOT_REMEDIATED",CHECK)
        self.assertEqual(index["M32-094"]["status"], "CLOSED_SCOPED")
        for task in ("M32-092", "M32-093"):
            self.assertEqual(index[task]["status"], "CLOSED_SCOPED" if task in SECURITY_PROOFS else "OPEN_NOT_ACCEPTED")
            self.assertIs(index[task]["proof_audit"]["operator_runtime_acceptance"], False)

    def test_m33_m9_and_comfyui_remain_outside_m32(self):
        for term in ("M3.3","M3.4","M3.5","M3.6","M4","M5","M6","M7","M8","M9","Ollama","ComfyUI"):
            self.assertIn(term,SCOPE)
        for term in ("M3.3","M3.6","M4","M5","M6","M7","M8","M9"):
            self.assertIn(term,ROADMAP)
        self.assertTrue(legacy_gate_valid(CHECK, "M32-078", MATRIX))
        self.assertIn("- [x] **M32-104**",CHECK)
        self.assertIn("PRODUCT_FIRST_PARALLEL_SAFETY",SCOPE)

    def test_104_documentary_boundary_closure_never_grants_deferred_features(self):
        row = next(x for x in MATRIX["rows"] if x["id"] == "M32-104")
        self.assertEqual(row["status"], "CLOSED_SCOPED")
        self.assertIn("SHA=c4a04c59934064832dd7c700dcf39e25e729f88a",row["evidence"])
        self.assertIn("RUN=#43117900804",row["evidence"])
        self.assertIn("POSTMAIN_RUN=#43154409245",row["evidence"])
        self.assertIn("JOURNAL=#6825809694",row["evidence"])
        for marker in ("M32-104 [x]","M32-078 [ ]","IN_PROGRESS_NOT_ACCEPTED",
                       "PRODUCT_FIRST_PARALLEL_SAFETY","aucune admission"):
            self.assertIn(marker,SCOPE)
        for phrase in ("M3.3", "M3.4", "M3.5", "M3.6", "M4", "M5",
                       "M6", "M7", "M8", "M9", "Ollama", "ComfyUI"):
            self.assertIn(phrase,SCOPE)
        self.assertEqual(MATRIX["gate"], "IN_PROGRESS_NOT_ACCEPTED")
        self.assertEqual((MATRIX["total"],MATRIX["closed"],MATRIX["open"]),(104,len(SCOPED_CLOSED_IDS),104-len(SCOPED_CLOSED_IDS)))

    def test_104_provenance_records_never_invent_acceptance(self):
        """Workflow PASS is not a per-test PASS or operator admission."""
        expected = {
            "M32-001": (42699790716, "bef699511ff18e987a4858c797fde7aa88dfc59b", "2026-11-09", "push"),
            "M32-002": (42751838279, "fb523abbc05b636d98fd93240872882f4ee57f61", "2026-11-10", "pull_request"),
            "M32-003": (45006510217, "f452c3f37f760f8c35a7be7370d95a12c7d9bd52", "2026-11-22", "pull_request"),
            "M32-004": (44604279698, "d9a8187aa889d08b6f943a38c539fca5d435f746", "2026-11-19", "pull_request"),
            "M32-005": (44778790112, "e0f318ece1fdae29e567e453db455b695e813e9a", "2026-11-20", "pull_request"),
            "M32-006": (44800413136, "27edacd94728f87b0e0ed6ff70bccc9e99331a08", "2026-11-20", "pull_request"),
            **{
                i: (42997104616, "1f5e201d3e7d0ab088a65621411cc911de0472a1", "2026-11-11", "pull_request")
                for i in ("M32-037", "M32-049", "M32-051", "M32-095", "M32-096")
            },
            "M32-069": (45328690361, "b9cdaae9ff4895584128c358c56ffe7d0429c9ab", "2026-11-24", "pull_request"),
            "M32-070": (45676775940, "452e1d26d61c658d4784be5e0dbab5a9857c816e", "2026-11-25", "pull_request"),
            "M32-072": (45483223730, "a6b4535f18a7b3c5d2b2b9f1757f129b5e86c044", "2026-11-24", "pull_request"),
            "M32-071": (45885610978, "2a75c5fdaa9d2be70780f3d03cf7def614960dce", "2026-11-26", "pull_request"),
            "M32-073": (45859353900, "02ceec4ea52352d0bd47ca3d0d5c0c85682f85ce", "2026-11-26", "pull_request"),
            "M32-074": (45244745620, "4723f0c5e3ee8c867355f12feaadedb3102a318b", "2026-11-23", "pull_request"),
            "M32-075": (46123075726, "1c54ffeb8b917409462696de4ff95116b599fe63", "2026-11-28", "pull_request"),
            "M32-076": (45266445764, "718499765d2fe7dda5a0d78759f213f4efb5576b", "2026-11-23", "pull_request"),
            "M32-094": (43594666828, "5206bba7f3196c454a22bf85d0d0dca879ee20e3", "2026-11-14", "pull_request"),
            "M32-104": (43117900804, "c4a04c59934064832dd7c700dcf39e25e729f88a", "2026-11-11", "pull_request"),
        }
        if M32_050_PROOF is not None:
            p = M32_050_PROOF
            expected["M32-050"] = (p["registry_ci_run"], p["registry_ci_head"], p["date"], "pull_request")
        if M32_007_PROOF is not None:
            p = M32_007_PROOF
            expected["M32-007"] = (p["registry_ci_run"], p["registry_ci_head"], p["date"], "pull_request")
        if M32_101_PROOF is not None:
            p = M32_101_PROOF
            expected["M32-101"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_066_PROOF is not None:
            p = M32_066_PROOF
            expected["M32-066"] = (p["ci_run"], p["ci_head"], p["date"], "pull_request")
        if M32_065_PROOF is not None:
            p = M32_065_PROOF
            expected["M32-065"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_063_PROOF is not None:
            p = M32_063_PROOF
            expected["M32-063"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_055_PROOF is not None:
            p = M32_055_PROOF
            expected["M32-055"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_057_PROOF is not None:
            p = M32_057_PROOF
            expected["M32-057"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_056_PROOF is not None:
            p = M32_056_PROOF
            expected["M32-056"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_062_PROOF is not None:
            p = M32_062_PROOF
            expected["M32-062"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_080_PROOF is not None:
            p = M32_080_PROOF
            expected["M32-080"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_082_PROOF is not None:
            p = M32_082_PROOF
            expected["M32-082"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_081_PROOF is not None:
            p = M32_081_PROOF
            expected["M32-081"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_059_PROOF is not None:
            p = M32_059_PROOF
            expected["M32-059"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_061_PROOF is not None:
            p = M32_061_PROOF
            expected["M32-061"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_053_PROOF is not None:
            p = M32_053_PROOF
            expected["M32-053"] = (p["postmain_run"], p["postmain_sha"], p["workflow_date"], "push")
        if M32_079_PROOF is not None:
            p = M32_079_PROOF
            expected["M32-079"] = (p["postmain_run"], p["postmain_sha"], p["workflow_date"], "push")
        if M32_060_PROOF is not None:
            p = M32_060_PROOF
            expected["M32-060"] = (p["postmain_run"], p["postmain_sha"], p["workflow_date"], "push")
        if M32_058_PROOF is not None:
            p = M32_058_PROOF
            expected["M32-058"] = (p["postmain_run"], p["postmain_sha"], p["workflow_date"], "push")
        if M32_083_PROOF is not None:
            p = M32_083_PROOF
            expected["M32-083"] = (p["postmain_run"], p["postmain_sha"], p["workflow_date"], "push")
        if M32_054_PROOF is not None:
            p = M32_054_PROOF
            expected["M32-054"] = (p["postmain_run"], p["postmain_sha"], p["workflow_date"], "push")
        if M32_086_PROOF is not None:
            p = M32_086_PROOF
            expected["M32-086"] = (p["postmain_run"], p["postmain_sha"], p["workflow_date"], "push")
        if M32_078_PROOF is not None:
            p = M32_078_PROOF
            expected["M32-078"] = (p["postmain_run"], p["postmain_sha"], p["workflow_date"], "push")
        for task, p in SECURITY_PROOFS.items():
            expected[task] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_064_PROOF is not None:
            p = M32_064_PROOF
            expected["M32-064"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_015_PROOF is not None:
            p = M32_015_PROOF
            expected["M32-015"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_019_PROOF is not None:
            p = M32_019_PROOF
            expected["M32-019"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_017_PROOF is not None:
            p = M32_017_PROOF
            expected["M32-017"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_014_PROOF is not None:
            p = M32_014_PROOF
            expected["M32-014"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_020_PROOF is not None:
            p = M32_020_PROOF
            expected["M32-020"] = (p["postmain_run"], p["postmain_sha"], p["date"], "push")
        if M32_016_PROOF is not None:
            p = M32_016_PROOF
            expected["M32-016"] = (p["postmain_run"], p["postmain_sha"], p["workflow_date"], "push")
        if M32_018_PROOF is not None:
            p = M32_018_PROOF
            expected["M32-018"] = (p["postmain_run"], p["postmain_sha"], p["workflow_date"], "push")
        if M32_013_PROOF is not None:
            p = M32_013_PROOF
            expected["M32-013"] = (p["postmain_run"], p["postmain_sha"], p["workflow_date"], "push")
        if M32_012_PROOF is not None:
            p = M32_012_PROOF
            expected["M32-012"] = (p["postmain_run"], p["postmain_sha"], p["workflow_date"], "push")
        if M32_011_PROOF is not None:
            p = M32_011_PROOF
            expected["M32-011"] = (p["postmain_run"], p["postmain_sha"], p["workflow_date"], "push")
        for task, p in WINDOWS_PROOFS.items():
            expected[task] = (p["run"], p["sha"], p["workflow_date"], p["workflow_event"])
        self.assertEqual(MATRIX["provenance_review_date"], "2026-11-12")
        self.assertEqual(set(expected), {x["id"] for x in MATRIX["rows"] if x["status"]=="CLOSED_SCOPED"})
        for row in MATRIX["rows"]:
            proof = row["proof_audit"]
            with self.subTest(row=row["id"]):
                self.assertEqual(proof["record_review_date"],
                                 "2026-12-30" if row["id"] in R7_TARGETS else
                                 WINDOWS_PROOFS[row["id"]]["date"] if row["id"] in WINDOWS_PROOFS else
                                 M32_011_PROOF["date"] if row["id"] == "M32-011" and M32_011_PROOF is not None else
                                 M32_012_PROOF["date"] if row["id"] == "M32-012" and M32_012_PROOF is not None else
                                 M32_013_PROOF["date"] if row["id"] == "M32-013" and M32_013_PROOF is not None else
                                 M32_018_PROOF["date"] if row["id"] == "M32-018" and M32_018_PROOF is not None else
                                 M32_016_PROOF["date"] if row["id"] == "M32-016" and M32_016_PROOF is not None else
                                 M32_020_PROOF["date"] if row["id"] == "M32-020" and M32_020_PROOF is not None else
                                 M32_014_PROOF["date"] if row["id"] == "M32-014" and M32_014_PROOF is not None else
                                 M32_017_PROOF["date"] if row["id"] == "M32-017" and M32_017_PROOF is not None else
                                 M32_019_PROOF["date"] if row["id"] == "M32-019" and M32_019_PROOF is not None else
                                 M32_015_PROOF["date"] if row["id"] == "M32-015" and M32_015_PROOF is not None else
                                 M32_064_PROOF["date"] if row["id"] == "M32-064" and M32_064_PROOF is not None else
                                 SECURITY_PROOFS[row["id"]]["date"] if row["id"] in SECURITY_PROOFS else
                                 M32_057_PROOF["date"] if row["id"] == "M32-057" and M32_057_PROOF is not None else
                                 M32_056_PROOF["date"] if row["id"] == "M32-056" and M32_056_PROOF is not None else
                                 M32_082_PROOF["date"] if row["id"] == "M32-082" and M32_082_PROOF is not None else
                                 M32_081_PROOF["date"] if row["id"] == "M32-081" and M32_081_PROOF is not None else
                                 M32_059_PROOF["date"] if row["id"] == "M32-059" and M32_059_PROOF is not None else
                                 M32_061_PROOF["date"] if row["id"] == "M32-061" and M32_061_PROOF is not None else
                                 M32_053_PROOF["date"] if row["id"] == "M32-053" and M32_053_PROOF is not None else
                                 M32_079_PROOF["date"] if row["id"] == "M32-079" and M32_079_PROOF is not None else
                                 M32_060_PROOF["date"] if row["id"] == "M32-060" and M32_060_PROOF is not None else
                                 M32_058_PROOF["date"] if row["id"] == "M32-058" and M32_058_PROOF is not None else
                                 M32_083_PROOF["date"] if row["id"] == "M32-083" and M32_083_PROOF is not None else
                                 M32_054_PROOF["date"] if row["id"] == "M32-054" and M32_054_PROOF is not None else
                                 M32_086_PROOF["date"] if row["id"] == "M32-086" and M32_086_PROOF is not None else
                                 M32_078_PROOF["date"] if row["id"] == "M32-078" and M32_078_PROOF is not None else
                                 M32_080_PROOF["date"] if row["id"] == "M32-080" and M32_080_PROOF is not None else
                                 M32_062_PROOF["date"] if row["id"] == "M32-062" and M32_062_PROOF is not None else
                                 M32_055_PROOF["date"] if row["id"] == "M32-055" and M32_055_PROOF is not None else
                                 M32_063_PROOF["date"] if row["id"] == "M32-063" and M32_063_PROOF is not None else
                                 M32_065_PROOF["date"] if row["id"] == "M32-065" and M32_065_PROOF is not None else
                                 M32_066_PROOF["date"] if row["id"] == "M32-066" and M32_066_PROOF is not None else
                                 M32_101_PROOF["date"] if row["id"] == "M32-101" and M32_101_PROOF is not None else
                                 M32_007_PROOF["date"] if row["id"] == "M32-007" and M32_007_PROOF is not None else
                                 M32_050_PROOF["date"] if row["id"] == "M32-050" and M32_050_PROOF is not None else
                                 "2026-11-28" if row["id"] == "M32-075" else
                                 "2026-11-27" if row["id"] == "M32-071" else
                                 "2026-11-26" if row["id"] == "M32-073" else
                                 "2026-11-25" if row["id"] in ("M32-070", "M32-072") else
                                 "2026-11-24" if row["id"] == "M32-069" else
                                 "2026-11-24" if row["id"] == "M32-076" else
                                 "2026-11-23" if row["id"] == "M32-074" else
                                 "2026-11-22" if row["id"] == "M32-003" else
                                 "2026-11-20" if row["id"] in ("M32-005", "M32-006") else
                                  "2026-11-19" if row["id"] == "M32-004" else
                                 ("2026-11-14" if row["id"] == "M32-094" else "2026-11-12"))
                self.assertEqual(proof["test_target_name"], Path(row["verification_target"]).name)
                self.assertEqual(proof["target_role"],
                    "CANDIDATE_VERIFICATION_TARGET_NOT_AN_INDIVIDUAL_TEST_ATTESTATION")
                self.assertTrue(proof["acceptance_expectation"].strip())
                self.assertIsNone(proof["individual_test_step_result"])
                self.assertIs(proof["operator_runtime_acceptance"], False)
                if row["id"] in expected:
                    run, sha, date, event = expected[row["id"]]
                    self.assertEqual(proof["workflow_run_id"], run)
                    self.assertEqual(proof["workflow_head_sha"], sha)
                    self.assertEqual(proof["workflow_run_date"], date)
                    self.assertEqual(proof["workflow_event"], event)
                    self.assertEqual(proof["workflow_attempt"], 1)
                    self.assertEqual(proof["workflow_result"], "COMPLETED_SUCCESS_WORKFLOW_ONLY")
                    self.assertEqual(proof["workflow_log_reference"],
                        f"https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/{run}")
                    self.assertIn(sha,row["evidence"])
                    self.assertIn(f"#{run}",row["evidence"])
                else:
                    for key in ("workflow_run_id","workflow_head_sha","workflow_run_date",
                                "workflow_event","workflow_attempt","workflow_log_reference"):
                        self.assertIsNone(proof[key])
                    self.assertEqual(proof["workflow_result"], "NO_ACCEPTED_WORKFLOW")
                    self.assertEqual(row["evidence"], "NONE_ACCEPTED")
        self.assertEqual((MATRIX["total"],MATRIX["closed"],MATRIX["open"]),(104,len(SCOPED_CLOSED_IDS),104-len(SCOPED_CLOSED_IDS)))
        self.assertTrue(legacy_gate_valid(CHECK, "M32-078", MATRIX))

    def test_scoped_ci_job_steps_are_not_individual_test_or_operator_proofs(self):
        expected = {
            "M32-001": (129441151373, 28, "M3.2 living handoff source-only contract checks"),
            "M32-002": (129617016279, 28, "M3.2 living handoff source-only contract checks"),
            "M32-003": (137159200585, 28, "M3.2 living handoff source-only contract checks"),
            "M32-004": (135843672704, 31, "M3.2 master completion checklist 104-item closure evidence contracts"),
            "M32-005": (136435646377, 31, "M3.2 master completion checklist 104-item closure evidence contracts"),
            "M32-006": (136510779675, 31, "M3.2 master completion checklist 104-item closure evidence contracts"),
            **{key: (130443816096, 30, "M3.2 five autonomous documentary and SQLite memory audit checks")
               for key in ("M32-037", "M32-049", "M32-051")},
            **{key: (130443816096, 27, "M3.2 V1 roadmap source-only consistency 9 tests")
               for key in ("M32-095", "M32-096")},
            "M32-069": (138224328237, 37, "M3.2 isolated synthetic chronology React preview tests"),
            "M32-070": (139426293333, 44, "M3.2 real Chromium synthetic-only UI interaction (ephemeral pinned Playwright)"),
            "M32-072": (138761622120, 35, "Frontend tests"),
            "M32-071": (140135439282, 44, "M3.2 real Chromium synthetic-only UI interaction (ephemeral pinned Playwright)"),
            "M32-073": (140046011093, 44, "M3.2 real Chromium synthetic-only UI interaction (ephemeral pinned Playwright)"),
            "M32-074": (137938442997, 32, "M3.2 requirements test evidence 104-task matrix and deferred phase scope"),
            "M32-075": (140911580319, 44, "M3.2 real Chromium synthetic-only UI interaction (ephemeral pinned Playwright)"),
            "M32-076": (138014495590, 37, "M3.2 isolated synthetic chronology React preview tests"),
            "M32-094": (132446512015, 58,
                "M3.2 Linux Rust selected GLib/GTK advisory exposure audit (no Linux build)"),
            "M32-104": (130850528111, 32,
                "M3.2 requirements test evidence 104-task matrix and deferred phase scope"),
        }
        if M32_050_PROOF is not None:
            p = M32_050_PROOF
            expected["M32-050"] = (p["registry_ci_job"], 33, "M3.2 historic PR35 PR215 source-only reconciliation contracts")
        if M32_007_PROOF is not None:
            p = M32_007_PROOF
            expected["M32-007"] = (p["registry_ci_job"], 33, "M3.2 historic PR35 PR215 source-only reconciliation contracts")
        if M32_101_PROOF is not None:
            expected["M32-101"] = (M32_101_PROOF["postmain_job"], 32, "M3.2 requirements test evidence 104-task matrix and deferred phase scope")
        if M32_066_PROOF is not None:
            expected["M32-066"] = (M32_066_PROOF["ci_job"], 31, "M3.2 master completion checklist 104-item closure evidence contracts")
        if M32_065_PROOF is not None:
            expected["M32-065"] = (M32_065_PROOF["postmain_job"], 55, "Rust tests from lockfile")
        if M32_063_PROOF is not None:
            expected["M32-063"] = (M32_063_PROOF["postmain_job"], 55, "Rust tests from lockfile")
        if M32_055_PROOF is not None:
            expected["M32-055"] = (M32_055_PROOF["postmain_job"], 55, "Rust tests from lockfile")
        if M32_057_PROOF is not None:
            expected["M32-057"] = (M32_057_PROOF["postmain_job"], 55, "Rust tests from lockfile")
        if M32_056_PROOF is not None:
            expected["M32-056"] = (M32_056_PROOF["postmain_job"], 55, "Rust tests from lockfile")
        if M32_062_PROOF is not None:
            expected["M32-062"] = (M32_062_PROOF["postmain_job"], 55, "Rust tests from lockfile")
        if M32_080_PROOF is not None:
            expected["M32-080"] = (M32_080_PROOF["postmain_job"], 55, "Rust tests from lockfile")
        if M32_082_PROOF is not None:
            expected["M32-082"] = (M32_082_PROOF["postmain_job"], 55, "Rust tests from lockfile")
        if M32_081_PROOF is not None:
            expected["M32-081"] = (M32_081_PROOF["postmain_job"], 55, "Rust tests from lockfile")
        if M32_059_PROOF is not None:
            expected["M32-059"] = (M32_059_PROOF["postmain_job"], 55, "Rust tests from lockfile")
        if M32_061_PROOF is not None:
            expected["M32-061"] = (M32_061_PROOF["postmain_job"], 55, "Rust tests from lockfile")
        if M32_053_PROOF is not None:
            expected["M32-053"] = (M32_053_PROOF["postmain_job"], 55, "Rust tests from lockfile")
        if M32_079_PROOF is not None:
            expected["M32-079"] = (M32_079_PROOF["postmain_job"], 55, "Rust tests from lockfile")
        if M32_060_PROOF is not None:
            expected["M32-060"] = (M32_060_PROOF["postmain_job"], 55, "Rust tests from lockfile")
        if M32_058_PROOF is not None:
            expected["M32-058"] = (M32_058_PROOF["postmain_job"], 38, "M3.2 synthetic React world-order comparison tests")
        if M32_083_PROOF is not None:
            expected["M32-083"] = (M32_083_PROOF["postmain_job"], 35, "Frontend tests")
        if M32_054_PROOF is not None:
            expected["M32-054"] = (M32_054_PROOF["postmain_job"], 35, "Frontend tests")
        if M32_086_PROOF is not None:
            expected["M32-086"] = (M32_086_PROOF["postmain_job"], 44, M32_086_PROOF["step_name"])
        if M32_078_PROOF is not None:
            expected["M32-078"] = (M32_078_PROOF["postmain_job"], 32, M32_078_PROOF["step_name"])
        for task, p in SECURITY_PROOFS.items():
            expected[task] = (p["postmain_job"], p["step"], p["step_name"])
        if M32_064_PROOF is not None:
            p = M32_064_PROOF
            expected["M32-064"] = (p["postmain_job"], p["step"], p["step_name"])
        if M32_015_PROOF is not None:
            p = M32_015_PROOF
            expected["M32-015"] = (p["postmain_job"], p["step"], p["step_name"])
        if M32_019_PROOF is not None:
            p = M32_019_PROOF
            expected["M32-019"] = (p["postmain_job"], p["step"], p["step_name"])
        if M32_017_PROOF is not None:
            p = M32_017_PROOF
            expected["M32-017"] = (p["postmain_job"], p["step"], p["step_name"])
        if M32_014_PROOF is not None:
            p = M32_014_PROOF
            expected["M32-014"] = (p["postmain_job"], p["step"], p["step_name"])
        if M32_020_PROOF is not None:
            p = M32_020_PROOF
            expected["M32-020"] = (p["postmain_job"], p["step"], p["step_name"])
        if M32_016_PROOF is not None:
            p = M32_016_PROOF
            expected["M32-016"] = (p["postmain_job"], p["step"], p["step_name"])
        if M32_018_PROOF is not None:
            p = M32_018_PROOF
            expected["M32-018"] = (p["postmain_job"], p["step"], p["step_name"])
        if M32_013_PROOF is not None:
            p = M32_013_PROOF
            expected["M32-013"] = (p["postmain_job"], p["step"], p["step_name"])
        if M32_012_PROOF is not None:
            p = M32_012_PROOF
            expected["M32-012"] = (p["postmain_job"], p["step"], p["step_name"])
        if M32_011_PROOF is not None:
            p = M32_011_PROOF
            expected["M32-011"] = (p["postmain_job"], p["step"], p["step_name"])
        for task, p in WINDOWS_PROOFS.items():
            expected[task] = (p["job"], p["step"], p["step_name"])
        self.assertEqual(MATRIX["workflow_step_review_date"], "2026-11-12")
        for row in MATRIX["rows"]:
            stage = row["workflow_step_audit"]
            with self.subTest(row=row["id"]):
                self.assertEqual(stage["step_review_date"],
                                 WINDOWS_PROOFS[row["id"]]["date"] if row["id"] in WINDOWS_PROOFS else
                                 M32_011_PROOF["date"] if row["id"] == "M32-011" and M32_011_PROOF is not None else
                                 M32_012_PROOF["date"] if row["id"] == "M32-012" and M32_012_PROOF is not None else
                                 M32_013_PROOF["date"] if row["id"] == "M32-013" and M32_013_PROOF is not None else
                                 M32_018_PROOF["date"] if row["id"] == "M32-018" and M32_018_PROOF is not None else
                                 M32_016_PROOF["date"] if row["id"] == "M32-016" and M32_016_PROOF is not None else
                                 M32_020_PROOF["date"] if row["id"] == "M32-020" and M32_020_PROOF is not None else
                                 M32_014_PROOF["date"] if row["id"] == "M32-014" and M32_014_PROOF is not None else
                                 M32_017_PROOF["date"] if row["id"] == "M32-017" and M32_017_PROOF is not None else
                                 M32_019_PROOF["date"] if row["id"] == "M32-019" and M32_019_PROOF is not None else
                                 M32_015_PROOF["date"] if row["id"] == "M32-015" and M32_015_PROOF is not None else
                                 M32_064_PROOF["date"] if row["id"] == "M32-064" and M32_064_PROOF is not None else
                                 SECURITY_PROOFS[row["id"]]["date"] if row["id"] in SECURITY_PROOFS else
                                 M32_057_PROOF["date"] if row["id"] == "M32-057" and M32_057_PROOF is not None else
                                 M32_056_PROOF["date"] if row["id"] == "M32-056" and M32_056_PROOF is not None else
                                 M32_082_PROOF["date"] if row["id"] == "M32-082" and M32_082_PROOF is not None else
                                 M32_081_PROOF["date"] if row["id"] == "M32-081" and M32_081_PROOF is not None else
                                 M32_059_PROOF["date"] if row["id"] == "M32-059" and M32_059_PROOF is not None else
                                 M32_061_PROOF["date"] if row["id"] == "M32-061" and M32_061_PROOF is not None else
                                 M32_053_PROOF["date"] if row["id"] == "M32-053" and M32_053_PROOF is not None else
                                 M32_079_PROOF["date"] if row["id"] == "M32-079" and M32_079_PROOF is not None else
                                 M32_060_PROOF["date"] if row["id"] == "M32-060" and M32_060_PROOF is not None else
                                 M32_058_PROOF["date"] if row["id"] == "M32-058" and M32_058_PROOF is not None else
                                 M32_083_PROOF["date"] if row["id"] == "M32-083" and M32_083_PROOF is not None else
                                 M32_054_PROOF["date"] if row["id"] == "M32-054" and M32_054_PROOF is not None else
                                 M32_086_PROOF["date"] if row["id"] == "M32-086" and M32_086_PROOF is not None else
                                 M32_078_PROOF["date"] if row["id"] == "M32-078" and M32_078_PROOF is not None else
                                 M32_080_PROOF["date"] if row["id"] == "M32-080" and M32_080_PROOF is not None else
                                 M32_062_PROOF["date"] if row["id"] == "M32-062" and M32_062_PROOF is not None else
                                 M32_055_PROOF["date"] if row["id"] == "M32-055" and M32_055_PROOF is not None else
                                 M32_063_PROOF["date"] if row["id"] == "M32-063" and M32_063_PROOF is not None else
                                 M32_065_PROOF["date"] if row["id"] == "M32-065" and M32_065_PROOF is not None else
                                 M32_066_PROOF["date"] if row["id"] == "M32-066" and M32_066_PROOF is not None else
                                 M32_101_PROOF["date"] if row["id"] == "M32-101" and M32_101_PROOF is not None else
                                 M32_007_PROOF["date"] if row["id"] == "M32-007" and M32_007_PROOF is not None else
                                 M32_050_PROOF["date"] if row["id"] == "M32-050" and M32_050_PROOF is not None else
                                 "2026-11-28" if row["id"] == "M32-075" else
                                 "2026-11-27" if row["id"] == "M32-071" else
                                 "2026-11-26" if row["id"] == "M32-073" else
                                 "2026-11-25" if row["id"] in ("M32-070", "M32-072") else
                                 "2026-11-24" if row["id"] == "M32-069" else
                                 "2026-11-24" if row["id"] == "M32-076" else
                                 "2026-11-23" if row["id"] == "M32-074" else
                                 "2026-11-22" if row["id"] == "M32-003" else
                                 "2026-11-20" if row["id"] in ("M32-005", "M32-006") else
                                  "2026-11-19" if row["id"] == "M32-004" else
                                 ("2026-11-14" if row["id"] == "M32-094" else "2026-11-12"))
                self.assertIs(stage["CI_step_does_not_equal_individual_test_assertion"], True)
                self.assertIs(stage["Windows_operator_workflow_admission"], False)
                self.assertIsNone(row["proof_audit"]["individual_test_step_result"])
                if row["id"] in expected:
                    job, number, name = expected[row["id"]]
                    self.assertEqual((stage["job_id"],stage["step_number"],stage["step_name"]),
                                     (job,number,name))
                    self.assertEqual(stage["step_conclusion"],
                                     "SUCCESS_OBSERVED_IN_TERMINAL_JOB")
                    self.assertEqual(stage["source_kind"],"GITHUB_ACTIONS_WINDOWS_STEP_ONLY")
                    self.assertIn(str(row["proof_audit"]["workflow_run_id"]),
                                  stage["step_log_locator"])
                    self.assertIn(str(job),stage["step_log_locator"])
                else:
                    self.assertEqual(stage["source_kind"],
                                     "NOT_ATTESTED_FOR_OPEN_REQUIREMENT")
                    self.assertEqual(stage["step_conclusion"],"NO_ACCEPTED_STEP")
                    for key in ("job_id","step_number","step_name","step_log_locator"):
                        self.assertIsNone(stage[key])
                    self.assertEqual(row["evidence"],"NONE_ACCEPTED")
        self.assertEqual((MATRIX["total"],MATRIX["closed"],MATRIX["open"]),(104,len(SCOPED_CLOSED_IDS),104-len(SCOPED_CLOSED_IDS)))
        self.assertTrue(legacy_gate_valid(CHECK, "M32-078", MATRIX))


    def test_five_open_requirements_gain_scoped_vitest_suite_logs_not_acceptance(self):
        """Observed CI log suite summary is NOT per-case, DB, writer or operator proof."""
        groups = {
            "M32-079": (352, 43318898667, "a3462fa7097d398021a1f4104fe2a19a64c95654",
                        131534076295, "src/m32WorldOrderIsolation.test.tsx", 6),
            "M32-082": (352, 43318898667, "a3462fa7097d398021a1f4104fe2a19a64c95654",
                        131534076295, "src/m32WorldOrderIsolation.test.tsx", 6),
            "M32-083": (352, 43318898667, "a3462fa7097d398021a1f4104fe2a19a64c95654",
                        131534076295, "src/m32WorldOrderIsolation.test.tsx", 6),
            "M32-075": (353, 43371849171, "47ee4ac962dd9fbe5a80e59edcf4662cb6429d3f",
                        131709174580, "src/m32WorldOrderBoundaries.test.tsx", 5),
            "M32-080": (353, 43371849171, "47ee4ac962dd9fbe5a80e59edcf4662cb6429d3f",
                        131709174580, "src/m32WorldOrderBoundaries.test.tsx", 5),
        }
        self.assertEqual(MATRIX["suite_observation_review_date"], "2026-11-13")
        self.assertEqual(MATRIX["historical_suite_observation_status"],
                         "CANDIDATE_TEST_SUITE_LOG_EVIDENCE_ONLY_M32_078_OPEN")
        self.assertEqual(MATRIX["status"], "DOCUMENTARY_MATRIX_SCOPED_QUALIFIED")
        actual = {
            row["id"] for row in MATRIX["rows"]
            if "synthetic_suite_observation" in row
        }
        self.assertEqual(actual, set(groups))
        for row in MATRIX["rows"]:
            with self.subTest(requirement=row["id"]):
                if row["id"] not in groups:
                    self.assertNotIn("synthetic_suite_observation", row)
                    continue
                pr, run, sha, job, suite, count = groups[row["id"]]
                obs = row["synthetic_suite_observation"]
                # The historical observation remains partial even after a later scoped closure.
                if row["id"] == "M32-075":
                    self.assertEqual(row["status"], "CLOSED_SCOPED")
                    self.assertEqual(row["workflow_step_audit"]["job_id"], 140911580319)
                elif row["id"] == "M32-080" and M32_080_PROOF is not None:
                    self.assertEqual(row["status"], "CLOSED_SCOPED")
                    self.assertEqual(row["workflow_step_audit"]["job_id"], M32_080_PROOF["postmain_job"])
                elif row["id"] == "M32-082" and M32_082_PROOF is not None:
                    self.assertEqual(row["status"], "CLOSED_SCOPED")
                    self.assertEqual(row["workflow_step_audit"]["job_id"], M32_082_PROOF["postmain_job"])
                elif row["id"] == "M32-079" and M32_079_PROOF is not None:
                    self.assertEqual(row["status"], "CLOSED_SCOPED")
                    self.assertEqual(row["workflow_step_audit"]["job_id"], M32_079_PROOF["postmain_job"])
                elif row["id"] == "M32-083" and M32_083_PROOF is not None:
                    self.assertEqual(row["status"], "CLOSED_SCOPED")
                    self.assertEqual(row["workflow_step_audit"]["job_id"], M32_083_PROOF["postmain_job"])
                else:
                    self.assertEqual(row["status"], "OPEN_NOT_ACCEPTED")
                    self.assertEqual(row["evidence"], "NONE_ACCEPTED")
                    self.assertIsNone(row["workflow_step_audit"]["job_id"])
                self.assertIsNone(row["proof_audit"]["individual_test_step_result"])
                self.assertEqual(obs["observation_date"], "2026-11-13")
                self.assertEqual(obs["kind"], "WINDOWS_GITHUB_ACTIONS_VITEST_SUITE_LOG_ONLY")
                self.assertEqual(obs["pull_request_number"], pr)
                self.assertEqual(obs["source_head_sha"], sha)
                self.assertRegex(sha, r"^[0-9a-f]{40}$")
                self.assertEqual(obs["workflow_run_id"], run)
                self.assertEqual(obs["workflow_event"], "pull_request")
                self.assertEqual(obs["workflow_attempt"], 1)
                self.assertEqual(obs["workflow_status"], "COMPLETED_SUCCESS_EXACT_HEAD")
                self.assertEqual(obs["job_id"], job)
                self.assertEqual(obs["job_conclusion"], "success")
                self.assertEqual(obs["workflow_step_number"], 35)
                self.assertEqual(obs["workflow_step_name"], "Frontend tests")
                self.assertEqual(obs["workflow_step_conclusion"], "success")
                self.assertEqual(obs["suite_file"], suite)
                self.assertTrue((ROOT / suite).is_file())
                self.assertEqual(obs["suite_reported_tests"], count)
                self.assertEqual(obs["suite_log_marker"], f"{suite} ({count} tests)")
                self.assertEqual(obs["suite_log_locator"],
                    f"https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/{run}/job/{job}#step:35:1")
                self.assertEqual(obs["observation_result"],
                                 "SUITE_PASS_OBSERVED_NOT_NAMED_PER_CASE_ATTESTATION")
                self.assertEqual(obs["scope"], "SYNTHETIC_READ_ONLY_UNMOUNTED")
                for flag in ("requirement_acceptance", "sqlite_writer_acceptance",
                             "windows_operator_acceptance"):
                    self.assertIs(obs[flag], False)
        self.assertTrue(legacy_gate_valid(CHECK, "M32-078", MATRIX))
        self.assertEqual((MATRIX["total"], MATRIX["closed"], MATRIX["open"]),
                         (104,len(SCOPED_CLOSED_IDS),104-len(SCOPED_CLOSED_IDS)))


    def test_v6_named_cases_in_ci_do_not_close_open_requirements(self):
        """CI attests 11 synthetic case titles, not SQLite/writer/operator admission."""
        self.assertEqual(MATRIX["named_case_observation_review_date"], "2026-11-13")
        source = MATRIX["named_case_observation_source"]
        self.assertEqual((source["pull_request"], source["workflow_run_id"],
                          source["job_id"], source["step_number"], source["named_synthetic_cases"]),
                         (355, 43473302734, 132050546622, 36, 11))
        self.assertIs(source["requirement_acceptance"], False)
        self.assertIs(source["writer_acceptance"], False)
        groups = {"M32-075": ("src/m32WorldOrderBoundaries.test.tsx", 5),
                  "M32-080": ("src/m32WorldOrderBoundaries.test.tsx", 5),
                  "M32-079": ("src/m32WorldOrderIsolation.test.tsx", 6),
                  "M32-082": ("src/m32WorldOrderIsolation.test.tsx", 6),
                  "M32-083": ("src/m32WorldOrderIsolation.test.tsx", 6)}
        self.assertEqual({r["id"] for r in MATRIX["rows"]
                          if "synthetic_named_case_observation" in r}, set(groups))
        for row in MATRIX["rows"]:
            if row["id"] not in groups:
                self.assertNotIn("synthetic_named_case_observation", row)
                continue
            suite, count = groups[row["id"]]
            obs = row["synthetic_named_case_observation"]
            self.assertEqual((obs["workflow_run_id"], obs["job_id"], obs["workflow_step_number"]),
                             (43473302734, 132050546622, 36))
            self.assertEqual(obs["suite_file"], suite)
            self.assertEqual(obs["named_case_count"], count)
            self.assertEqual(len(obs["named_case_titles"]), count)
            self.assertEqual(len(set(obs["named_case_titles"])), count)
            for title in obs["named_case_titles"]:
                self.assertIn(title, (ROOT / suite).read_text(encoding="utf-8"))
            self.assertEqual(obs["negative_guard_cases"], 13)
            self.assertEqual(obs["workflow_step_conclusion"], "success")
            self.assertEqual(obs["scope"], "SYNTHETIC_READ_ONLY_UNMOUNTED")
            for flag in ("requirement_acceptance", "sqlite_writer_acceptance", "windows_operator_acceptance"):
                self.assertIs(obs[flag], False)
            if row["id"] == "M32-075":
                self.assertEqual(row["status"], "CLOSED_SCOPED")
                self.assertEqual(row["workflow_step_audit"]["job_id"], 140911580319)
            elif row["id"] == "M32-080" and M32_080_PROOF is not None:
                self.assertEqual(row["status"], "CLOSED_SCOPED")
                self.assertEqual(row["workflow_step_audit"]["job_id"], M32_080_PROOF["postmain_job"])
            elif row["id"] == "M32-082" and M32_082_PROOF is not None:
                self.assertEqual(row["status"], "CLOSED_SCOPED")
                self.assertEqual(row["workflow_step_audit"]["job_id"], M32_082_PROOF["postmain_job"])
            elif row["id"] == "M32-079" and M32_079_PROOF is not None:
                self.assertEqual(row["status"], "CLOSED_SCOPED")
                self.assertEqual(row["workflow_step_audit"]["job_id"], M32_079_PROOF["postmain_job"])
            elif row["id"] == "M32-083" and M32_083_PROOF is not None:
                self.assertEqual(row["status"], "CLOSED_SCOPED")
                self.assertEqual(row["workflow_step_audit"]["job_id"], M32_083_PROOF["postmain_job"])
            else:
                self.assertEqual(row["status"], "OPEN_NOT_ACCEPTED")
                self.assertEqual(row["evidence"], "NONE_ACCEPTED")
                self.assertIsNone(row["workflow_step_audit"]["job_id"])
            self.assertIsNone(row["proof_audit"]["individual_test_step_result"])
        self.assertEqual((MATRIX["total"], MATRIX["closed"], MATRIX["open"]), (104,len(SCOPED_CLOSED_IDS),104-len(SCOPED_CLOSED_IDS)))
        self.assertTrue(legacy_gate_valid(CHECK, "M32-078", MATRIX))

    def test_094_scoped_graph_proof_preserves_linux_risk_and_writer_stop(self):
        row = next(r for r in MATRIX["rows"] if r["id"] == "M32-094")
        proof = row["target_separation_scope"]
        self.assertEqual(row["status"], "CLOSED_SCOPED")
        self.assertEqual(proof["scope"], "CARGO_SELECTED_TARGET_GRAPH_ONLY")
        self.assertEqual(proof["source"], {
            "head_sha": "5206bba7f3196c454a22bf85d0d0dca879ee20e3",
            "run": 43594666828, "job": 132446512015})
        self.assertEqual(proof["windows"], {
            "target": "x86_64-pc-windows-msvc", "step": 57,
            "packages": 247, "glib_gtk_selected": False})
        self.assertEqual(proof["linux"], {
            "target": "x86_64-unknown-linux-gnu", "step": 58,
            "packages": 277, "glib": "0.18.5", "gtk": "0.18.2",
            "webkit2gtk": "2.0.2", "advisory": "GHSA-wrw7-89jp-8q8g",
            "risk": "OPEN_NOT_REMEDIATED"})
        self.assertEqual(proof["postmain"], {
            "head_sha": "8cba5e0bd758a39a501a5ee04c3957deec1ad36c",
            "run": 43610824403, "conclusion": "success"})
        for key in ("runtime_reachability_proven", "linux_build_performed",
                    "linux_distribution_authorized", "operator_data_access",
                    "writer_admission"):
            self.assertIs(proof[key], False)
        self.assertIn("- [x] **M32-094**", CHECK)
        # The 094 observation is historical; scoped fixes may close 092/093
        # without granting a Linux distribution or a native writer.
        for task in ("M32-092", "M32-093"):
            self.assertIn(f"- [{'x' if task in SECURITY_PROOFS else ' '}] **{task}**", CHECK)
            if task in SECURITY_PROOFS:
                self.assertFalse(SECURITY_PROOFS[task]["linux_distribution_authorized"])
                self.assertFalse(SECURITY_PROOFS[task]["writer_admission"])
                self.assertEqual(SECURITY_PROOFS[task]["remaining_open_alert"], 10)
        self.assertEqual(
            set(SCOPED_CLOSED_IDS),
            {r["id"] for r in MATRIX["rows"] if r["status"]=="CLOSED_SCOPED"})


    def test_20261119_four_open_requirements_have_exact_scoped_named_chromium_evidence(self):
        """Real GitHub job logs verified outside CI; source contract must not turn them into admission."""
        expected = {
            "M32-070": (392, 44412057826, "c8dce8c150b50d528c04a32779a6e8ded1fbe2c4",
                        135182534955, 44416272668, "38a9dc204f6f1a9d768c6d9e45519b472e420e8c",
                        "109-fictional-event-revisions-match-explicit-active-anchor",
                        "19 offers only the exact current anchor revision, without implicit selection",
                        "FORM_EXPLICIT_ANCHOR_COMPATIBLE_REVISION_ONLY"),
            "M32-071": (393, 44453364420, "bd42eaedfc60bb300cce647013540ab62b3b1013",
                        135322434231, 44455249407, "411d5a677feba151248e3e69c6225dc3a6876aab",
                        "110-fictional-event-history-readable-after-withdrawal",
                        "20 exposes an explicit read-only history picker without implicit inspection",
                        "READONLY_FICTIONAL_EVENT_HISTORY_ONLY"),
            "M32-075": (393, 44453364420, "bd42eaedfc60bb300cce647013540ab62b3b1013",
                        135322434231, 44455249407, "411d5a677feba151248e3e69c6225dc3a6876aab",
                        "111-fictional-event-history-escaped-and-universe-isolated",
                        None, "REACT_ESCAPE_AND_UNIVERSE_REMOUNT_ONLY"),
            "M32-081": (393, 44453364420, "bd42eaedfc60bb300cce647013540ab62b3b1013",
                        135322434231, 44455249407, "411d5a677feba151248e3e69c6225dc3a6876aab",
                        "110-fictional-event-history-readable-after-withdrawal",
                        "21 keeps a withdrawn event selectable as history without restoring it",
                        "WITHDRAWN_EVENT_HISTORY_RETAINED_IN_RAM_ONLY"),
        }
        self.assertEqual(MATRIX["latest_named_chromium_observation_review_date"], "2026-11-19")
        self.assertEqual(MATRIX["latest_named_chromium_observation_status"],
                         "FOUR_OPEN_REQUIREMENTS_HAVE_PARTIAL_FICTIONAL_CASE_LOGS_NO_ADMISSION")
        self.assertEqual({row["id"] for row in MATRIX["rows"]
                          if "latest_named_chromium_observation" in row}, set(expected))
        chromium = (ROOT / "tools/m32_browser_interaction.cjs").read_text(encoding="utf-8")
        vitest = (ROOT / "src/m32FictionalEventManualWorkshop.test.tsx").read_text(encoding="utf-8")
        self.assertIn("M32_BROWSER_REAL_CHROMIUM_PASS 111/111", chromium)
        for row in MATRIX["rows"]:
            if row["id"] not in expected:
                self.assertNotIn("latest_named_chromium_observation", row)
                continue
            (pr, run, sha, job, post, postsha, case, vitest_name, scope) = expected[row["id"]]
            obs = row["latest_named_chromium_observation"]
            with self.subTest(requirement=row["id"]):
                # Historical observations stay partial; later scoped closures need separate evidence.
                if row["id"] == "M32-070":
                    self.assertEqual(row["status"], "CLOSED_SCOPED")
                    self.assertIn("CHROMIUM_CASE_112_PASS", row["evidence"])
                elif row["id"] == "M32-071":
                    self.assertEqual(row["status"], "CLOSED_SCOPED")
                    self.assertIn("CHROMIUM_CASES_110_111_PASS", row["evidence"])
                    self.assertIn("UNMOUNTED_FICTIONAL_RAM_ONLY", row["evidence"])
                    self.assertIn("NEW_HEAD_CI_AND_POSTMAIN_REQUIRED", row["evidence"])
                    self.assertEqual(row["m32_071_scope"]["scope"],
                                     "UNMOUNTED_FICTIONAL_RAM_HISTORY_CONSULTATION_DESIGN_ONLY")
                elif row["id"] == "M32-075":
                    self.assertEqual(row["status"], "CLOSED_SCOPED")
                    self.assertIn("UNMOUNTED_FICTIONAL_RAM_ONLY", row["evidence"])
                elif row["id"] == "M32-081" and M32_081_PROOF is not None:
                    self.assertEqual(row["status"], "CLOSED_SCOPED")
                    self.assertEqual(row["workflow_step_audit"]["job_id"], M32_081_PROOF["postmain_job"])
                else:
                    self.assertEqual(row["status"], "OPEN_NOT_ACCEPTED")
                    self.assertEqual(row["evidence"], "NONE_ACCEPTED")
                self.assertEqual(obs["date"], "2026-11-19")
                self.assertEqual(obs["evidence_kind"], "EXACT_HEAD_NAMED_CHROMIUM_CASE_LOG_SYNTHETIC_ONLY")
                self.assertEqual((obs["pull_request_number"], obs["source_workflow_run_id"],
                                  obs["source_workflow_head_sha"], obs["source_workflow_job_id"]),
                                 (pr, run, sha, job))
                self.assertRegex(sha, r"^[0-9a-f]{40}$")
                self.assertEqual(obs["source_log_locator"],
                                 f"https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/{run}/job/{job}")
                self.assertEqual(obs["source_workflow_conclusion"], "completed_success")
                self.assertEqual((obs["independent_postmain_run_id"],
                                  obs["independent_postmain_head_sha"],
                                  obs["independent_postmain_conclusion"]),
                                 (post, postsha, "completed_success"))
                self.assertEqual(obs["named_chromium_case"], case)
                self.assertIn(case, chromium)
                self.assertEqual(obs["chromium_source_file"], "tools/m32_browser_interaction.cjs")
                self.assertEqual(obs["scoped_vitest_suite"],
                                 "src/m32FictionalEventManualWorkshop.test.tsx")
                self.assertEqual(obs["scoped_vitest_case_title"], vitest_name)
                if vitest_name:
                    self.assertIn(vitest_name, vitest)
                self.assertEqual(obs["observation_scope"], scope)
                for flag in ("requirement_acceptance", "writer_admission",
                             "operator_acceptance", "p4_runtime_authorized"):
                    self.assertIs(obs[flag], False)
                self.assertIs(obs["individual_case_is_not_entire_requirement"], True)
                self.assertIsNone(row["proof_audit"]["individual_test_step_result"])
                if row["id"] == "M32-071":
                    self.assertEqual(row["workflow_step_audit"]["job_id"], 140135439282)
                elif row["id"] == "M32-075":
                    self.assertEqual(row["workflow_step_audit"]["job_id"], 140911580319)
                elif row["id"] == "M32-081" and M32_081_PROOF is not None:
                    self.assertEqual(row["workflow_step_audit"]["job_id"], M32_081_PROOF["postmain_job"])
                    self.assertEqual(row["workflow_step_audit"]["step_number"], M32_081_PROOF["step"])
                elif row["id"] != "M32-070":
                    self.assertIsNone(row["workflow_step_audit"]["job_id"])
        self.assertTrue(legacy_gate_valid(CHECK, "M32-078", MATRIX))
        self.assertEqual((MATRIX["total"], MATRIX["closed"], MATRIX["open"]),
                         (104, len(SCOPED_CLOSED_IDS), 104-len(SCOPED_CLOSED_IDS)))

    def test_20261119_traceability_observation_cannot_promote_open_requirements(self):
        """Adversarial tampering to a source SHA or operator flag must fail the scoped contract."""
        observed = {
            row["id"]: row["latest_named_chromium_observation"]
            for row in MATRIX["rows"] if "latest_named_chromium_observation" in row
        }
        for requirement in ("M32-070", "M32-071", "M32-075", "M32-081"):
            value = observed[requirement]
            with self.subTest(requirement=requirement):
                self.assertNotEqual(value["source_workflow_head_sha"], "0" * 40)
                self.assertIs(value["operator_acceptance"], False)
                self.assertIs(value["writer_admission"], False)
                self.assertEqual(next(row for row in MATRIX["rows"]
                                      if row["id"] == requirement)["status"], "CLOSED_SCOPED" if requirement in ("M32-070","M32-071","M32-075") or (requirement == "M32-081" and M32_081_PROOF is not None) else "OPEN_NOT_ACCEPTED")
        self.assertEqual(MATRIX["gate"], "IN_PROGRESS_NOT_ACCEPTED")


    def test_m32_070_named_case_112_scope_and_negative_boundary(self):
        row = next(x for x in MATRIX["rows"] if x["id"] == "M32-070")
        scope = row["m32_070_scope"]
        self.assertEqual(row["status"], "CLOSED_SCOPED")
        self.assertEqual(scope["scope"], "UNMOUNTED_FICTIONAL_MANUAL_CALENDAR_EVENT_DESIGN_ONLY")
        self.assertEqual(scope["named_case"], "112-m32070-manual-calendar-dated-event-correction")
        self.assertEqual(scope["observed_case_pass_occurrences"], 2)
        self.assertEqual(scope["observed_browser_suite"], "112/112")
        self.assertEqual((scope["observed_manual_chronology_suite_tests"],
                          scope["observed_event_workshop_suite_tests"]), (69, 61))
        self.assertEqual(row["proof_audit"]["workflow_run_id"], 45676775940)
        self.assertEqual(row["workflow_step_audit"]["job_id"], 139426293333)
        for flag in ("writer_admitted", "runtime_app_mounted", "operator_acceptance"):
            self.assertIs(scope[flag], False)
        self.assertIs(scope["new_head_ci_and_postmain_required"], True)
        self.assertIs(scope["requalify_on_live_integration"], True)
        self.assertIs(row["latest_named_chromium_observation"]["requirement_acceptance"], False)
        self.assertIn(scope["named_case"], (ROOT/"tools/m32_browser_interaction.cjs").read_text(encoding="utf-8"))
        self.assertTrue(legacy_gate_valid(CHECK, "M32-078", MATRIX))

    def test_m32_004_scoped_handoff_closure_retains_negative_scope(self):
        row = next(x for x in MATRIX["rows"] if x["id"] == "M32-004")
        self.assertEqual(row["status"], "CLOSED_SCOPED")
        self.assertIn("- [x] **M32-004**", CHECK)
        self.assertIn("POSTMAIN_RUN=#44611547386", row["evidence"])
        self.assertIn("POSTMAIN_SHA=9ec8aef81198f3ce8f376ce78435c43aa320351d",
                      row["evidence"])
        self.assertIn("NO_OPERATOR_ADMISSION", row["evidence"])
        self.assertFalse(row["proof_audit"]["operator_runtime_acceptance"])
        self.assertFalse(row["workflow_step_audit"]["Windows_operator_workflow_admission"])
        self.assertEqual(MATRIX["gate"], "IN_PROGRESS_NOT_ACCEPTED")
        self.assertTrue(legacy_gate_valid(CHECK, "M32-078", MATRIX))
        if "M32-009" in WINDOWS_PROOFS:
            self.assertIn("- [x] **M32-009**", CHECK)
            self.assertIs(WINDOWS_PROOFS["M32-009"]["global_r1_proven"], False)
            self.assertIs(WINDOWS_PROOFS["M32-009"]["writer_admission"], False)
        else:
            self.assertIn("- [ ] **M32-009**", CHECK)
        for number in ("031","039","042"):
            self.assertIn(f"- [ ] **M32-{number}**", CHECK)
        if M32_020_PROOF is None:
            self.assertIn("- [ ] **M32-020**", CHECK)
        else:
            self.assertIn("- [x] **M32-020**", CHECK)
            self.assertIs(M32_020_PROOF["documentary_alternative_only"], True)
            self.assertIs(M32_020_PROOF["writer_stop"], True)
            for key in ("atomic_custody_proven", "unobserved_aba_excluded", "live_wal_index_proven", "exclusive_non_shm_shortcut_authorized", "global_r4_proven", "runtime_admission", "writer_admission", "operator_acceptance"):
                self.assertIs(M32_020_PROOF[key], False)
        history = next(x for x in MATRIX["rows"] if x["id"] == "M32-071")
        self.assertIn("- [x] **M32-071**", CHECK)
        self.assertEqual(history["status"], "CLOSED_SCOPED")
        for flag in ("writer_admitted", "runtime_app_mounted", "operator_acceptance"):
            self.assertIs(history["m32_071_scope"][flag], False)


    def test_m32_005_scoped_dated_status_truth_without_operator_admission(self):
        row = next(x for x in MATRIX["rows"] if x["id"] == "M32-005")
        self.assertEqual(row["status"], "CLOSED_SCOPED")
        self.assertIn("- [x] **M32-005**", CHECK)
        self.assertIn("RUN=#44778790112", row["evidence"])
        self.assertIn("POSTMAIN_RUN=#44789068367", row["evidence"])
        self.assertIn("POSTMAIN_SHA=087996c2f62e4c7a90b7afc1d57031917d7b3701",
                      row["evidence"])
        self.assertIn("NO_OPERATOR_ADMISSION", row["evidence"])
        self.assertFalse(row["proof_audit"]["operator_runtime_acceptance"])
        self.assertFalse(row["workflow_step_audit"]["Windows_operator_workflow_admission"])
        self.assertEqual(MATRIX["gate"], "IN_PROGRESS_NOT_ACCEPTED")
        self.assertTrue(legacy_gate_valid(CHECK, "M32-007", MATRIX))
        for id in ("M32-078","M32-081"):
            self.assertEqual(next(x for x in MATRIX["rows"] if x["id"] == id)["status"],
                             "CLOSED_SCOPED" if id in SCOPED_CLOSED_IDS else "OPEN_NOT_ACCEPTED")

    def test_m32_006_scoped_audit_is_not_writer_or_deletion_proof(self):
        row = next(x for x in MATRIX["rows"] if x["id"] == "M32-006")
        self.assertEqual(row["status"], "CLOSED_SCOPED")
        self.assertIn("- [x] **M32-006**", CHECK)
        self.assertIn("POSTMAIN_RUN=#44818205234",row["evidence"])
        self.assertIn("NO_DELETION_HISTORY_PROOF",row["evidence"])
        self.assertFalse(row["proof_audit"]["operator_runtime_acceptance"])
        self.assertFalse(row["workflow_step_audit"]["Windows_operator_workflow_admission"])
        self.assertTrue(legacy_gate_valid(CHECK, "M32-007", MATRIX))

    def test_20261121_pr215_23_path_and_p3bh_observations_do_not_close_gates(self):
        index={x["id"]:x for x in MATRIX["rows"]}
        for i in ("M32-007",):
            self.assertTrue(legacy_gate_valid(CHECK, i, MATRIX))
        view=index["M32-007"]["latest_pr215_scoped_observation"]
        self.assertEqual((view["paths"],view["identical"],view["different"],view["absent"]),
                         (23,6,17,0))
        self.assertEqual(view["source_main"],
                         "c4122c575f1e19b903acf5ca268cc6ab9d09f4fd")
        self.assertTrue((ROOT/view["report"]).is_file())
        self.assertFalse(view["old_tree_truncated"])
        self.assertFalse(view["main_tree_truncated"])
        self.assertFalse(view["requirement_acceptance"])
        self.assertFalse(view["writer_admission"])
        self.assertFalse(view["operator_acceptance"])
        x=index["M32-075"]["latest_p3bh_candidate"]
        self.assertIn("38 shows an explicit reset button",x["test_case"])
        self.assertIn("NOT_RUN",x["source_ci_status"])
        self.assertFalse(x["browser_click_attested"])
        self.assertFalse(x["operator_acceptance"])
        self.assertFalse(x["requirement_acceptance"])
        self.assertEqual((MATRIX["total"],MATRIX["closed"],MATRIX["open"]),EXPECTED_COUNTS)

    def test_20261121_p3bi_bounded_pages_and_pr35_cursor_stay_partial(self):
        index={x["id"]:x for x in MATRIX["rows"]}
        for k in ("M32-007",):
            self.assertTrue(legacy_gate_valid(CHECK, k, MATRIX))
        former=index["M32-007"]["latest_pr35_cursor_non_equivalence"]
        self.assertEqual(former["source_main"],"ac3fd7c8ba04eaed46342175c7cbef958ca5f9c6")
        self.assertTrue((ROOT/former["report"]).is_file())
        self.assertEqual(former["stage23_status"],"NOT_PORTED")
        self.assertIs(former["numeric_id_paging_equivalence"],False)
        self.assertEqual((former["old_missing_paths"],former["pr215_review_pending"]),(68,4))
        self.assertFalse(former["requirement_acceptance"])
        candidate=index["M32-071"]["latest_p3bi_candidate"]
        self.assertEqual(candidate["allowed_page_sizes"],[5,10,20])
        self.assertTrue((ROOT/candidate["source_file"]).is_file())
        self.assertIn("NOT_RUN",candidate["source_ci_status"])
        self.assertFalse(candidate["browser_click_attested"])
        self.assertFalse(candidate["operator_acceptance"])
        self.assertEqual((MATRIX["total"],MATRIX["closed"],MATRIX["open"]),EXPECTED_COUNTS)

    def test_pr35_84path_and_p3bj_not_accepted(self):
        index={r["id"]:r for r in MATRIX["rows"]}
        for key in ("M32-007","M32-050"):
            rec=index[key]["latest_pr35_84path_candidate"]
            self.assertEqual((rec["paths"],rec["identical"],rec["divergent"],rec["absent"]),(84,5,11,68))
            self.assertTrue((ROOT/rec["report"]).is_file())
            self.assertFalse(rec["requirement_acceptance"])
            self.assertFalse(rec["writer_admission"])
            self.assertTrue(legacy_gate_valid(CHECK, key, MATRIX))
        rec=index["M32-071"]["latest_p3bj_candidate"]
        self.assertEqual(rec["orders"],["insertion","reverse-insertion"])
        self.assertIn("NOT_RUN",rec["source_ci_status"])
        self.assertFalse(rec["operator_acceptance"])
        self.assertIn("- [x] **M32-071**",CHECK)
        self.assertEqual((MATRIX["total"],MATRIX["closed"],MATRIX["open"]),EXPECTED_COUNTS)

    def test_p3bl_and_pr215_seven_old_handoff_scoped_not_accepted(self):
        idx={r["id"]:r for r in MATRIX["rows"]}
        for key in ("M32-007","M32-050"):
            rec=idx[key]["latest_pr215_seven_handoff_scoping"]
            self.assertEqual((rec["old_tests"],rec["document_references"],
                              rec["old_self_data_keys_no_longer_literal"]),(7,7,6))
            self.assertTrue((ROOT/rec["report"]).is_file())
            self.assertFalse(rec["semantic_equivalence_attested"])
            self.assertFalse(rec["writer_admission"])
            self.assertTrue(legacy_gate_valid(CHECK, key, MATRIX))
        for key in ("M32-071","M32-081"):
            feature=idx[key]["latest_p3bl_candidate"]
            self.assertEqual(feature["choices"],["linked","unlinked"])
            self.assertTrue(feature["unlinked_not_unknown"])
            self.assertIn("NOT_RUN",feature["source_ci_status"])
            self.assertTrue((ROOT/feature["report"]).is_file())
            self.assertIn(f"- [{'x' if key == 'M32-071' or (key == 'M32-081' and M32_081_PROOF is not None) else ' '}] **{key}**",CHECK)
        self.assertEqual((MATRIX["total"],MATRIX["closed"],MATRIX["open"]),EXPECTED_COUNTS)

    def test_p3bm_and_pr215_old_146_147_remain_partial(self):
        idx={r["id"]:r for r in MATRIX["rows"]}
        for key in ("M32-007","M32-050"):
            rec=idx[key]["latest_pr215_old146_147_assertion_review"]
            self.assertEqual(rec["old_cases"],[146,147])
            self.assertEqual(rec["review_remaining"],[148,149,150,151,152])
            self.assertFalse(rec["semantic_equivalence_attested"])
            self.assertFalse(rec["writer_admission"])
            self.assertIn("NOT_RUN",rec["source_ci_status"])
            self.assertTrue((ROOT/rec["report"]).is_file())
            self.assertTrue(legacy_gate_valid(CHECK, key, MATRIX))
        for key in ("M32-071","M32-081"):
            rec=idx[key]["latest_p3bm_candidate"]
            self.assertEqual(rec["choices"],["linked","unlinked"])
            self.assertTrue(rec["same_historical_version"])
            self.assertTrue(rec["source_link_distinct_from_anchor_link"])
            self.assertFalse(rec["operator_acceptance"])
            self.assertIn("NOT_RUN",rec["source_ci_status"])
            self.assertTrue((ROOT/rec["report"]).is_file())
            self.assertIn(f"- [{'x' if key == 'M32-071' or (key == 'M32-081' and M32_081_PROOF is not None) else ' '}] **{key}**",CHECK)
        self.assertEqual((MATRIX["total"],MATRIX["closed"],MATRIX["open"]),EXPECTED_COUNTS)

    def test_p3bn_and_seven_old_pr215_cases_stay_source_only(self):
        idx={r["id"]:r for r in MATRIX["rows"]}
        for key in ("M32-007","M32-050"):
            rec=idx[key]["latest_pr215_old148_152_assertion_review"]
            self.assertEqual(rec["cases_reviewed"],[148,149,150,151,152])
            self.assertEqual(rec["total_old_handoff_cases_inventory"],7)
            self.assertFalse(rec["semantic_equivalence_attested"])
            self.assertFalse(rec["writer_admission"])
            self.assertIn("NOT_RUN",rec["source_ci_status"])
            self.assertTrue((ROOT/rec["report"]).is_file())
            self.assertTrue(legacy_gate_valid(CHECK, key, MATRIX))
        for key in ("M32-079","M32-082"):
            rec=idx[key]["latest_p3bn_candidate"]
            self.assertEqual(rec["universes"],["fiction-alpha","fiction-beta"])
            self.assertEqual(rec["temporal_kinds"],["exact","approximate","relative","unknown"])
            self.assertEqual(rec["novels_per_universe"],2)
            self.assertEqual(rec["vitest_cases"],[49,50])
            self.assertFalse(rec["operator_acceptance"])
            self.assertFalse(rec["runtime_acceptance"])
            self.assertIn("NOT_RUN",rec["source_ci_status"])
            self.assertTrue((ROOT/rec["report"]).is_file())
            self.assertTrue(legacy_gate_valid(CHECK, key, MATRIX))
        self.assertEqual((MATRIX["total"],MATRIX["closed"],MATRIX["open"]),EXPECTED_COUNTS)

    def test_p3bo_four_fields_and_pr215_literal_review_stay_unaccepted(self):
        index={row["id"]:row for row in MATRIX["rows"]}
        for key in ("M32-007","M32-050"):
            rec=index[key]["latest_pr215_four_review_literal_scope"]
            self.assertEqual(rec["historical_review_paths"],4)
            self.assertEqual(rec["literal_comparison_paths"],4)
            self.assertEqual(rec["accepted_paths"],0)
            self.assertFalse(rec["semantic_equivalence_attested"])
            self.assertFalse(rec["writer_admission"])
            self.assertIn("NOT_RUN",rec["source_ci_status"])
            self.assertTrue((ROOT/rec["report"]).is_file())
            self.assertTrue(legacy_gate_valid(CHECK, key, MATRIX))
        for key in ("M32-071","M32-081"):
            rec=index[key]["latest_p3bo_candidate"]
            self.assertEqual(rec["choices"],["title","note","anchor_id","source_revision_id"])
            self.assertTrue(rec["same_historical_version"])
            self.assertTrue(rec["withdrawal_not_correction"])
            self.assertEqual(rec["vitest_cases"],[51,52])
            self.assertFalse(rec["operator_acceptance"])
            self.assertIn("NOT_RUN",rec["source_ci_status"])
            self.assertTrue((ROOT/rec["report"]).is_file())
            self.assertIn(f"- [{'x' if key == 'M32-071' or (key == 'M32-081' and M32_081_PROOF is not None) else ' '}] **{key}**",CHECK)
        self.assertEqual((MATRIX["total"],MATRIX["closed"],MATRIX["open"]),EXPECTED_COUNTS)

    def test_m32_078_accepted_proof_gap_ledger_never_invents_runtime(self):
        ledger=json.loads((ROOT/"docs/qualification/M3_2_M32_078_ACCEPTED_PROOF_GAPS_20261122.json").read_text(encoding="utf-8"))
        self.assertEqual(ledger["schema"],"M32_078_ACCEPTED_PROOF_GAPS_V1")
        self.assertEqual(ledger["origin_matrix"],
                         "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json")
        self.assertEqual((ledger["total"],ledger["closed_scoped"],ledger["open_not_accepted"]),EXPECTED_COUNTS)
        open_rows=[row for row in MATRIX["rows"] if row["status"]=="OPEN_NOT_ACCEPTED"]
        closed_rows=[row for row in MATRIX["rows"] if row["status"]=="CLOSED_SCOPED"]
        self.assertEqual(ledger["closed_ids"],[r["id"] for r in closed_rows])
        self.assertEqual([r["id"] for r in ledger["open_rows"]],
                         [r["id"] for r in open_rows])
        for key in ("track","gate"):
            expected={v:sum(r[key]==v for r in open_rows)
                      for v in sorted({r[key] for r in open_rows})}
            self.assertEqual(ledger[key+"_open_counts"],expected)
        for stored,canonical in zip(ledger["open_rows"],open_rows):
            with self.subTest(requirement=canonical["id"]):
                for key in ("id","track","gate","verification_target"):
                    self.assertEqual(stored[key],canonical[key])
                self.assertEqual(stored["next_proof"],canonical["next_proof"])
                self.assertEqual(stored["accepted_evidence"],"NONE_ACCEPTED")
                self.assertEqual(canonical["evidence"],"NONE_ACCEPTED")
                self.assertIsNone(stored["accepted_workflow_head_sha"])
                self.assertIsNone(stored["accepted_workflow_run_id"])
                self.assertIsNone(stored["accepted_job_id"])
                self.assertIsNone(canonical["proof_audit"]["workflow_head_sha"])
                self.assertIsNone(canonical["proof_audit"]["workflow_run_id"])
                self.assertIsNone(canonical["workflow_step_audit"]["job_id"])
                self.assertFalse(stored["accepted_operator_runtime"])
        candidate=next(r for r in MATRIX["rows"] if r["id"]=="M32-078")
        audit=candidate["latest_accepted_proof_gap_ledger_candidate"]
        self.assertFalse(audit["operator_acceptance"])
        self.assertFalse(audit["requirement_acceptance"])
        self.assertIn("NOT_RUN",audit["source_ci_status"])
        self.assertTrue(legacy_gate_valid(CHECK, "M32-078", MATRIX))
        self.assertEqual(MATRIX["gate"],"IN_PROGRESS_NOT_ACCEPTED")

    def test_m32_003_protocol_scope_requires_fresh_future_pr_reviews(self):
        row=next(x for x in MATRIX["rows"] if x["id"]=="M32-003")
        report_path=ROOT/"docs/qualification/M3_2_M32_003_PROTECT_MAIN_SCOPED_PROOF_20261122.md"
        self.assertTrue(report_path.is_file())
        report=report_path.read_text(encoding="utf-8")
        data=row["m32_003_protect_main_review"]
        self.assertEqual(row["status"],"CLOSED_SCOPED")
        self.assertEqual((data["historical_pr"],data["ruleset_id"]),(415,24895490))
        self.assertEqual(data["ruleset_enforcement"],"active")
        self.assertEqual(data["bypass_actors"],[])
        self.assertTrue(data["strict_required_status_checks_policy"])
        self.assertEqual(data["required_job"],"Windows frontend and Rust checks")
        self.assertEqual(data["unresolved_review_threads"],0)
        self.assertTrue(data["future_pr_recheck_required"])
        self.assertFalse(data["operator_runtime_acceptance"])
        self.assertFalse(data["writer_admission"])
        self.assertEqual(row["proof_audit"]["workflow_run_id"],45006510217)
        self.assertEqual(row["workflow_step_audit"]["job_id"],137159200585)
        for marker in ("OBLIGATOIRE", "pour chaque PR future", "bypass_actors=[]",
                       "expected_head_sha", "CI Windows", "M3.2 IN_PROGRESS_NOT_ACCEPTED",
                       "STOP Writer/R1–R9 NOT_PROVEN"):
            self.assertIn(marker,report)
        self.assertIn("- [x] **M32-003**",CHECK)
        self.assertTrue(legacy_gate_valid(CHECK, "M32-078", MATRIX))

    def test_metadata_does_not_grant_writer_admission(self):
        self.assertEqual(MATRIX["gate"],"IN_PROGRESS_NOT_ACCEPTED")
        for term in ("R1–R9 NOT_PROVEN","G3 STOP_UNAVAILABLE","P4 STOP","Greenfield"):
            self.assertIn(term,SCOPE)


class M32078CurrentLedgerDatedContract(unittest.TestCase):
    """Historical gap snapshot is not current accepted evidence."""
    REPORT = ROOT / "docs/qualification/M3_2_M32_078_CURRENT_LEDGER_RECONCILIATION_20261123.md"
    OLD = ROOT / "docs/qualification/M3_2_M32_078_ACCEPTED_PROOF_GAPS_20261122.md"
    LEDGER = ROOT / "docs/qualification/M3_2_M32_078_ACCEPTED_PROOF_GAPS_20261122.json"

    @classmethod
    def guard(cls, report, previous, ledger, matrix, checklist):
        for token in ("HISTORICAL_REPORT_SNAPSHOT_NOT_CURRENT", "NO_AUTO_ACCEPTANCE",
                      "NO_RUNTIME_ADMISSION", "12/92 → 13/91",
                      "21 CLOSED_SCOPED / 83 OPEN_NOT_ACCEPTED",
                      "R1–R9 NOT_PROVEN", "M32-078 [ ] reste ouverte"):
            if token not in report:
                raise ValueError("STOP current report drift " + token)
        if "HISTORICAL_REPORT_SNAPSHOT_NOT_CURRENT" not in previous:
            raise ValueError("STOP historical report not labeled")
        closed=[r for r in matrix["rows"] if r["status"]=="CLOSED_SCOPED"]
        open_rows=[r for r in matrix["rows"] if r["status"]=="OPEN_NOT_ACCEPTED"]
        if (matrix["total"],matrix["closed"],matrix["open"])!=EXPECTED_COUNTS or (
            ledger["total"],ledger["closed_scoped"],ledger["open_not_accepted"])!=EXPECTED_COUNTS:
            raise ValueError("STOP ledger counts")
        if ledger["closed_ids"] != [r["id"] for r in closed] or (
            [r["id"] for r in ledger["open_rows"]] != [r["id"] for r in open_rows]):
            raise ValueError("STOP ledger ID drift")
        for key in ("track","gate"):
            expected={v:sum(row[key]==v for row in open_rows)
                      for v in sorted({row[key] for row in open_rows})}
            if ledger[key+"_open_counts"]!=expected:
                raise ValueError("STOP gate or track counts")
        for a,b in zip(ledger["open_rows"],open_rows):
            for key in ("id","track","gate","verification_target","next_proof"):
                if a[key]!=b[key]:
                    raise ValueError("STOP open row drift " + key)
            if a["accepted_evidence"]!="NONE_ACCEPTED" or b["evidence"]!="NONE_ACCEPTED" or any(
                a[key] is not None for key in ("accepted_workflow_head_sha",
                "accepted_workflow_run_id","accepted_job_id")
            ) or a["accepted_operator_runtime"] is not False:
                raise ValueError("STOP false acceptance")
        if "- [x] **M32-003**" not in checklist or not legacy_gate_valid(checklist, "M32-078", matrix):
            raise ValueError("STOP false M32-078 closure")
        if matrix["gate"]!="IN_PROGRESS_NOT_ACCEPTED":
            raise ValueError("STOP gate promotion")
        return len(open_rows)

    def test_20261123_m32_078_json_matrix_and_report_are_consistent(self):
        self.assertEqual(self.guard(self.REPORT.read_text(encoding="utf-8"),
                                    self.OLD.read_text(encoding="utf-8"),
                                    json.loads(self.LEDGER.read_text(encoding="utf-8")),
                                    MATRIX,CHECK),EXPECTED_COUNTS[2])

    def test_20261123_m32_078_rejects_stale_count_and_false_proof(self):
        report=self.REPORT.read_text(encoding="utf-8")
        old=self.OLD.read_text(encoding="utf-8")
        data=json.loads(self.LEDGER.read_text(encoding="utf-8"))
        with self.assertRaisesRegex(ValueError,"current report drift"):
            self.guard(report.replace("12/92 → 13/91","12/92 → 12/92"),
                       old,data,MATRIX,CHECK)
        false=json.loads(json.dumps(data))
        false["open_rows"][0]["accepted_evidence"]="CI_PASS"
        with self.assertRaisesRegex(ValueError,"false acceptance"):
            self.guard(report,old,false,MATRIX,CHECK)

    def test_20261123_m32_078_rejects_false_close_and_missing_gap(self):
        report=self.REPORT.read_text(encoding="utf-8")
        old=self.OLD.read_text(encoding="utf-8")
        data=json.loads(self.LEDGER.read_text(encoding="utf-8"))
        with self.assertRaisesRegex(ValueError,"false M32-078 closure"):
            self.guard(report,old,data,MATRIX,forged_checked(CHECK, "M32-078"))
        false=json.loads(json.dumps(data))
        false["open_rows"].pop()
        with self.assertRaisesRegex(ValueError,"ID drift"):
            self.guard(report,old,false,MATRIX,CHECK)


class M32074CanonBoundarySourceTests(unittest.TestCase):
    """The fictional UI cannot turn M2 material into canon by import or IPC."""
    @staticmethod
    def guard(name, source):
        bad = (
            r'''from\s*["']\.?/?(?:FactWorkspace|factDomain|FactErrorBoundary|HierarchyWorkspace|EntityWorkspace|App)(?:\.[jt]sx?)?["']''',
            r'''from\s*["']@tauri-apps/''',
            r'''\b(?:invoke|fetch|require|localStorage|sessionStorage|indexedDB)\s*\(''',
            r'''\bimport\s*\(''',
            r'''\bAPPROVE_CANON\b''',
            r'''\bREVOKE_CANON\b''',
        )
        for pattern in bad:
            if re.search(pattern, source):
                raise ValueError("STOP M32-074 canon boundary " + name)
        return True

    def test_20261123_m32_074_no_prod_entry_to_fictional_ui(self):
        root = ROOT / "src"
        for name in ("App.tsx", "main.tsx"):
            text = (root / name).read_text(encoding="utf-8")
            self.assertNotRegex(text, r'''(?:from\s*["']\./|import\s*\(["']\./)[mM]32''')
            self.assertNotIn("m32BrowserLab", text)
        modules = sorted(p for p in root.iterdir()
                         if p.suffix in (".ts", ".tsx")
                         and p.name.lower().startswith("m32")
                         and not p.name.endswith((".test.ts", ".test.tsx")))
        self.assertGreaterEqual(len(modules), 20)
        for module in modules:
            with self.subTest(module=module.name):
                self.assertTrue(self.guard(module.name, module.read_text(encoding="utf-8")))

    def test_20261123_m32_074_m2_canon_requires_human_confirmation(self):
        domain = (ROOT / "src/factDomain.ts").read_text(encoding="utf-8")
        ui = (ROOT / "src/FactWorkspace.tsx").read_text(encoding="utf-8")
        for marker in ("APPROVE_CANON", "REVOKE_CANON", "if(!confirmed)"):
            self.assertIn(marker, domain)
        self.assertIn("Je confirme personnellement", ui)
        self.assertNotIn("m32BrowserLab", ui)

    def test_20261123_m32_074_refuses_cross_boundary_injections(self):
        for candidate in ('import {approve} from "./factDomain";',
                          'import {invoke} from "@tauri-apps/api/core";',
                          'invoke("approve_canon");', 'APPROVE_CANON',
                          'fetch("/facts")', 'import("./FactWorkspace")'):
            with self.subTest(candidate=candidate), self.assertRaisesRegex(ValueError, "STOP M32-074"):
                self.guard("synthetic", candidate)

    def test_20261123_m32_074_closed_only_on_unmounted_source_boundary(self):
        self.assertIn("- [x] **M32-074**", CHECK)
        row = next(x for x in MATRIX["rows"] if x["id"] == "M32-074")
        self.assertEqual(row["status"], "CLOSED_SCOPED")
        self.assertEqual(row["gate"], "SCOPED_EVIDENCE_REQUIRED")
        self.assertIn("RUN=#45244745620", row["evidence"])
        scope = row["canon_separation_scope"]
        self.assertEqual(scope["scope"], "SOURCE_ONLY_UNMOUNTED_CHRONOLOGY_CURRENT_TREE")
        self.assertTrue(scope["source_guard_required_for_future_changes"])
        self.assertTrue(scope["requires_new_proof_if_m32_mounted"])
        for key in ("app_mount", "canonical_promotion", "m2_fact_writer_invoke",
                    "operator_runtime_acceptance", "writer_admission"):
            self.assertIs(scope[key], False)
        self.assertEqual(MATRIX["gate"], "IN_PROGRESS_NOT_ACCEPTED")


class M32076NoFalsePersistenceSourceContract(unittest.TestCase):
    """Source-only nonmounted fixture closure; real writer refusal is NOT proved."""
    def test_20261124_076_labels_flags_and_g3_are_explicit(self):
        source=(ROOT/"src/m32FictionalPersistenceNotice.tsx").read_text(encoding="utf-8")
        for token in ("persisted: false", "writer_called: false", "writer_authorized: false",
                      '"non_persisted"', '"action_refused"', "G3 STOP_UNAVAILABLE",
                      "Aucune sauvegarde", "STOP M32-076"):
            self.assertIn(token,source)
        for unsafe in ('@tauri-apps/api/core', 'localStorage.setItem', 'fetch('):
            self.assertNotIn(unsafe,source)
        for path in ("M32ManualChronologyLab.tsx", "M32FictionalEventManualWorkshop.tsx",
                     "M32P3FictionalCommandWorkshop.tsx", "M32P4aStageReviewPanel.tsx"):
            ui=(ROOT/"src"/path).read_text(encoding="utf-8")
            self.assertIn("M32FictionalPersistenceNotice",ui)
        event_ui=(ROOT/"src/M32FictionalEventManualWorkshop.tsx").read_text(encoding="utf-8")
        self.assertNotIn("Enregistrer une nouvelle version",event_ui)
        self.assertIn("Créer une nouvelle version fictive en mémoire",event_ui)
        browser=(ROOT/"tools/m32_browser_interaction.cjs").read_text(encoding="utf-8")
        self.assertEqual(browser.count('name: "Créer une nouvelle version fictive en mémoire"'),3)
        self.assertNotIn('name: "Enregistrer une nouvelle version"',browser)

    def test_20261124_076_proof_never_claims_real_writer_or_operator(self):
        row=next(a for a in MATRIX["rows"] if a["id"]=="M32-076")
        self.assertEqual(row["status"],"CLOSED_SCOPED")
        self.assertEqual(row["gate"],"SCOPED_EVIDENCE_REQUIRED")
        scope=row["m32_076_scope"]
        self.assertEqual(scope["scope"],"UNMOUNTED_BROWSER_FIXTURE_NONPERSISTENCE_ONLY")
        self.assertTrue(scope["reopen_on_real_writer_integration"])
        self.assertTrue(scope["new_head_ci_and_postmain_required"])
        for key in ("writer_real_refusal_tested","writer_called","writer_authorized",
                    "real_file_mutation","app_mounted","real_operator_acceptance"):
            self.assertIs(scope[key],False)
        self.assertIn("- [x] **M32-076**",CHECK)
        self.assertIn("- [ ] **M32-077**",CHECK)
        self.assertTrue(legacy_gate_valid(CHECK, "M32-078", MATRIX))
        self.assertEqual(MATRIX["gate"],"IN_PROGRESS_NOT_ACCEPTED")


class M32069ThreeOrdersScopedSourceContract(unittest.TestCase):
    """Three visual fictional coordinates, never an operator or persistent admission."""
    def test_20261124_069_panels_separate_world_narration_reader(self):
        ui=(ROOT/"src/M32ManualChronologyLab.tsx").read_text(encoding="utf-8")
        for key in ("Chronologie du monde fictif","Ordre de narration fictif",
                    "Révélation au lecteur fictive","Temps du monde — décision humaine",
                    "Ordre de narration — lecture seule du manuscrit",
                    "Révélation au lecteur — lecture seule",
                    "Aucune conversion silencieuse"):
            self.assertIn(key,ui)
        tests=(ROOT/"src/m32ManualChronologyLab.test.tsx").read_text(encoding="utf-8")
        for num in ("61 shows three", "62 preserves unknown reader", "63 cannot infer world",
                    "64 rejects unknown scene"):
            self.assertIn(num,tests)
        self.assertNotIn('import {invoke}',ui)
        self.assertNotIn('APPROVE_CANON',ui)
    def test_20261124_069_closed_scope_never_promotes_unmounted_ui(self):
        row=next(r for r in MATRIX["rows"] if r["id"]=="M32-069")
        self.assertEqual(row["status"],"CLOSED_SCOPED")
        proof=row["m32_069_scope"]
        self.assertEqual(proof["scope"],"UNMOUNTED_FICTIONAL_THREE_ORDER_VISUAL_SEPARATION_ONLY")
        self.assertEqual(proof["reader_reveal"],"NOT_AUTHORED_READONLY")
        self.assertFalse(proof["silent_conversion"])
        self.assertTrue(proof["requalify_on_live_integration"])
        for flag in ("writer_admitted","runtime_app_mounted","operator_acceptance"):
            self.assertIs(proof[flag],False)
        self.assertIn("- [x] **M32-069**",CHECK)
        self.assertIn("- [ ] **M32-067**",CHECK)
        self.assertIn("- [ ] **M32-068**",CHECK)
        self.assertEqual(MATRIX["gate"],"IN_PROGRESS_NOT_ACCEPTED")

class M32073CompensationScopedContract(unittest.TestCase):
    def test_exact_source_and_postmain_named_cases_never_admit_runtime(self):
        row=next(r for r in MATRIX["rows"] if r["id"]=="M32-073")
        self.assertEqual(row["status"],"CLOSED_SCOPED")
        self.assertEqual(row["gate"],"SCOPED_EVIDENCE_REQUIRED")
        p=row["m32_073_scope"]
        self.assertEqual(p["scope"],"UNMOUNTED_FICTIONAL_RAM_REVERSIBLE_CORRECTION_DESIGN_ONLY")
        self.assertEqual((p["source_head_sha"],p["source_run_id"],p["source_job_id"]),("02ceec4ea52352d0bd47ca3d0d5c0c85682f85ce",45859353900,140046011093))
        self.assertEqual((p["postmain_sha"],p["postmain_run_id"],p["postmain_job_id"],p["postmain_conclusion"]),("0d893d24d3dde94c59421646b199c6b16272e933",45862982772,140058520899,"completed_success"))
        self.assertEqual((p["each_named_case_source_passes"],p["each_named_case_postmain_passes"],p["browser_suite"],p["vitest_passed"]),(2,2,"114/114",681))
        self.assertEqual(p["named_cases"],["45-corrected-anchor-never-remains-active-world-proof","113-m32073-compensate-confirmed-anchor-with-history","114-m32073-compensate-revocation-with-new-human-precedence"])
        source=(ROOT/"tools/m32_browser_interaction.cjs").read_text(encoding="utf-8")
        for name in p["named_cases"]:
            self.assertIn(name,source)
        for key in ("writer_admitted","runtime_app_mounted","operator_acceptance"):
            self.assertIs(p[key],False)
        self.assertTrue(p["new_head_ci_and_postmain_required"])
        self.assertTrue(p["requalify_on_live_integration"])
        self.assertIn("- [x] **M32-073**",CHECK)
        self.assertTrue(legacy_gate_valid(CHECK, "M32-078", MATRIX))
        self.assertEqual(MATRIX["gate"],"IN_PROGRESS_NOT_ACCEPTED")

class M32071HistoryConsultationScopedContract(unittest.TestCase):
    def test_exact_history_design_scope_never_admits_live_sources(self):
        row=next(r for r in MATRIX["rows"] if r["id"]=="M32-071")
        self.assertEqual(row["status"],"CLOSED_SCOPED")
        self.assertEqual(row["gate"],"SCOPED_EVIDENCE_REQUIRED")
        p=row["m32_071_scope"]
        self.assertEqual(p["scope"],"UNMOUNTED_FICTIONAL_RAM_HISTORY_CONSULTATION_DESIGN_ONLY")
        self.assertEqual((p["source_head_sha"],p["source_run_id"],p["source_job_id"]),("2a75c5fdaa9d2be70780f3d03cf7def614960dce",45885610978,140135439282))
        self.assertEqual((p["postmain_sha"],p["postmain_run_id"],p["postmain_job_id"],p["postmain_conclusion"]),("27fabfd9e1eda66a0605940d341104702c31c50c",45891774176,140155927816,"completed_success"))
        self.assertEqual((p["each_named_case_source_passes"],p["each_named_case_postmain_passes"],p["browser_suite"],p["vitest_passed"],p["workshop_suite_passed"]),(2,2,"114/114",687,67))
        self.assertEqual(p["named_cases"],["110-fictional-event-history-readable-after-withdrawal","111-fictional-event-history-escaped-and-universe-isolated"])
        self.assertEqual(p["universe_scope"],"ISOLATED_SCENARIO_SWITCH_REMOUNTS_NO_GLOBAL_CATALOGUE")
        source=(ROOT/"tools/m32_browser_interaction.cjs").read_text(encoding="utf-8")
        for name in p["named_cases"]:
            self.assertIn(name,source)
        vitest=(ROOT/"src/m32FictionalEventManualWorkshop.test.tsx").read_text(encoding="utf-8")
        for number in p["source_case_numbers"]:
            self.assertIn(f'it("{number} ',vitest)
        for key in ("writer_admitted","runtime_app_mounted","operator_acceptance","individual_vitest_log_attestation"):
            self.assertIs(p[key],False)
        self.assertTrue(p["new_head_ci_and_postmain_required"])
        self.assertTrue(p["requalify_on_live_integration"])
        self.assertIn("- [x] **M32-071**",CHECK)
        for key in ("M32-078","M32-081"):
            self.assertTrue(legacy_gate_valid(CHECK, key, MATRIX))
        self.assertEqual(MATRIX["gate"],"IN_PROGRESS_NOT_ACCEPTED")


class M32075ScopedAccessContract(unittest.TestCase):
    def test_scoped_evidence_never_admits_real_runtime(self):
        row=next(x for x in MATRIX["rows"] if x["id"]=="M32-075")
        proof=row["m32_075_scope"]
        self.assertEqual(row["status"],"CLOSED_SCOPED")
        self.assertIn("- [x] **M32-075**",CHECK)
        self.assertEqual(proof["scope"],"UNMOUNTED_FICTIONAL_RAM_ACCESSIBILITY_AND_LOADED_OFFLINE_DESIGN_ONLY")
        self.assertEqual((proof["source_run"],proof["source_head"],proof["source_job"]),(46123075726,"1c54ffeb8b917409462696de4ff95116b599fe63",140911580319))
        self.assertEqual((proof["postmain_run"],proof["postmain_sha"],proof["postmain_job"],proof["postmain_conclusion"]),(46125365604,"215600b328f982521d4e957b9d9551338b9e9f2b",140918658922,"completed_success"))
        self.assertEqual((proof["named_cases"],proof["occurrences_each_run"],proof["browser_suite"],proof["fictional_manifest_files"]),([10,26,27,110,111],2,"114/114",29))
        source=(ROOT/"tools/m32_browser_interaction.cjs").read_text(encoding="utf-8")
        for marker in ("M32_075_HISTORY_ACCESSIBILITY_PASS","M32_075_OFFLINE_HISTORY_KEYBOARD_PASS","M32_CI_CHROMIUM_CSP_CONNECT_BLOCK_PASS"):
            self.assertIn(marker,proof["markers"])
            self.assertIn(marker,source)
        for flag in ("writer_admitted","runtime_app_mounted","operator_acceptance","screen_reader_attested","cold_offline_start_attested","real_ollama_attested"):
            self.assertIs(proof[flag],False)
        self.assertTrue(proof["new_head_ci_and_postmain_required"])
        self.assertTrue(proof["requalify_on_live_integration"])
        self.assertTrue(legacy_gate_valid(CHECK, "M32-078", MATRIX))
        self.assertEqual(MATRIX["gate"],"IN_PROGRESS_NOT_ACCEPTED")

if __name__=="__main__":
    unittest.main()

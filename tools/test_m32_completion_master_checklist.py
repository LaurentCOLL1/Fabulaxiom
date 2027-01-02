"""No-I/O M3.2 checklist contracts: no operator data, SQLite, network or writer."""
from pathlib import Path
import hashlib
import re
import unittest
from m32_041_closure_contract import qualification_041
from m32_038_closure_contract import qualification_038
from m32_050_closure_contract import qualification, legacy_gate_valid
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

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "docs/continuity/M3_2_COMPLETION_MASTER_CHECKLIST_20261109.md"
SHORT = ROOT / "docs/continuity/RESUME_PROMPT_SHORT.md"
LONG = ROOT / "docs/continuity/RESUME_PROMPT.md"
TASK = re.compile(r"^- \[([ x])\] \*\*(M32-\d{3})\*\*", re.M)


class M32MasterChecklistContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.content = MASTER.read_text(encoding="utf-8")
        cls.tasks = list(TASK.finditer(cls.content))

    def test_01_104_distinct_tasks_in_order(self):
        self.assertEqual([m.group(2) for m in self.tasks],
                         [f"M32-{n:03d}" for n in range(1, 105)])

    def test_02_visible_numbers_match_exact_checkboxes(self):
        closed = sum(x.group(1) == "x" for x in self.tasks)
        opened = sum(x.group(1) == " " for x in self.tasks)
        self.assertEqual(closed + opened, 104)
        current = self.content.split("\n\n", 1)[0]
        self.assertRegex(current, rf"104 tâches identifiées : {closed} clôturées")
        self.assertIn(f"{opened} encore ouvertes", current)

    def test_03_checked_tasks_have_dated_scoped_qualification(self):
        for i, m in enumerate(self.tasks):
            if m.group(1) != "x":
                continue
            end = self.tasks[i + 1].start() if i + 1 < len(self.tasks) else len(self.content)
            entry = self.content[m.start():end]
            with self.subTest(task=m.group(2)):
                self.assertIn("**Preuve de clôture :**", entry)
                self.assertIn("**Acquis", entry)
                self.assertRegex(entry, r"2027-01-02" if m.group(2) == "M32-041" else r"2026-12-\d{2}" if m.group(2) in ("M32-050", "M32-007", "M32-101", "M32-066", "M32-065", "M32-063", "M32-055", "M32-057", "M32-056", "M32-062", "M32-080", "M32-082", "M32-081", "M32-059", "M32-061", "M32-053", "M32-079", "M32-060", "M32-058", "M32-083", "M32-054", "M32-086", "M32-078", "M32-092", "M32-093", "M32-064", "M32-015", "M32-019", "M32-017", "M32-014", "M32-020", "M32-016", "M32-018", "M32-013", "M32-012", "M32-011", "M32-010", "M32-084", "M32-024", "M32-029", "M32-023", "M32-028", "M32-052", "M32-021", "M32-009", "M32-022", "M32-038") else r"2026-11-\d{2}")
                self.assertRegex(entry, r"[0-9a-f]{40}")
                self.assertRegex(entry, r"#[0-9]{7,}")

    def test_04_live_safety_and_final_admission_still_unchecked(self):
        owner = qualification_windows(self.content, "M32-009")
        if owner is None:
            self.assertIn("- [ ] **M32-009**", self.content)
        else:
            self.assertTrue(owner["existing_profile_refused_before_create"])
            self.assertTrue(owner["cooperative_same_sid_only"])
            self.assertTrue(owner["writer_stop"])
            self.assertEqual(owner["sqlite_openers"], 0)
            for key in ("global_r1_proven", "live_profile_verified", "operator_identity_proven",
                        "hostile_same_sid_isolation_proven", "writer_admission",
                        "runtime_admission", "operator_acceptance"):
                self.assertIs(owner[key], False)
        for number in (31, 39, 42, 97, 103):
            self.assertIn(f"- [ ] **M32-{number:03d}**", self.content)
        sidecars = qualification_016(self.content)
        if sidecars is None:
            self.assertIn("- [ ] **M32-016**", self.content)
        else:
            self.assertIs(sidecars["writer_stop"], True)
            self.assertIs(sidecars["opaque_stock_mapping_proven"], False)
            self.assertIs(sidecars["exhaustive_lifetime_proven"], False)
        substitutions = qualification_018(self.content)
        if substitutions is not None:
            self.assertIs(substitutions["writer_stop"], True)
            self.assertIs(substitutions["unobserved_aba_excluded"], False)
            self.assertIs(substitutions["triad_integrated_into_xopen"], False)
        delegated = qualification_013(self.content)
        if delegated is not None:
            self.assertIs(delegated["writer_stop"], True)
            self.assertIs(delegated["pathname_atomicity_proven"], False)
            self.assertIs(delegated["global_r3_proven"], False)
        held_chain = qualification_011(self.content)
        if held_chain is None:
            self.assertIn("- [ ] **M32-011**", self.content)
        else:
            self.assertIs(held_chain["writer_stop"], True)
            self.assertIs(held_chain["atomic_custody_proven"], False)
            self.assertIs(held_chain["global_r2_proven"], False)
            self.assertEqual(held_chain["sqlite_openers"], 0)
        ancestors = qualification_012(self.content)
        if ancestors is not None:
            self.assertIs(ancestors["writer_stop"], True)
            self.assertIs(ancestors["atomic_custody_proven"], False)
            self.assertIs(ancestors["unobserved_aba_excluded"], False)
        limit = qualification_020(self.content)
        if limit is None:
            self.assertIn("- [ ] **M32-020**", self.content)
        else:
            self.assertIs(limit["writer_stop"], True)
            self.assertIs(limit["atomic_custody_proven"], False)
            self.assertIs(limit["exclusive_non_shm_shortcut_authorized"], False)
        for marker in ("IN_PROGRESS_NOT_ACCEPTED", "NOT_PROVEN",
                       "STOP_UNAVAILABLE", "PENDING_EXTERNAL_ATTESTATION(21/3/2)",
                       "OPEN_NOT_REMEDIATED", "PRODUCT_FIRST_PARALLEL_SAFETY"):
            self.assertIn(marker, self.content)

    def test_05_both_resumes_link_master_checklist(self):
        for doc in (SHORT, LONG):
            with self.subTest(file=doc.name):
                content = doc.read_text(encoding="utf-8")
                self.assertIn(MASTER.name, content)
                self.assertIn("main=", content)
                self.assertIn("expected_head_sha", content)
        self.assertLess(len(SHORT.read_bytes()), 3600)

    def test_06_next_validation_requires_checklist_update(self):
        for marker in ("Chaque PR matérielle", "date", "SHA",
                       "compteurs", "preuve", "104"):
            self.assertIn(marker, self.content)
        self.assertIn("M32-002", self.content)
        self.assertIn("#42751838279", self.content)
        self.assertIn("#42754285833", self.content)



# M32-004: source-only latest dated checkpoint consistency. No runtime authority.
import json
CHECKPOINT_LEADS=(
 "docs/continuity/RESUME_PROMPT.md", "docs/continuity/HANDOFF_CURRENT.md",
 "docs/continuity/HANDOFF_HISTORY.md", "docs/continuity/M3_2_GATE_DECISION_CURRENT.md",
 "docs/continuity/STATE.md", "docs/continuity/NEXT.md",
 "docs/continuity/M3_2_COMPLETION_MASTER_CHECKLIST_20261109.md",
 "docs/roadmap/ROADMAP_STATUS_CURRENT.md",
)
def guard_checkpoint(short,entry,leads,checklist):
    match=re.search(r"(?m)^main=([0-9a-f]{40})\s*;[^\n]*postmain #(\d+)",short)
    if not match: raise ValueError("STOP short malformed")
    sha,run=match.group(1),int(match.group(2))
    if entry.get("parent_main")!=sha: raise ValueError("STOP parent mismatch")
    post=[v for k,v in entry.items() if k.endswith("_postmain_run") and isinstance(v,int)]
    if post!=[run]: raise ValueError("STOP postmain mismatch")
    if entry.get("gate")!="IN_PROGRESS_NOT_ACCEPTED" or entry.get("strategy")!="PRODUCT_FIRST_PARALLEL_SAFETY":
        raise ValueError("STOP gate promotion")
    if "G3 STOP_UNAVAILABLE" not in short: raise ValueError("STOP short authority")
    rows=re.findall(r"(?m)^- \[([ x])\] \*\*(M32-\d{3})\*\*",checklist)
    if [id for _,id in rows]!=[f"M32-{i:03d}" for i in range(1,105)]:
        raise ValueError("STOP checklist IDs")
    closed=sum(s=="x" for s,_ in rows)
    if entry.get("closed")!=closed or entry.get("open")!=104-closed:
        raise ValueError("STOP counter drift")
    for path,head in leads.items():
        if sha not in head or f"#{run}" not in head:
            raise ValueError("STOP stale lead "+path)
        if not all(x in head for x in ("IN_PROGRESS_NOT_ACCEPTED","G3 STOP_UNAVAILABLE","PRODUCT_FIRST_PARALLEL_SAFETY")):
            raise ValueError("STOP authority drift "+path)

    # Literal source-only STOP gates may not be lost while advancing checkpoints.
    for path, text in (("RESUME_PROMPT_SHORT.md", short), *leads.items()):
        for marker in ("R3 partiel", "D3c conception", "live SQLite WAL-index",
                       "G3 STOP_UNAVAILABLE", "R1–R9 NOT_PROVEN"):
            if marker not in text:
                raise ValueError("STOP safety boundary drift " + path + " " + marker)
    return sha,run,closed
class M32CrossFileCoherence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.short=SHORT.read_text(encoding="utf-8")
        cls.checklist=MASTER.read_text(encoding="utf-8")
        data=json.loads((ROOT/"docs/continuity/HANDOFF_CURRENT.json").read_text(encoding="utf-8"))
        cls.key=next(iter(data));cls.entry=data[cls.key]
        cls.heads={p:(ROOT/p).read_text(encoding="utf-8").split("\n\n",1)[0]
                   for p in CHECKPOINT_LEADS}
    def test_07_eight_document_checkpoint_coherent(self):
        self.assertTrue(self.key.startswith("m32_"))
        sha,run,done=guard_checkpoint(self.short,self.entry,self.heads,self.checklist)
        self.assertRegex(sha,r"^[0-9a-f]{40}$")
        self.assertGreater(run,0)
        self.assertEqual(done+self.entry["open"],104)
    def test_08_stale_short_sha_refused(self):
        text=re.sub(r"(?m)^main=[0-9a-f]{40}","main="+"f"*40,self.short,count=1)
        with self.assertRaisesRegex(ValueError,"parent mismatch"):
            guard_checkpoint(text,self.entry,self.heads,self.checklist)
    def test_09_mismatched_postmain_run_refused(self):
        text=re.sub(r"postmain #(\d+)",lambda m:f"postmain #{int(m.group(1))+1}",self.short,count=1)
        with self.assertRaisesRegex(ValueError,"postmain mismatch"):
            guard_checkpoint(text,self.entry,self.heads,self.checklist)
    def test_10_stale_next_refused(self):
        heads=dict(self.heads);key="docs/continuity/NEXT.md"
        heads[key]=heads[key].replace(self.entry["parent_main"],"0"*40)
        with self.assertRaisesRegex(ValueError,"stale lead"):
            guard_checkpoint(self.short,self.entry,heads,self.checklist)
    def test_11_false_closure_or_gate_refused(self):
        fake={**self.entry,"closed":self.entry["closed"]+1}
        with self.assertRaisesRegex(ValueError,"counter drift"):
            guard_checkpoint(self.short,fake,self.heads,self.checklist)
        fake={**self.entry,"gate":"ACCEPTED"}
        with self.assertRaisesRegex(ValueError,"gate promotion"):
            guard_checkpoint(self.short,fake,self.heads,self.checklist)


# M32-005: reject status/date drift. These tests check source claims, never
# authenticate GitHub's live run status or accept a writer/operator gate.
from datetime import date

LIFETIME_PHASE = "M32_023_028_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED"
COMMAND_PHASE = "M32_052_068_FIXTURE_COMMANDS_091_AUDIT_HEAD_CI_REQUIRED"
READER_PHASE = "M32_052_068_EVENT_READER_091_BROWSER_GUARDS_HEAD_CI_REQUIRED"
SERVICE_PHASE = "M32_052_SCOPED_CLOSURE_091_RESOURCE_HEAD_CI_REQUIRED"
REPLY_PHASE = "M32_068_PAGE_REPLY_009_NEW_ONLY_HEAD_CI_REQUIRED"
LINEAGE_PHASE = "M32_021_022_LINEAGE_AND_SCHEMA_REFUSALS_HEAD_CI_REQUIRED"
R5_CLOSURE_PHASE = "M32_021_SCOPED_CLOSURE_068_REPLY_CORRELATION_HEAD_CI_REQUIRED"
HOSTED_PHASE = "M32_009_HOSTED_OWNER_091_STATIC_DRAIN_HEAD_CI_REQUIRED"
OWNER_PHASE = "M32_009_SCOPED_CLOSURE_091_DRAIN_OBSERVED_HEAD_CI_REQUIRED"
WIRE_PHASE = "M32_068_JSON_091_STATIC_RESOURCES_HEAD_CI_REQUIRED"
VITE_PHASE = "M32_091_VITE_NONLOCAL_HOST_REFUSAL_HEAD_CI_REQUIRED"
RAW_PHASE = "M32_068_TAURI_RAW_EVENT_FIXTURE_SYNC_554_HEAD_CI_REQUIRED"
LAB_PHASE = "M32_091_NORMAL_LAB_ROUTE_REFUSAL_AND_CI_CONNECT_NONE_HEAD_CI_REQUIRED"
ASYNC_PHASE = "M32_068_ASYNC_BINARY_EVENT_READER_SYNC_556_HEAD_CI_REQUIRED"
PANEL_PHASE = "M32_068_WORKSHOP_EVENT_PAGES_FIXTURE_HEAD_CI_REQUIRED"
BOUND_READER_PHASE = "M32_068_WORKSHOP_BOUND_READER_PARITY_HEAD_CI_REQUIRED"
IPV4_PHASE = "M32_091_VITE_EXACT_IPV4_CONFIGURATION_HEAD_CI_REQUIRED"
INTERRUPTION_PHASE = "M32_022_INTERRUPTED_JOURNAL_PREOPEN_REFUSAL_HEAD_CI_REQUIRED"
REFUSAL_CANDIDATE_PHASE = "M32_022_SCOPED_CLOSURE_CANDIDATE_HEAD_CI_REQUIRED"
SAMPLE_PHASE = "M32_068_091_SAMPLE_READER_RESET_OFFLINE_HEAD_CI_REQUIRED"
STATIC_DESCRIPTOR_PHASE = "M32_091_STATIC_DESCRIPTOR_BALANCE_HEAD_CI_REQUIRED"
STATIC_METRICS_PHASE = "M32_091_STATIC_WIN32_RESOURCE_SAMPLES_HEAD_CI_REQUIRED"
COMMAND_AUDIT_PHASE = "M32_091_P3_COMMAND_JOURNAL_OFFLINE_HEAD_CI_REQUIRED"
STATIC_REUSE_PHASE = "M32_091_STATIC_HTTP_BUFFER_REUSE_HEAD_CI_REQUIRED"
READER_GENERATION_PHASE = "M32_068_SAMPLE_READER_SESSION_GENERATION_HEAD_CI_REQUIRED"
EVIDENCE_REVIEW_PHASE = "M32_030_R1_R8_EVIDENCE_REVIEW_HEAD_CI_REQUIRED"
CLOSE_REVIEW_PHASE = "M32_025_R7_CLOSE_PROVENANCE_HEAD_CI_REQUIRED"
SAMPLE_INDEX_PHASE = "M32_068_091_BOUNDED_SAMPLE_INDEX_HEAD_CI_REQUIRED"
PANEL_CANCEL_PHASE = "M32_068_091_PANEL_READ_CANCEL_HEAD_CI_REQUIRED"
R7_REVIEW_PHASE = "M32_025_026_030_PHASE_EVIDENCE_HEAD_CI_REQUIRED"
RENDERER_PHASE = "M32_091_P3_RENDERER_SAMPLES_HEAD_CI_REQUIRED"
RELEASE_PHASE = "M32_068_091_P3_RELEASE_WAIT_HEAD_CI_REQUIRED"
HISTORY_MANUAL_PHASE = "M32_091_HISTORY_MANUAL_OFFLINE_HEAD_CI_REQUIRED"
BOUNDED_UTF8_PHASE = "M32_068_091_P3_BOUNDED_UTF8_HEAD_CI_REQUIRED"
LAST_SESSION_PHASE = "M32_025_027_030_LAST_SESSION_REVIEW_HEAD_CI_REQUIRED"
R7_TARGETS_PHASE = "M32_025_026_027_TARGETS_HEAD_CI_REQUIRED"
CONNECT_AUDIT_PHASE = "M32_091_CONNECT_AUDIT_HEAD_CI_REQUIRED"
P2B_AFTER_581_PHASE = "M32_025_P2B_RAM_CLOSE_AFTER_581_NEW_HEAD_CI_REQUIRED"
P2B_OUTCOME_PHASE = "M32_025_P2B_CLOSE_OUTCOME_NEW_HEAD_CI_REQUIRED"
P2B_COMMIT_REPLY_PHASE = "M32_025_P2B_COMMIT_REPLY_NEW_HEAD_CI_REQUIRED"
PASSIVE_READER_PHASE = "M32_025_R4_PASSIVE_READER_NEW_HEAD_CI_REQUIRED"
IDLE_CLOSE_PHASE = "M32_025_R4_EXPLICIT_IDLE_CLOSE_NEW_HEAD_CI_REQUIRED"
BUSY_SUCCESSOR_PHASE = "M32_025_D3B3_BUSY_SUCCESSOR_NEW_HEAD_CI_REQUIRED"
SESSION_EVIDENCE_PHASE = "M32_025_027_030_SESSION_EVIDENCE_NEW_HEAD_CI_REQUIRED"
ACTION_AUDIT_PHASE = "M32_068_091_ACTION_AUDIT_NEW_HEAD_CI_REQUIRED"
READER_RELEASE_PHASE = "M32_068_091_READER_RELEASE_NEW_HEAD_CI_REQUIRED"
SQLITE_SOURCE_PHASE = "M32_025_030_SQLITE_SOURCE_NEW_HEAD_CI_REQUIRED"
REFUSED_START_PHASE = "M32_025_027_030_REFUSED_START_NEW_HEAD_CI_REQUIRED"
WORKER_READY_PHASE = "M32_025_027_030_WORKER_READY_NEW_HEAD_CI_REQUIRED"
VITE_HTTP_CLOSE_PHASE = "M32_091_VITE_HTTP_CLOSE_NEW_HEAD_CI_REQUIRED"
SERVER_RESOURCES_PHASE = "M32_091_SERVER_RESOURCES_NEW_HEAD_CI_REQUIRED"
EVENT_ROW_BOUNDS_PHASE = "M32_068_091_EVENT_ROW_BOUNDS_NEW_HEAD_CI_REQUIRED"
OPEN_REVIEW_PHASE = "M32_OPEN_REVIEW_NEW_HEAD_CI_REQUIRED"
LEASE_CONFLICT_PHASE = "M32_039_LEASE_CONFLICT_NEW_HEAD_CI_REQUIRED"
OVERLAP_PHASE = "M32_039_OVERLAP_NEW_HEAD_CI_REQUIRED"
G2D_REVIEW_PHASE = "M32_041_QUALIFIED_SCOPED_DOCUMENTATION_NEW_HEAD_CI_REQUIRED"
CONSENT_PHASE = "M32_008_OPERATOR_NOTICE_REVIEW_NEW_HEAD_CI_REQUIRED"
G2D_REVIEW_PHASES = (G2D_REVIEW_PHASE, CONSENT_PHASE)
REVIEW_PHASES = (R7_REVIEW_PHASE, RENDERER_PHASE, RELEASE_PHASE, HISTORY_MANUAL_PHASE, BOUNDED_UTF8_PHASE, LAST_SESSION_PHASE, R7_TARGETS_PHASE, CONNECT_AUDIT_PHASE, P2B_AFTER_581_PHASE, P2B_OUTCOME_PHASE, P2B_COMMIT_REPLY_PHASE, PASSIVE_READER_PHASE, IDLE_CLOSE_PHASE, BUSY_SUCCESSOR_PHASE, SESSION_EVIDENCE_PHASE, ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES)
SAMPLE_INDEX_PHASES = (SAMPLE_INDEX_PHASE, PANEL_CANCEL_PHASE, *REVIEW_PHASES)
READER_GENERATION_PHASES = (READER_GENERATION_PHASE, EVIDENCE_REVIEW_PHASE, CLOSE_REVIEW_PHASE, *SAMPLE_INDEX_PHASES)
COMMAND_AUDIT_PHASES = (COMMAND_AUDIT_PHASE, STATIC_REUSE_PHASE, *READER_GENERATION_PHASES)
STATIC_PHASES = (STATIC_DESCRIPTOR_PHASE, STATIC_METRICS_PHASE, *COMMAND_AUDIT_PHASES)
SAMPLE_PHASES = (SAMPLE_PHASE, *STATIC_PHASES)
REFUSAL_CHECKED_PHASES = (REFUSAL_CANDIDATE_PHASE, *SAMPLE_PHASES)
INTERRUPTION_PHASES = (INTERRUPTION_PHASE, *REFUSAL_CHECKED_PHASES)


def refusal_status(entry):
    if entry.get("current_phase") in SAMPLE_PHASES:
        return "QUALIFIED_SCOPED"
    if entry.get("current_phase") == REFUSAL_CANDIDATE_PHASE:
        return "SCOPED_CLOSURE_CANDIDATE"
    return "OPEN_NOT_ACCEPTED"


IPV4_PHASES = (IPV4_PHASE, *INTERRUPTION_PHASES)
BOUND_READER_PHASES = (BOUND_READER_PHASE, *IPV4_PHASES)
PANEL_PHASES = (PANEL_PHASE, *BOUND_READER_PHASES)
ASYNC_PHASES = (ASYNC_PHASE, *PANEL_PHASES)
LAB_PHASES = (LAB_PHASE, *ASYNC_PHASES)
RAW_PHASES = (RAW_PHASE, *LAB_PHASES)
QUALIFIED_OWNER_PHASES = (VITE_PHASE, *RAW_PHASES)
WIRE_PHASES = (WIRE_PHASE, *QUALIFIED_OWNER_PHASES)
OWNER_PHASES = (OWNER_PHASE, *WIRE_PHASES)
HOSTED_PHASES = (HOSTED_PHASE, *OWNER_PHASES)
R5_CLOSURE_PHASES = (R5_CLOSURE_PHASE, *HOSTED_PHASES)
LINEAGE_PHASES = (LINEAGE_PHASE, *R5_CLOSURE_PHASES)
REPLY_PHASES = (REPLY_PHASE, *LINEAGE_PHASES)


def guard_r5_refusal(entry, checklist):
    # Only the disposable refusal scope may be qualified. R5 remains open.
    claim_phase = entry.get("current_phase") in (
        "M32_010_R1_FIXTURE_CLAIM_REFUSAL_HEAD_CI_REQUIRED",
        *REPLY_PHASES, SERVICE_PHASE, READER_PHASE, COMMAND_PHASE, LIFETIME_PHASE, "M32_024_029_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED", "M32_010_084_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED",
    )
    ram_status = "COMPLETED_SUCCESS_EXACT_MAIN" if claim_phase else "PENDING_UNQUALIFIED"
    candidate = entry.get("m32_022_candidate")
    expected = {
        "scope": "R5_RAM_AND_INERT_SIDECAR_REFUSAL_WITHOUT_REPAIR_ONLY",
        "ram_blob": "994c9bd9d3a2b40fef0030519499d06cb6cbe46a",
        "windows_blob": "a362ca34ffd906a4ac7fc2add780d001437f6483",
        "ram_cases": ["toy_08_unexpected_attached_ram_schema_stops","toy_09_missing_version_row_stops"],
        "windows_case": "m32_p1_r2_pinned_chain_refuses_unexpected_sidecar_without_editing_it",
        "local_sql_only": {"refused": 5, "observed_state_changes": 0},
        "local_rust": "NOT_RUN", "new_standalone_tests": 0, "new_sqlite_openers": 0,
        "hot_journal_proven": False, "live_wal_proven": False, "recovery_executed": False,
        "global_r5_proven": False, "runtime_admission": False,
        "writer_admission": False, "operator_acceptance": False,
    }
    next_task = "- [x] **M32-023**" if entry.get("current_phase") in (LIFETIME_PHASE, COMMAND_PHASE, READER_PHASE, SERVICE_PHASE, *REPLY_PHASES) else "- [ ] **M32-023**"
    preparing = entry.get("current_phase") in REFUSAL_CHECKED_PHASES
    mark = "x" if preparing else " "
    block = checklist.partition(f"- [{mark}] **M32-022**")[2].partition(next_task)[0]
    if (entry.get("m32_011_qualified_postmain") != {"sha":"7bac34fefbd86bc2a6f9343429f91920ed71ebf9","run":51340041954,"job":158608682151,"status":"COMPLETED_SUCCESS_EXACT_MAIN","journal":8008903445}
            or entry.get("m32_021_source_ci") != {"head":"57dc6139e4e8f714d8a21b91e212147bed9451ce","run":51340874622,"job":158611510765,"step":85,"named_case_passed":True,"postmain_at_checkpoint":ram_status}
            or entry.get("m32_022_status") != refusal_status(entry)
            or json.dumps(candidate, sort_keys=True) != json.dumps(expected, sort_keys=True)
            or not all(token in block for token in (
                expected["scope"], expected["ram_blob"], expected["windows_blob"],
                *expected["ram_cases"], expected["windows_case"], "Aucune récupération",
                "Journal chaud réel et WAL actif NON PROVEN/STOP", "Writer STOP"))):
        raise ValueError("STOP M32-022 refusal evidence drift")
    if claim_phase:
        return guard_r1_claim(entry, checklist)
    parent = (539, "30f0b890dfd02871cb51382a2ab95144265f8e54", 51438525417, None, 158611510765, 8008925099)
    source = ("57dc6139e4e8f714d8a21b91e212147bed9451ce", 51340874622)
    markers = (expected["scope"], expected["ram_blob"], expected["windows_blob"],
               "M32-021 ouverte", "M32-022 ouverte", "M32-011 QUALIFIED_SCOPED",
               "#8008903445", "#8008925099", "#158611510765", "#158608682151",
               "PENDING_UNQUALIFIED", "NON PROVEN/STOP", "Aucune récupération")
    return parent, source, markers


def guard_r1_claim(entry, checklist):
    # The descriptors are invented, while the name collision uses a real test mutex.
    expected = {
        "scope": "R1_WINDOWS_FIXTURE_OWNER_DACL_AND_SESSION_REFUSALS_ONLY",
        "blob": "e6e690e19a8031b701195510d25674f20a83ad24",
        "test": "m32_p1_prefix_unclaimed_or_destroyed_mutex_never_attests_previous_owner",
        "refusals": ["unclaimed", "foreign_profile", "foreign_owner", "foreign_trustee",
                     "inherited_ace", "inheritable_ace", "session_name_collision"],
        "descriptor_source": "INVENTED_SDDL_IN_MEMORY", "mutex": "DISPOSABLE_LOCAL_WIN32",
        "local_rust": "NOT_RUN", "new_standalone_tests": 0, "sqlite_openers": 0,
        "acl_applied": False, "live_owner_verified": False, "global_r1_proven": False,
        "runtime_admission": False, "writer_admission": False, "operator_acceptance": False,
    }
    lifetime = entry.get("current_phase") in (LIFETIME_PHASE, COMMAND_PHASE, READER_PHASE, SERVICE_PHASE, *REPLY_PHASES)
    batch = lifetime or entry.get("current_phase") == "M32_024_029_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED"
    paired = batch or entry.get("current_phase") == "M32_010_084_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED"
    status = "SCOPED_CLOSURE_CANDIDATE" if paired else "OPEN_NOT_ACCEPTED"
    if batch:
        status = "QUALIFIED_SCOPED" if lifetime else "MERGED_PENDING_POSTMAIN"
    prior = "COMPLETED_SUCCESS_EXACT_MAIN" if paired else "PENDING_UNQUALIFIED"
    block = checklist.partition("- [x] **M32-010**" if paired else "- [ ] **M32-010**")[2].partition("- [x] **M32-011**")[0]
    if (entry.get("m32_021_postmain_observation") != {"sha":"30f0b890dfd02871cb51382a2ab95144265f8e54","run":51438525417,"job":158949528001,"step":85,"status":"COMPLETED_SUCCESS_EXACT_MAIN","journal":8012578279}
            or entry.get("m32_022_source_ci") != {"head":"cc30abba2cbe5b5b11a8541be9c5d4cb3aec1e21","run":51439237650,"job":158951963154,"steps":[55,85],"named_cases_passed":3,"postmain_at_checkpoint":prior}
            or entry.get("m32_010_status") != status
            or json.dumps(entry.get("m32_010_candidate"), sort_keys=True) != json.dumps(expected, sort_keys=True)
            or ("- [x] **M32-009**" if entry.get("current_phase") in OWNER_PHASES
                else "- [ ] **M32-009**") not in checklist
            or not all(token in block for token in (
                expected["scope"], expected["blob"], expected["test"], "Descripteurs non appliqués",
                "Aucune ouverture SQLite", "Writer STOP"))):
        raise ValueError("STOP M32-010 Windows fixture promotion")
    if paired:
        owner = qualification_windows(checklist, "M32-010")
        negative = qualification_windows(checklist, "M32-084")
        if (owner is None or negative is None
                or entry.get("m32_010_windows_qualification") != owner
                or entry.get("m32_084_windows_qualification") != negative
                or entry.get("m32_084_status") != status
                or entry.get("m32_022_postmain_observation") != {"sha":"6e4e316b4e1f2e084f38b8756ea5052e6247b658","run":51461321883,"job":159027133227,"steps":[55,85],"status":"COMPLETED_SUCCESS_EXACT_MAIN","journal":8022183094}):
            raise ValueError("STOP M32-010/084 independent Windows evidence")
        if batch:
            return guard_bounded_refusals(entry, checklist)
        parent = (541, "201a138f090e716b69e18c131a068e10725a31cd", 51519073177, None, 159029769552, 8022201595)
        source = ("11256b731f1b717310d0e5b0259767f64d98d3ea", 51462103879)
        markers = (owner["scope"], negative["scope"], expected["blob"],
                   "M32-010 SCOPED_CLOSURE_CANDIDATE", "M32-084 SCOPED_CLOSURE_CANDIDATE",
                   "M32-021 ouverte", "M32-022 ouverte", "M32-011 QUALIFIED_SCOPED",
                   "#8022183094", "#8022201595", "#159029769552", "#159027133227",
                   "PENDING_UNQUALIFIED", "NON PROVEN/STOP", "Aucune récupération")
        return parent, source, markers
    parent = (540, "6e4e316b4e1f2e084f38b8756ea5052e6247b658", 51461321883, None, 158951963154, 8012594056)
    source = ("cc30abba2cbe5b5b11a8541be9c5d4cb3aec1e21", 51439237650)
    markers = (expected["scope"], expected["blob"], expected["test"], "M32-010 ouverte",
               "M32-021 ouverte", "M32-022 ouverte", "M32-011 QUALIFIED_SCOPED",
               "#8012578279", "#8012594056", "#158951963154", "#158949528001",
               "PENDING_UNQUALIFIED", "NON PROVEN/STOP", "Aucune récupération")
    return parent, source, markers


def guard_bounded_refusals(entry, checklist):
    if entry.get("m32_010_postmain_observation") != {
            "sha": "201a138f090e716b69e18c131a068e10725a31cd", "run": 51519073177,
            "job": 159218292194, "steps": [55, 85], "status": "COMPLETED_SUCCESS_EXACT_MAIN",
            "journal": 8025088016}:
        raise ValueError("STOP M32-010 fixture observation")
    parent = (542, "38ce3074e95915ddaa10e7a9aeacfe3ce7093c74", 51536710402, None, 159220722534, 8025102988)
    source = ("fcd5bb8808f4b1326cb4ce002cb8e2b01427dccc", 51519816430)
    markers = ("M32-010 MERGED_PENDING_POSTMAIN", "M32-084 MERGED_PENDING_POSTMAIN",
               "M32-021 ouverte", "M32-022 ouverte", "M32-011 QUALIFIED_SCOPED",
               "#8025088016", "#8025102988", "#159220722534", "#159218292194",
               "PENDING_UNQUALIFIED", "NON PROVEN/STOP", "Aucune récupération")
    lifetime = entry.get("current_phase") in (LIFETIME_PHASE, COMMAND_PHASE, READER_PHASE, SERVICE_PHASE, *REPLY_PHASES)
    status = "MERGED_PENDING_POSTMAIN" if lifetime else "SCOPED_CLOSURE_CANDIDATE"
    if entry.get("current_phase") in (COMMAND_PHASE, READER_PHASE, SERVICE_PHASE, *REPLY_PHASES):
        status = "QUALIFIED_SCOPED"
    for task in ("M32-024", "M32-029"):
        prefix = task.lower().replace("-", "_")
        proof = qualification_refusals(checklist, task)
        if (proof is None or entry.get(prefix + "_status") != status
                or entry.get(prefix + "_refusal_qualification") != proof):
            raise ValueError(f"STOP {task} limited refusal evidence")
        markers += (proof["scope"], task + " " + status)
    if lifetime:
        return guard_lifetime(entry, checklist)
    return parent, source, markers


def guard_lifetime(entry, checklist):
    if entry.get("m32_010_084_qualified_postmain") != {
            "sha": "38ce3074e95915ddaa10e7a9aeacfe3ce7093c74", "run": 51536710402,
            "job": 159275621150, "steps": [55, 85], "status": "COMPLETED_SUCCESS_EXACT_MAIN",
            "journal": 8031006180}:
        raise ValueError("STOP M32-010/084 postmain drift")
    observation = entry.get("m32_025_refusal_observation", {})
    block = checklist.partition("- [ ] **M32-025**")[2].partition("- [ ] **M32-026**")[0]
    refused = (
        "m32_d3b_busy_close_does_not_attest_restart_even_after_final_close",
        "m32_d3b_committed_wal_abandoned_mutex_refuses_unattested_reopen",
        "m32_d3b_pending_wal_vanished_mutex_still_refuses_unattested_reopen",
    )
    cases = observation.get("cases", [])
    if (entry.get("m32_025_status") != "OPEN_NOT_ACCEPTED"
            or tuple(c["name"].split("::")[-1] for c in cases) != refused
            or any(name not in block for name in refused)
            or any(c["step"] != 55 or c["path"] != "src-tauri/src/m32_sqlite_vfs_preopen_tests.rs"
                   or c["blob"] != "0447dfe43f40a7ce3da1eb0ff6e206e154fc86a5" for c in cases)
            or observation.get("durable_provenance_proven") is not False
            or observation.get("recovery_authorized") is not False
            or observation.get("run") != 51536710402 or observation.get("confirmed_run") != 51537761753
            or not all(token in block for token in ("OPEN_NOT_ACCEPTED", "RecoveryRequiredNotAuthorized",
                                                     "Aucune récupération", "provenance durable"))):
        raise ValueError("STOP M32-025 restart admission")
    parent = (543, "b0de431f9a908067ebb99e3977fc2e3c56e112a5", 51573329938, None, 159279056221, 8031018753)
    source = ("234f13d939021ca28239a2fdb3ec188b2bd1bb7b", 51537761753)
    markers = ("M32-024 MERGED_PENDING_POSTMAIN", "M32-029 MERGED_PENDING_POSTMAIN",
               "M32-010 QUALIFIED_SCOPED", "M32-084 QUALIFIED_SCOPED", "M32-011 QUALIFIED_SCOPED",
               "M32-021 ouverte", "M32-022 ouverte", "M32-025 ouverte",
               "#8031006180", "#8031018753", "#159279056221", "#159275621150",
               "PENDING_UNQUALIFIED", "NON PROVEN/STOP", "Aucune récupération")
    commands = entry.get("current_phase") in (COMMAND_PHASE, READER_PHASE, SERVICE_PHASE, *REPLY_PHASES)
    status = "MERGED_PENDING_POSTMAIN" if commands else "SCOPED_CLOSURE_CANDIDATE"
    if entry.get("current_phase") in (READER_PHASE, SERVICE_PHASE, *REPLY_PHASES):
        status = "QUALIFIED_SCOPED"
    for task in ("M32-023", "M32-028"):
        prefix = task.lower().replace("-", "_")
        proof = qualification_lifetime(checklist, task)
        if (proof is None or entry.get(prefix + "_status") != status
                or entry.get(prefix + "_lifetime_qualification") != proof):
            raise ValueError(f"STOP {task} limited lifetime evidence")
        markers += (proof["scope"], task + " " + status)
    if commands:
        return guard_fixture_commands(entry, checklist)
    return parent, source, markers


def guard_fixture_commands(entry, checklist):
    if entry.get("m32_024_029_qualified_postmain") != {
            "sha": "b0de431f9a908067ebb99e3977fc2e3c56e112a5", "run": 51573329938,
            "job": 159397126458, "steps": [55, 85], "status": "COMPLETED_SUCCESS_EXACT_MAIN",
            "journal": 8031524933}:
        raise ValueError("STOP M32-024/029 postmain drift")
    candidate = {
        "scope": "P2B_EVENT_PAGE_AND_P3A_PLAIN_DATA_ONLY",
        "actor": "b80fedad9f2639438673c086d5391d460027055b",
        "service": "d1635eaf0b197bf2635c65c3ddb9725eb42b7083",
        "contract": "9d49581ba0c12987c8f4fa92987620b5d22fb65e",
        "test": "c93ff158136fd1cea55dc61cd7aea6516b78c974",
        "page_max": 32, "field_max": 160,
        "case_rust": "p2b_two_clients_serialize_v7_fixture_without_total_order",
        "case_ts": "06 refuses other universes, real-looking profile and malformed origin",
        "new_standalone_tests": 0, "ipc_added": False,
        "runtime_admission": False, "writer_admission": False,
    }
    audit = {
        "runs": [51573329938, 51574160271], "jobs": [159397126458, 159399900612],
        "steps": [70, 72], "findings": ["M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT"],
        "wildcard_host_risk": True, "strict_devcsp_inert_only": True, "launch_authorized": False,
        "runtime_stability_proven": False, "narrative_trace_safety_proven": False,
    }
    for key, expected in (("m32_052_068_candidate", candidate), ("m32_091_source_observation", audit)):
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(expected, sort_keys=True):
            raise ValueError("STOP fixture command or audit drift " + key)
    for task, tokens in (
            ("052", (candidate["scope"], candidate["actor"], candidate["service"], candidate["case_rust"])),
            ("068", (candidate["contract"], candidate["test"], candidate["case_ts"], "aucun IPC writer")),
            ("091", (*audit["findings"], "#51573329938", "#51574160271", "Aucun lancement"))):
        closing = task == "052" and entry.get("current_phase") in (SERVICE_PHASE, *REPLY_PHASES)
        mark = "x" if closing else " "
        block = checklist.partition(f"- [{mark}] **M32-{task}**")[2].partition("\n- [")[0]
        status = "SCOPED_CLOSURE_CANDIDATE" if closing else "OPEN_NOT_ACCEPTED"
        if closing and entry.get("current_phase") in REPLY_PHASES:
            status = "QUALIFIED_SCOPED" if entry["current_phase"] in LINEAGE_PHASES else "MERGED_PENDING_POSTMAIN"
        if (entry.get(f"m32_{task}_status") != status
                or not all(token in block for token in (*tokens, "OPEN_NOT_ACCEPTED"))):
            raise ValueError("STOP M32-" + task + " premature admission")
    if entry.get("current_phase") in (READER_PHASE, SERVICE_PHASE, *REPLY_PHASES):
        return guard_event_reader(entry, checklist)
    parent = (544, "44359ae7be3157a0722b514e02b786c1956e468c", 51576568820, None, 159399900612, 8031536658)
    source = ("9e3cf169adbd08d597ad2567ed04662311a5bcb8", 51574160271)
    markers = ("M32-023 MERGED_PENDING_POSTMAIN", "M32-028 MERGED_PENDING_POSTMAIN",
               "M32-024 QUALIFIED_SCOPED", "M32-029 QUALIFIED_SCOPED", "M32-025 ouverte",
               "M32-052 ouverte", "M32-068 ouverte", "M32-091 ouverte", candidate["scope"],
               *audit["findings"], "#8031524933", "#8031536658", "#159399900612", "#159397126458",
               "PENDING_UNQUALIFIED", "NON PROVEN/STOP", "Aucune récupération")
    return parent, source, markers


def guard_event_reader(entry, checklist):
    qualified = {
        "sha": "44359ae7be3157a0722b514e02b786c1956e468c", "run": 51576568820,
        "job": 159407919557, "steps": [55, 85], "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8032478623,
    }
    source = ("d62fc70038576fca04b903447128193000c596fd", 51577600457)
    prior = {
        "head": source[0], "run": source[1], "job": 159411386935,
        "rust_step": 55, "rust_named_case_passed": True, "frontend_step": 35,
        "p3a_suite_passed": 11, "individual_ts_title_logged": False,
        "postmain_at_checkpoint": "PENDING_UNQUALIFIED",
    }
    reader = {
        "scope": "P2B_P3B_BOUND_EVENT_PAGE_FIXTURE_ONLY",
        "actor": "7879dd3b8476e9d441077dcea9bd412d95044422",
        "contract": "f813ac84b5c9d3c39a0bb1ae45f0b4dae720cfd0",
        "typescript": "4636caeab222f4395e8fd7dec4f03464ee5178b4",
        "fixture": "27ec46ad143a2704ab4216589344588b4f717634",
        "accepted_examples": 2, "refused_examples": 11, "new_standalone_tests": 0,
        "ipc_added": False, "runtime_admission": False, "writer_admission": False,
    }
    browser = {
        "scope": "ISOLATED_CI_BROWSER_DIAGNOSTICS_AND_SHUTDOWN_ONLY",
        "driver": "d042d29fc079a3d781e6adc9f574628470d20070",
        "child_close_wait_ms": 5000, "expected_cases_per_mode": 119,
        "real_launch_authorized": False, "runtime_stability_proven": False,
        "shared_vite_root_resolved": False,
    }
    for key, expected in (("m32_023_028_qualified_postmain", qualified),
                          ("m32_052_068_source_ci", prior), ("m32_event_reader_candidate", reader),
                          ("m32_091_browser_candidate", browser)):
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(expected, sort_keys=True):
            raise ValueError("STOP event reader or browser evidence drift " + key)
    for task, tokens in (
            ("052", (reader["scope"], reader["actor"], reader["fixture"],
                     "p3b_shared_golden_rust_actor_preserves_exact_historical_provenance")),
            ("068", (reader["contract"], reader["typescript"], reader["fixture"], "aucun IPC writer")),
            ("091", (browser["scope"], browser["driver"], "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS"))):
        closing = task == "052" and entry.get("current_phase") in (SERVICE_PHASE, *REPLY_PHASES)
        mark = "x" if closing else " "
        block = checklist.partition(f"- [{mark}] **M32-{task}**")[2].partition("\n- [")[0]
        if not all(token in block for token in (*tokens, "#51577600457", "OPEN_NOT_ACCEPTED")):
            raise ValueError("STOP candidate drift M32-" + task)
    if entry.get("current_phase") in (SERVICE_PHASE, *REPLY_PHASES):
        return guard_scoped_service(entry, checklist)
    parent = (545, "0fbd50026d5c3d42a89e7d043d09955b8dafe4d3", 51582481983, None, 159411386935, 8032492351)
    markers = ("M32-023 QUALIFIED_SCOPED", "M32-028 QUALIFIED_SCOPED", "M32-025 ouverte",
               "M32-052 ouverte", "M32-068 ouverte", "M32-091 ouverte", reader["scope"], browser["scope"],
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#8032478623", "#8032492351", "#159411386935", "#159407919557",
               "PENDING_UNQUALIFIED", "NON PROVEN/STOP", "Aucune récupération")
    return parent, source, markers


def guard_scoped_service(entry, checklist):
    proof = qualification_052(checklist)
    if (proof is None or entry.get("m32_052_typed_service_qualification") != proof
            or entry.get("m32_052_068_postmain_observation") != {
                "sha": proof["sha"], "run": proof["run"], "job": proof["job"], "steps": [35, 55],
                "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": proof["journal_comment"]}
            or entry.get("m32_091_resource_candidate") != {
                "scope": "CI_PINNED_INPUT_ONLY", "max_files": 256, "max_bytes": 67108864,
                "new_standalone_tests": 0, "launch_authorized": False, "runtime_stability_proven": False}):
        raise ValueError("STOP M32-052 service or M32-091 fixture scope drift")
    if entry.get("current_phase") in REPLY_PHASES:
        return guard_bound_reply(entry, checklist)
    parent = (546, "554470f62ac9811cc8c2c76c85bea62c40a12cb8", 51606905338, None, 159431374262, 8036582145)
    source = ("1b1e6acac8de6982c5eb7110dbb659fd8c5f86a5", 51583581274)
    markers = ("M32-023 QUALIFIED_SCOPED", "M32-028 QUALIFIED_SCOPED", "M32-025 ouverte",
               "M32-052 SCOPED_CLOSURE_CANDIDATE", "M32-068 ouverte", "M32-091 ouverte",
               proof["scope"], "CI_PINNED_INPUT_ONLY", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#8036567663", "#8036582145", "#159431374262", "#159427713300",
               "PENDING_UNQUALIFIED", "NON PROVEN/STOP", "Aucune récupération")
    return parent, source, markers


def guard_bound_reply(entry, checklist):
    expected = json.loads(r'''{
    "m32_546_postmain_observation": {
        "sha": "554470f62ac9811cc8c2c76c85bea62c40a12cb8",
        "run": 51606905338,
        "job": 159509190902,
        "steps": [
            35,
            44,
            55,
            85
        ],
        "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8046822954
    },
    "m32_547_source_observation": {
        "head": "93f1de5f803147c3c356116188b53af09c24de8b",
        "run": 51608099332,
        "job": 159513211956,
        "steps": [
            35,
            41,
            44,
            55,
            85
        ],
        "named_oversize_case": "08 empty or unexpected asset type is refused before listening",
        "chromium_per_mode": 119,
        "resource_stability_proven": false,
        "postmain_at_checkpoint": "PENDING_UNQUALIFIED"
    },
    "m32_068_reply_candidate": {
        "scope": "P3B_BOUND_EVENT_REPLY_FIXTURE_ONLY",
        "actor": "c8c0b303e41233fe3a30f6958b69e33e873e6e05",
        "service": "29ab043dc24628cfd9cfb56dbed9332050422385",
        "contract": "e51fae5719dee6be80d3b70177df6a3646daa051",
        "test": "eaa18cf7df2d235aa22532e38d1ec859e604953e",
        "fixture": "1e614a050f319cbe79dd22d5487282c8252c5670",
        "pages": 2,
        "page_max": 32,
        "field_max_utf16": 160,
        "new_standalone_tests": 0,
        "ipc_added": false,
        "runtime_admission": false,
        "writer_admission": false
    },
    "m32_009_profile_candidate": {
        "scope": "R1_NEW_ONLY_COOPERATIVE_FIXTURE_ONLY",
        "blob": "d7f9d0e46c502845b8773908f630a44d8321824e",
        "test": "m32_p1_prefix_fresh_claim_fileid_still_stops_before_sqlite",
        "invented_principal": true,
        "real_token_verified": false,
        "existing_profile_allowed": false,
        "acl_applied": false,
        "global_r1_proven": false,
        "sqlite_openers": 0,
        "new_standalone_tests": 0,
        "writer_admission": false
    }
}''')
    for key, value in expected.items():
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError("STOP M32-068 or M32-009 evidence drift " + key)
    owner = expected["m32_009_profile_candidate"]
    reply = expected["m32_068_reply_candidate"]
    for task, tokens in (
            ("009", (owner["scope"], owner["blob"], owner["test"], "EXISTING_PROFILE",
                     "R2AncestorsNotPinned", "Writer STOP")),
            ("068", (reply["scope"], reply["actor"], reply["service"], reply["fixture"],
                     reply["contract"], reply["test"], "aucune liaison Tauri")),
            ("091", ("#51608099332", "64 Mio + 1 octet", "Aucun lancement Tauri"))):
        candidate = task == "009" and entry.get("current_phase") in OWNER_PHASES
        mark = "x" if candidate else " "
        status = "SCOPED_CLOSURE_CANDIDATE" if candidate else "OPEN_NOT_ACCEPTED"
        if candidate and entry.get("current_phase") in WIRE_PHASES:
            status = "QUALIFIED_SCOPED" if entry["current_phase"] in QUALIFIED_OWNER_PHASES else "MERGED_PENDING_POSTMAIN"
        block = checklist.partition(f"- [{mark}] **M32-{task}**")[2].partition("\n- [")[0]
        if (entry.get(f"m32_{task}_status") != status
                or not all(token in block for token in (*tokens, "OPEN_NOT_ACCEPTED"))):
            raise ValueError("STOP premature admission M32-" + task)
    if entry.get("current_phase") in LINEAGE_PHASES:
        return guard_lineage_candidate(entry, checklist)
    parent = (547, "184766755aa6cad5955f4cf56d639fb5acb7f712", 51669945293, None, 159513211956, 8046836863)
    source = ("93f1de5f803147c3c356116188b53af09c24de8b", 51608099332)
    markers = ("M32-052 MERGED_PENDING_POSTMAIN", "M32-009 ouverte", "M32-068 ouverte",
               "M32-091 ouverte", reply["scope"], owner["scope"], "M32-025 ouverte",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#8046822954", "#8046836863", "#159513211956", "#159509190902",
               "PENDING_UNQUALIFIED", "NON PROVEN/STOP", "Aucune récupération")
    return parent, source, markers


def guard_lineage_candidate(entry, checklist):
    expected = json.loads(r'''{
    "m32_052_qualified_postmain": {
        "sha": "184766755aa6cad5955f4cf56d639fb5acb7f712",
        "run": 51669945293,
        "job": 159719552972,
        "steps": [
            35,
            41,
            44,
            55,
            85
        ],
        "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8063300188
    },
    "m32_009_068_source_observation": {
        "head": "cab1ae715a3be5393c092959582afc4c16e6a5e3",
        "run": 51670740384,
        "job": 159722203260,
        "steps": [
            35,
            55
        ],
        "named_rust_cases": [
            "m32_p1_prefix_fresh_claim_fileid_still_stops_before_sqlite",
            "p3b_shared_golden_rust_actor_preserves_exact_historical_provenance"
        ],
        "p3b_ts_suite_passed": 4,
        "individual_ts_title_logged": false,
        "production_identity_proven": false,
        "tauri_linked": false,
        "postmain_at_checkpoint": "PENDING_UNQUALIFIED"
    },
    "m32_021_022_lineage_candidate": {
        "scope": "R5_SYNTHETIC_LINEAGE_SCHEMA_AND_SIDECAR_IDENTITY_ONLY",
        "ram_blob": "18a15e4f79fdde9f0ffe4243dd5b885e003ddf1c",
        "windows_blob": "3bbef36be5ba9695005523a7722690ec5f8a8bde",
        "fictional_versions": [
            3,
            6,
            7
        ],
        "ordinary_reader_versions": [
            6,
            7
        ],
        "local_sql_only": {
            "controls": 3,
            "refused_despite_integrity_ok": 39,
            "observed_state_changes": 0
        },
        "local_rust": "NOT_RUN",
        "new_standalone_tests": 0,
        "real_history_authenticated": false,
        "hot_journal_proven": false,
        "live_wal_proven": false,
        "recovery_executed": false,
        "global_r5_proven": false,
        "runtime_admission": false,
        "writer_admission": false,
        "operator_acceptance": false
    }
}''')
    for key, value in expected.items():
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError("STOP M32-052 postmain or R5 evidence drift " + key)
    candidate = expected["m32_021_022_lineage_candidate"]
    for task, tokens in (
            ("021", ("39 refus", "trois témoins conformes", "3, 6 et 7", "Rust NOT_RUN")),
            ("022", (candidate["windows_blob"], "FileId", "vue TEMP", "Aucune récupération",
                     "Journal chaud réel et WAL actif NON PROVEN/STOP"))):
        closing = ((task == "021" and entry.get("current_phase") in R5_CLOSURE_PHASES)
                   or (task == "022" and entry.get("current_phase") in REFUSAL_CHECKED_PHASES))
        mark = "x" if closing else " "
        status = refusal_status(entry) if task == "022" else ("SCOPED_CLOSURE_CANDIDATE" if closing else "OPEN_NOT_ACCEPTED")
        if task == "021" and closing and entry.get("current_phase") in HOSTED_PHASES:
            status = "QUALIFIED_SCOPED"
        block = checklist.partition(f"- [{mark}] **M32-{task}**")[2].partition("\n- [")[0]
        if (entry.get(f"m32_{task}_status") != status
                or not all(token in block for token in (*tokens, candidate["scope"],
                    candidate["ram_blob"], "OPEN_NOT_ACCEPTED", "Writer STOP"))):
            raise ValueError("STOP R5 fixture promotion M32-" + task)
    if entry.get("current_phase") in R5_CLOSURE_PHASES:
        return guard_r5_closure(entry, checklist)
    parent = (548, "34e400a1d3d0a6ad7ae27139742712fbdeab1005", 51769285973, None, 159722203260, 8063314988)
    source = ("cab1ae715a3be5393c092959582afc4c16e6a5e3", 51670740384)
    markers = ("M32-052 QUALIFIED_SCOPED", "M32-009 ouverte", "M32-068 ouverte",
               "M32-021 ouverte", "M32-022 ouverte", "M32-025 ouverte", "M32-091 ouverte",
               candidate["scope"], "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT",
               "Aucun lancement Tauri", "#8063300188", "#8063314988", "#159722203260",
               "#159719552972", "PENDING_UNQUALIFIED", "NON PROVEN/STOP", "Aucune récupération")
    return parent, source, markers


def guard_r5_closure(entry, checklist):
    proof = qualification_windows(checklist, "M32-021")
    if proof is None or entry.get("m32_021_windows_qualification") != proof:
        raise ValueError("STOP M32-021 missing Windows evidence")
    expected = json.loads(r'''{
    "m32_548_postmain_observation": {
        "sha": "34e400a1d3d0a6ad7ae27139742712fbdeab1005",
        "run": 51769285973,
        "job": 160042527578,
        "steps": [
            35,
            44,
            55,
            85
        ],
        "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8066913844
    },
    "m32_022_source_observation": {
        "head": "76abaa4b8396143533c4832ec3a920ab0894676b",
        "run": 51770012505,
        "job": 160044852879,
        "steps": [
            55,
            85
        ],
        "named_cases": [
            "m32_p1_r2_pinned_chain_refuses_unexpected_sidecar_without_editing_it",
            "toy_08_unexpected_attached_ram_schema_stops",
            "toy_09_missing_version_row_stops"
        ],
        "inert_sidecars_only": true,
        "hot_journal_proven": false,
        "live_wal_proven": false,
        "recovery_executed": false,
        "postmain_at_checkpoint": "PENDING_UNQUALIFIED"
    },
    "m32_068_correlation_candidate": {
        "scope": "P3B_SAME_QUERY_STALE_DELIVERY_REFUSAL_FIXTURE_ONLY",
        "actor": "6d8710245be40d0a45733deb1106a9c3953fc9c2",
        "contract": "31c6378f60ada32a09805215c3dd7b275fd00e18",
        "test": "9c5f857cebd73ece2cf42ac51349fcc1a6f1330a",
        "fixture": "7561b31d6f2854e4e37894644e0b23513b7d08ba",
        "request_id_max": 9007199254740991,
        "request_id_grants_authority": false,
        "new_standalone_tests": 0,
        "ipc_added": false,
        "runtime_admission": false,
        "writer_admission": false
    }
}''')
    for key, value in expected.items():
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError("STOP M32-022/068 evidence drift " + key)
    reply = expected["m32_068_correlation_candidate"]
    for task, tokens in (
            ("022", (*expected["m32_022_source_observation"]["named_cases"],
                     "#51770012505", "#160044852879", "Aucune récupération")),
            ("068", (reply["scope"], reply["actor"], reply["fixture"], reply["contract"],
                     reply["test"], "9007199254740991", "Aucune liaison Tauri"))):
        closing = task == "022" and entry.get("current_phase") in REFUSAL_CHECKED_PHASES
        mark = "x" if closing else " "
        status = refusal_status(entry) if task == "022" else ("SCOPED_CLOSURE_CANDIDATE" if closing else "OPEN_NOT_ACCEPTED")
        block = checklist.partition(f"- [{mark}] **M32-{task}**")[2].partition("\n- [")[0]
        if (entry.get(f"m32_{task}_status") != status
                or not all(token in block for token in tokens)):
            raise ValueError("STOP premature admission M32-" + task)
    if entry.get("current_phase") in HOSTED_PHASES:
        return guard_hosted(entry, checklist)
    parent = (549, "09c8e43b235cfe0ecba3a859281fa13535e1323c", 51788913271, None, proof["job"], proof["journal_comment"])
    source = (proof["sha"], proof["run"])
    markers = ("M32-052 QUALIFIED_SCOPED", "M32-009 ouverte", "M32-068 ouverte",
               "M32-021 SCOPED_CLOSURE_CANDIDATE", "M32-022 ouverte", "M32-025 ouverte",
               "M32-091 ouverte", proof["scope"], "Historique réel non authentifié", reply["scope"],
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#8066913844", "#8066929011", "#160044852879", "#160042527578",
               "PENDING_UNQUALIFIED", "NON PROVEN/STOP", "Aucune récupération")
    return parent, source, markers


def guard_hosted(entry, checklist):
    expected = json.loads(r'''{
    "m32_021_qualified_postmain": {
        "sha": "867e343a44f27ed9586a05483a5b0cff32fc2eb8",
        "run": 51808246138,
        "job": 160166992795,
        "step": 85,
        "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8074563149,
        "case": "m32_preopened_query_only_toy::m32_r5_intact_ram_database_requires_independent_profile_and_lineage",
        "blob": "18a15e4f79fdde9f0ffe4243dd5b885e003ddf1c",
        "real_history_authenticated": false,
        "global_r5_proven": false
    },
    "m32_551_cleanup_failure": {
        "head": "8d7983c2a7734095e11051607481bfdebeb04008",
        "run": 51836596939,
        "job": 160257470334,
        "status": "FAILURE",
        "step": 44,
        "phase": "cleanup",
        "checklist_tests_passed": 24,
        "chromium_per_mode": 119,
        "static_drain_and_exit_pass": false,
        "rust_step_55": "SKIPPED",
        "driver": "c5f27b464ec4205a6cdc112ffc15336279e4877d",
        "server": "c2c46d625dc10935e9700a7ba9802a55680121fb",
        "journal": 8074992071
    },
    "m32_551_failed_head": {
        "head": "19ff44ba31dc61f97fef790ad81042bfb57415d1",
        "run": 51809306726,
        "job": 160170339605,
        "step": 31,
        "status": "FAILURE",
        "failed_test": "test_17_false_short_counter_or_source_outcome_refused",
        "skipped_steps": [
            44,
            55
        ],
        "journal": 8074563149
    },
    "m32_549_postmain_observation": {
        "sha": "09c8e43b235cfe0ecba3a859281fa13535e1323c",
        "run": 51788913271,
        "job": 160105454984,
        "steps": [
            55,
            85
        ],
        "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8070071126
    },
    "m32_068_correlation_observation": {
        "head": "49218bda343bdd1698f4cb2fecd60ed100414d5b",
        "run": 51789659467,
        "job": 160107797331,
        "steps": [
            35,
            55
        ],
        "named_rust_case_passed": true,
        "p3b_ts_suite_passed": 4,
        "individual_ts_title_logged": false,
        "ipc_added": false,
        "postmain_at_checkpoint": "COMPLETED_SUCCESS_EXACT_MAIN"
    },
    "m32_009_hosted_candidate": {
        "scope": "R1_HOSTED_NEW_FILE_PRINCIPAL_ONLY",
        "blob": "24f651aff24e2f5b0a3162fb8e18545b5bbc0347",
        "test": "m32_p1_prefix_fresh_claim_fileid_still_stops_before_sqlite",
        "marker": "M32_009_HOSTED_NEW_FILE_DACL_R2_STOP_PASS",
        "step": 55,
        "existing_profile_allowed": false,
        "operator_identity_proven": false,
        "global_r1_proven": false,
        "sqlite_openers": 0,
        "writer_admission": false,
        "new_standalone_tests": 0
    },
    "m32_091_drain_candidate": {
        "scope": "STATIC_CI_HTTP_GRACEFUL_SHUTDOWN_ONLY",
        "driver": "74fdce7dba3beb247a47caf0d49485185d777771",
        "server": "9671de9645489b3e26f6123623a614bee19b3cd4",
        "marker": "M32_091_STATIC_HTTP_DRAIN_AND_EXIT_PASS",
        "step": 44,
        "timeout_ms": 5000,
        "exit_code_required": 0,
        "signal_allowed": false,
        "real_launch_authorized": false,
        "runtime_stability_proven": false,
        "new_standalone_tests": 0,
        "shutdown_request": "M32_CI_STATIC_DRAIN",
        "disconnect_owner": "STATIC_CHILD",
        "isolated_node_reproduction": "24.24.0",
        "windows_proven": false
    }
}''')
    for key, value in expected.items():
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError("STOP hosted fixture evidence drift " + key)
    attestation = expected["m32_021_qualified_postmain"]
    failed = expected["m32_551_failed_head"]
    cleanup = expected["m32_551_cleanup_failure"]
    if cleanup["run"] not in entry.get("prior_failed_ci_runs", []):
        raise ValueError("STOP missing static cleanup failure")
    lineage = checklist.partition("- [x] **M32-021**")[2].partition("\n- [")[0]
    if (failed["run"] not in entry.get("prior_failed_ci_runs", [])
            or not all(t in lineage for t in ("M32-021 QUALIFIED_SCOPED", attestation["sha"],
                attestation["case"], attestation["blob"], f'postmain #{attestation["run"]} PASS',
                f'job #{attestation["job"]}', f'#38 #{attestation["journal"]}'))):
        raise ValueError("STOP M32-021 postmain evidence drift")
    owner = expected["m32_009_hosted_candidate"]
    drain = expected["m32_091_drain_candidate"]
    for task, tokens in (("009", (owner["scope"], owner["blob"], owner["test"],
                                  owner["marker"], "R2 STOP avant SQLite")),
                         ("091", (drain["scope"], drain["driver"], drain["server"],
                                  drain["marker"], drain["shutdown_request"],
                                  f'#{cleanup["run"]} FAIL', "Aucun lancement Tauri"))):
        candidate = task == "009" and entry.get("current_phase") in OWNER_PHASES
        mark = "x" if candidate else " "
        status = "SCOPED_CLOSURE_CANDIDATE" if candidate else "OPEN_NOT_ACCEPTED"
        if candidate and entry.get("current_phase") in WIRE_PHASES:
            status = "QUALIFIED_SCOPED" if entry["current_phase"] in QUALIFIED_OWNER_PHASES else "MERGED_PENDING_POSTMAIN"
        block = checklist.partition(f"- [{mark}] **M32-{task}**")[2].partition("\n- [")[0]
        if (entry.get(f"m32_{task}_status") != status
                or not all(token in block for token in (*tokens, "OPEN_NOT_ACCEPTED"))):
            raise ValueError("STOP premature admission M32-" + task)
    if entry.get("current_phase") in OWNER_PHASES:
        return guard_hosted_owner(entry, checklist)
    parent = (550, "867e343a44f27ed9586a05483a5b0cff32fc2eb8", 51808246138, 160166992795, 160107797331, 8074563149)
    source = ("49218bda343bdd1698f4cb2fecd60ed100414d5b", 51789659467)
    markers = ("M32-052 QUALIFIED_SCOPED", "M32-009 ouverte", "M32-068 ouverte",
               "M32-021 QUALIFIED_SCOPED", "M32-022 ouverte", "M32-025 ouverte",
               "M32-091 ouverte", owner["scope"], "Historique réel non authentifié", drain["scope"],
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#8070071126", "#8074563149", "#160107797331", "#160105454984",
               "postmain #51808246138 PASS", "#160166992795", "#51809306726 FAIL",
               f'#{cleanup["run"]} FAIL', f'#{cleanup["journal"]}',
               "NON PROVEN/STOP", "Aucune récupération")
    return parent, source, markers


def guard_hosted_owner(entry, checklist):
    proof = qualification_windows(checklist, "M32-009")
    if proof is None or entry.get("m32_009_windows_qualification") != proof:
        raise ValueError("STOP M32-009 missing hosted Windows evidence")
    drain = json.loads(r'''{
    "scope": "STATIC_CI_HTTP_GRACEFUL_SHUTDOWN_ONLY",
    "head": "cdae380f32690c726f93c2699204291d5e3a2f1f",
    "run": 51839152667,
    "job": 160265628943,
    "step": 44,
    "driver": "74fdce7dba3beb247a47caf0d49485185d777771",
    "server": "9671de9645489b3e26f6123623a614bee19b3cd4",
    "chromium_per_mode": 119,
    "markers": [
        "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS vite",
        "M32_091_STATIC_HTTP_DRAIN_AND_EXIT_PASS",
        "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS precompiled"
    ],
    "static_child_clean_exit_observed": true,
    "timeout_ms": 5000,
    "security_step": 70,
    "security_stop": [
        "M32_CSP_UNCONFIGURED",
        "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT"
    ],
    "wildcard_host_risk": true,
    "stability_proven": false,
    "real_launch_authorized": false,
    "postmain_at_checkpoint": "PENDING_UNQUALIFIED"
}''')
    block = checklist.partition("- [ ] **M32-091**")[2].partition("\n- [")[0]
    if (json.dumps(entry.get("m32_091_drain_observation"), sort_keys=True) != json.dumps(drain, sort_keys=True)
            or not all(token in block for token in (
                drain["head"], str(drain["run"]), str(drain["job"]), drain["markers"][1],
                *drain["security_stop"], "OPEN_NOT_ACCEPTED", "Aucun lancement Tauri"))):
        raise ValueError("STOP M32-091 static fixture scope drift")
    if entry.get("current_phase") in WIRE_PHASES:
        return guard_json_resources(entry, checklist)
    parent = (551, "13fdeafb9f3d86668adacf96915adfe2c045a9c8", 51848720902, None, proof["job"], proof["journal_comment"])
    source = (proof["sha"], proof["run"])
    markers = ("M32-009 SCOPED_CLOSURE_CANDIDATE", proof["scope"], proof["marker"],
               "M32-091 ouverte", drain["scope"], drain["markers"][1], *drain["security_stop"],
               "R1 global NON PROVEN", "R2 STOP avant SQLite", "M32-052 QUALIFIED_SCOPED",
               "M32-021 QUALIFIED_SCOPED", "M32-022 ouverte", "M32-025 ouverte", "M32-068 ouverte",
               "Historique réel non authentifié", "Aucune récupération", "Aucun lancement Tauri",
               "#51808246138 PASS", "#8074563149", "#160265628943", "#8076552379",
               "PENDING_UNQUALIFIED", "NON PROVEN/STOP")
    return parent, source, markers


def guard_json_resources(entry, checklist):
    expected = json.loads(r'''{
    "m32_551_postmain_observation": {
        "sha": "13fdeafb9f3d86668adacf96915adfe2c045a9c8",
        "run": 51848720902,
        "job": 160296261422,
        "steps": [
            35,
            44,
            55,
            85
        ],
        "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8085627204
    },
    "m32_552_source_observation": {
        "head": "be29772e437534f040e44496ddb767bb63cfdd5d",
        "run": 51849379025,
        "job": 160298366145,
        "steps": [
            35,
            44,
            55,
            85
        ],
        "new_file_owner_marker": true,
        "static_child_exit_marker": true,
        "postmain_at_checkpoint": "PENDING_UNQUALIFIED"
    },
    "m32_068_json_candidate": {
        "scope": "P3B_BOUNDED_EVENT_JSON_FIXTURE_ONLY",
        "actor": "47ff3b9cd12f89ca62ae2c61f7b66c5bd0bb96e6",
        "contract": "584bd1813883fbcb27801a835e4ee20a289ddd59",
        "test": "907933eb02695fc04f02f6211a4d9d5297dd1f92",
        "fixture": "d546608a645e89b5b162ba881b5d583e740d4114",
        "request_max_bytes": 512,
        "reply_max_bytes": 32768,
        "pages": 2,
        "case_rust": "p3b_shared_golden_rust_actor_preserves_exact_historical_provenance",
        "new_standalone_tests": 0,
        "ipc_added": false,
        "tauri_linked": false,
        "writer_admission": false,
        "runtime_admission": false
    },
    "m32_091_resource_balance_candidate": {
        "scope": "STATIC_CI_SOCKET_RESPONSE_BALANCE_ONLY",
        "driver": "b904272fbd97a0f505d4737f4984833d048b34d8",
        "server": "7dd53a2ab945ec541cca1e747bdf8153f578f4d4",
        "marker": "M32_091_STATIC_SOCKETS_AND_RESPONSES_BALANCED_PASS",
        "step": 44,
        "timeout_ms": 5000,
        "local_node_reproduction": "24.24.0",
        "windows_proven": false,
        "handles_audited_globally": false,
        "runtime_stability_proven": false,
        "real_launch_authorized": false,
        "new_standalone_tests": 0
    }
}''')
    for key, value in expected.items():
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError("STOP JSON or static resource scope drift " + key)
    wire = expected["m32_068_json_candidate"]
    balance = expected["m32_091_resource_balance_candidate"]
    for task, tokens in (("068", (wire["scope"], wire["actor"], wire["contract"],
                                  wire["test"], wire["fixture"], "512 octets", "32 768",
                                  "Aucune liaison Tauri", "Aucun IPC writer")),
                         ("091", (balance["scope"], balance["server"], balance["driver"],
                                  balance["marker"], "Aucun lancement Tauri"))):
        block = checklist.partition(f"- [ ] **M32-{task}**")[2].partition("\n- [")[0]
        if (entry.get(f"m32_{task}_status") != "OPEN_NOT_ACCEPTED"
                or not all(token in block for token in (*tokens, "OPEN_NOT_ACCEPTED"))):
            raise ValueError("STOP premature admission M32-" + task)
    if entry.get("current_phase") in QUALIFIED_OWNER_PHASES:
        return guard_vite_host(entry, checklist)
    parent = (552, "fe56b426cf2a31fdeb6ca377479c6d8711966a24", 51903522412, None, 160298366145, 8085639879)
    source = ("be29772e437534f040e44496ddb767bb63cfdd5d", 51849379025)
    markers = ("M32-009 MERGED_PENDING_POSTMAIN", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", wire["scope"], "M32-091 ouverte", balance["scope"],
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "M32-022 ouverte",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#51848720902 PASS", "#8085627204", "#160298366145", "#8085639879",
               "PENDING_UNQUALIFIED", "NON PROVEN/STOP")
    return parent, source, markers


def guard_vite_host(entry, checklist):
    expected = json.loads(r'''{
    "m32_009_qualified_postmain": {
        "sha": "fe56b426cf2a31fdeb6ca377479c6d8711966a24",
        "run": 51903522412,
        "job": 160472264770,
        "step": 55,
        "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8087750082,
        "blob": "24f651aff24e2f5b0a3162fb8e18545b5bbc0347",
        "marker": "M32_009_HOSTED_NEW_FILE_DACL_R2_STOP_PASS",
        "named_case_passed": true,
        "global_r1_proven": false,
        "operator_identity_proven": false
    },
    "m32_553_source_observation": {
        "head": "e07357561c7caa5db0a99718b1d2933610312ed8",
        "run": 51904113173,
        "job": 160474149878,
        "steps": [
            35,
            44,
            55,
            70
        ],
        "p3b_ts_suite_passed": 4,
        "individual_ts_title_logged": false,
        "p3b_rust_case_passed": true,
        "static_balance_marker": true,
        "static_drain_and_exit_marker": true,
        "chromium_per_mode": 119,
        "tauri_linked": false,
        "postmain_at_checkpoint": "PENDING_UNQUALIFIED"
    },
    "m32_091_vite_candidate": {
        "scope": "VITE_DEV_NONLOCAL_HOST_REFUSAL_SOURCE_ONLY",
        "config": "dbe1023077b2574077fb9c460a734fec51c669b1",
        "audit": "542cd832440b205a644a33e67d251f7bf2a04367",
        "step": 70,
        "marker": "M32_091_VITE_WILDCARD_REFUSED_SOURCE_ONLY_PASS",
        "refusal": "M32_VITE_NONLOCAL_HOST_REFUSED",
        "default_host_unchanged": true,
        "explicit_hosts": [
            "127.0.0.1",
            "localhost"
        ],
        "windows_resolution_proven": false,
        "default_exact_ipv4_proven": false,
        "csp_configured": false,
        "shared_root_resolved": false,
        "runtime_stability_proven": false,
        "real_launch_authorized": false,
        "new_standalone_tests": 0
    }
}''')
    for key, value in expected.items():
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError("STOP Vite or hosted owner evidence drift " + key)
    owner = expected["m32_009_qualified_postmain"]
    veto = expected["m32_091_vite_candidate"]
    for mark, task, tokens in (("x", "009", ("M32-009 QUALIFIED_SCOPED", owner["marker"], owner["sha"], owner["blob"],
                                            "postmain #51903522412 PASS", "#8087750082", "R1 global NON PROVEN")),
                               (" ", "091", (veto["scope"], veto["config"], veto["audit"], veto["marker"],
                                             veto["refusal"], "M32_SECURITY_PREFLIGHT_STOP", "OPEN_NOT_ACCEPTED",
                                             "Aucun lancement Tauri"))):
        block = checklist.partition(f"- [{mark}] **M32-{task}**")[2].partition("\n- [")[0]
        if not all(token in block for token in tokens):
            raise ValueError("STOP Vite or owner scope M32-" + task)
    if entry.get("current_phase") in RAW_PHASES:
        return guard_synced_raw_events(entry, checklist, veto)
    parent = (553, "c2afe65d89195aa5327673b011da343716847922", 51916379084, None, 160474149878, 8087763408)
    source = ("e07357561c7caa5db0a99718b1d2933610312ed8", 51904113173)
    markers = ("M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", "Aucune liaison Tauri", "M32-091 ouverte", veto["scope"],
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "M32-022 ouverte",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#51903522412 PASS", "#8087750082", "#160474149878", "#8087763408",
               "PENDING_UNQUALIFIED", "NON PROVEN/STOP")
    return parent, source, markers


def guard_synced_raw_events(entry, checklist, veto):
    # The first #555 CI covers only its old base. No pass on the synced HEAD.
    expected = json.loads(r'''{
    "m32_553_postmain_observation": {
        "sha": "c2afe65d89195aa5327673b011da343716847922",
        "run": 51916379084,
        "job": 160513129181,
        "steps": [
            35,
            44,
            55,
            70
        ],
        "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8088594572,
        "tauri_linked": false,
        "security_preflight": "STOP"
    },
    "m32_068_raw_candidate": {
        "scope": "P3B_TAURI_RAW_BODY_FIXTURE_ONLY",
        "rust": "a7d7b00262b1cbcf6ec98066e2b1b112de4ba05d",
        "contract": "97abf5c8450c6ad7a125e4c762ea29f8b8630b7f",
        "verification": "88d355cbbcb39943dd6505a63f62f51d17a85a28",
        "max_request_bytes": 512,
        "max_reply_bytes": 32768,
        "steps": [
            35,
            55
        ],
        "command_registered": false,
        "ipc_invoked": false,
        "runtime_admission": false,
        "new_standalone_tests": 0
    },
    "m32_554_vite_observation": {
        "head": "5acbc04bfb2818cd791c9dea86765a81d3a50d76",
        "run": 51921456227,
        "job": 160529415574,
        "steps": [
            69,
            70
        ],
        "status": "COMPLETED_SUCCESS_EXACT_HEAD",
        "prior_failure": 51917154899,
        "lock_contract": "169bfe1b3ff3b454be6fb4790b0edd4fbfcc44be",
        "wildcard_refused": true,
        "security_preflight": "STOP",
        "default_exact_ipv4_proven": false,
        "csp_configured": false,
        "shared_root_resolved": false,
        "runtime_admitted": false,
        "postmain_at_checkpoint": "PENDING_UNQUALIFIED",
        "observed_postmain_job": 160572313607
    },
    "m32_555_pre_sync_observation": {
        "head": "ad06771383d9cb5ac13e48d7a84d3d26ead49757",
        "base": "c2afe65d89195aa5327673b011da343716847922",
        "run": 51922070390,
        "job": 160531471563,
        "steps": [
            35,
            55
        ],
        "status": "COMPLETED_SUCCESS_EXACT_HEAD",
        "p3b_ts_suite_passed": 4,
        "individual_ts_title_logged": false,
        "p3b_rust_case_passed": true,
        "ipc_invoked": false,
        "pass_transferred": false
    }
}''')
    for key, value in expected.items():
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError("STOP raw fixture sync evidence drift " + key)
    raw = expected["m32_068_raw_candidate"]
    vite = expected["m32_554_vite_observation"]
    first = expected["m32_555_pre_sync_observation"]
    if vite["prior_failure"] not in entry.get("prior_failed_ci_runs", []):
        raise ValueError("STOP missing Vite contract failure")
    for task, tokens in (("068", (raw["scope"], raw["rust"], raw["contract"], raw["verification"],
                                  "InvokeBody::Raw", "ArrayBuffer", "Aucune commande enregistrée",
                                  "Aucun IPC writer", first["head"], "#51922070390 PASS",
                                  "#160531471563", "Aucun transfert de PASS")),
                         ("091", (vite["head"], vite["lock_contract"], veto["marker"],
                                  "#51921456227 PASS", "#160529415574", "M32_SECURITY_PREFLIGHT_STOP",
                                  "#51934962763 PENDING_UNQUALIFIED", "#8090845810"))):
        block = checklist.partition(f"- [ ] **M32-{task}**")[2].partition("\n- [")[0]
        if not all(token in block for token in (*tokens, "OPEN_NOT_ACCEPTED")):
            raise ValueError("STOP synced evidence missing M32-" + task)
    if entry.get("current_phase") in LAB_PHASES:
        return guard_lab_isolation(entry, checklist, raw)
    parent = (554, "397f91e292d3381d58691f08e1209e1a930c3dec", 51934962763, None, vite["job"], 8090845810)
    source = (vite["head"], vite["run"])
    markers = ("M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", raw["scope"], "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", veto["scope"], veto["marker"], "M32_SECURITY_PREFLIGHT_STOP",
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "M32-022 ouverte",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#51916379084 PASS", "#8088594572", "#160529415574", "#8090845810",
               "#51922070390 PASS avant synchronisation", "#160531471563",
               "#51934962763 PENDING_UNQUALIFIED", "#160572313607", "NON PROVEN/STOP")
    return parent, source, markers


def guard_lab_isolation(entry, checklist, raw):
    expected = json.loads(r'''{
    "m32_554_postmain_observation": {
        "sha": "397f91e292d3381d58691f08e1209e1a930c3dec",
        "run": 51934962763,
        "job": 160572313607,
        "steps": [
            69,
            70
        ],
        "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8092026377,
        "wildcard_refused": true,
        "security_preflight": "STOP"
    },
    "m32_555_synced_observation": {
        "head": "68fc325ddca3bba32e384fc1ba64d0ff743dda44",
        "run": 51935325290,
        "job": 160573436428,
        "steps": [
            35,
            44,
            55,
            69,
            70
        ],
        "status": "COMPLETED_SUCCESS_EXACT_HEAD",
        "p3b_ts_suite_passed": 4,
        "individual_ts_title_logged": false,
        "p3b_rust_case_passed": true,
        "ipc_invoked": false,
        "chromium_per_mode": 119,
        "postmain_at_checkpoint": "PENDING_UNQUALIFIED",
        "observed_postmain_job": 160595034320
    },
    "m32_091_lab_isolation_candidate": {
        "scope": "NORMAL_VITE_ENTRY_REFUSAL_AND_CI_CONNECT_NONE_ONLY",
        "config": "ea0cb597471e73c8fefa97d76c385c85332f9b13",
        "audit": "1379df61010089379f309a10635a51ac2a60ef8b",
        "isolated_config": "557d5ebb562bf53634b922f9aca7530ea386af79",
        "driver": "a2fa5c3e48fd7fbf81d0642ef657c49168c61756",
        "steps": [
            44,
            70
        ],
        "hook_marker": "M32_091_NORMAL_VITE_LAB_ENTRY_REFUSED_HOOK_ONLY_PASS",
        "csp_marker": "M32_091_FIXTURE_CONNECT_NONE_PASS",
        "ordinary_listener_tested": false,
        "shared_root_resolved": false,
        "tauri_csp_configured": false,
        "real_launch_authorized": false,
        "runtime_stability_proven": false,
        "new_standalone_tests": 0
    }
}''')
    for key, value in expected.items():
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError("STOP lab isolation evidence drift " + key)
    lab = expected["m32_091_lab_isolation_candidate"]
    synced = expected["m32_555_synced_observation"]
    prior = expected["m32_554_postmain_observation"]
    for task, tokens in (("068", (synced["head"], "#51935325290 PASS", "#160573436428",
                                  "Aucune commande enregistrée", "#51942196506 PENDING_UNQUALIFIED")),
                         ("091", (lab["scope"], lab["config"], lab["audit"], lab["isolated_config"],
                                  lab["driver"], lab["hook_marker"], lab["csp_marker"], "connect-src 'none'",
                                  "M32_SECURITY_PREFLIGHT_STOP", prior["sha"], "#51934962763 PASS",
                                  "#160572313607", "#8092026377"))):
        block = checklist.partition(f"- [ ] **M32-{task}**")[2].partition("\n- [")[0]
        if not all(token in block for token in (*tokens, "OPEN_NOT_ACCEPTED")):
            raise ValueError("STOP lab isolation scope M32-" + task)
    if entry.get("current_phase") in ASYNC_PHASES:
        return guard_synced_async_reader(entry, checklist, lab)
    parent = (555, "876c71c8b89f555ab14f0bb627c3fe83e280a14b", 51942196506, None, synced["job"], prior["journal"])
    source = (synced["head"], synced["run"])
    markers = ("M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", raw["scope"], "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", lab["scope"], "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP",
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "M32-022 ouverte",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#51934962763 PASS", "#160572313607", "#160573436428", "#8092026377",
               "#51942196506 PENDING_UNQUALIFIED", "#160595034320", "NON PROVEN/STOP")
    return parent, source, markers


def guard_synced_async_reader(entry, checklist, lab):
    # The first #557 run used the #555 base. Its outcome is historical only.
    expected = json.loads(r'''{
    "m32_555_postmain_observation": {
        "sha": "876c71c8b89f555ab14f0bb627c3fe83e280a14b",
        "run": 51942196506,
        "job": 160595034320,
        "steps": [
            35,
            55,
            69,
            70
        ],
        "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8103524767,
        "p3b_ts_suite_passed": 4,
        "individual_ts_title_logged": false,
        "p3b_rust_case_passed": true,
        "ipc_invoked": false,
        "security_preflight": "STOP"
    },
    "m32_068_async_candidate": {
        "scope": "P3B_ASYNC_BINARY_EVENT_READER_FIXTURE_ONLY",
        "contract": "127a7205525c36cb0c132a9c60c6027072e9ac55",
        "verification": "6493b214eda2f1f2b434f7fb2daeb0b0e54cff21",
        "step": 35,
        "budget_ms": 5000,
        "read_only": true,
        "signal_serialized": false,
        "ipc_invoked": false,
        "runtime_admission": false,
        "new_standalone_tests": 0
    },
    "m32_556_lab_observation": {
        "head": "c71ca4100ca73f5acb5eb6754566a64d8a98561b",
        "run": 52010150500,
        "job": 160810386387,
        "steps": [
            41,
            44,
            69,
            70
        ],
        "status": "COMPLETED_SUCCESS_EXACT_HEAD",
        "prior_failure": 51942821253,
        "failed_job": 160597040850,
        "failed_step": 41,
        "fixture_contract": "720504360247f87ceea9a3aff3b8746e471a30b5",
        "byte_snapshot_tests_passed": 9,
        "chromium_per_mode": 119,
        "connect_none_modes": [
            "vite",
            "precompiled"
        ],
        "external_fetch_blocked": true,
        "hook_simulation_passed": true,
        "ordinary_listener_tested": false,
        "security_preflight": "STOP",
        "tauri_csp_configured": false,
        "shared_root_resolved": false,
        "runtime_admitted": false,
        "postmain_at_checkpoint": "PENDING_UNQUALIFIED",
        "observed_postmain_job": 160892947243
    },
    "m32_557_pre_sync_observation": {
        "head": "f82c5f1bb01b9aa2a5300f34f5afdf5c22b8e8a3",
        "base": "876c71c8b89f555ab14f0bb627c3fe83e280a14b",
        "run": 52010788928,
        "job": 160812416348,
        "step": 35,
        "status": "COMPLETED_SUCCESS_EXACT_HEAD",
        "p3b_ts_suite_passed": 4,
        "individual_ts_title_logged": false,
        "ipc_invoked": false,
        "pass_transferred": false
    }
}''')
    for key, value in expected.items():
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError("STOP async sync evidence drift " + key)
    reader = expected["m32_068_async_candidate"]
    corrected = expected["m32_556_lab_observation"]
    first = expected["m32_557_pre_sync_observation"]
    if corrected["prior_failure"] not in entry.get("prior_failed_ci_runs", []):
        raise ValueError("STOP missing isolated Vite failure")
    for task, tokens in (("068", (reader["scope"], reader["contract"], reader["verification"],
                                  "5 000 ms", "Aucune liaison Tauri", "Aucun IPC writer",
                                  first["head"], "#52010788928 PASS", "#160812416348",
                                  "Aucun transfert de PASS", "#51942196506 PASS", "#8103524767")),
                         ("091", (corrected["head"], corrected["fixture_contract"], lab["hook_marker"],
                                  lab["csp_marker"], "#52010150500 PASS", "#160810386387", "119/119",
                                  "M32_SECURITY_PREFLIGHT_STOP", "#52035842097 PENDING_UNQUALIFIED",
                                  "#8108224398"))):
        block = checklist.partition(f"- [ ] **M32-{task}**")[2].partition("\n- [")[0]
        if not all(token in block for token in (*tokens, "OPEN_NOT_ACCEPTED")):
            raise ValueError("STOP synced async scope M32-" + task)
    if entry.get("current_phase") in PANEL_PHASES:
        return guard_event_panel(entry, checklist)
    parent = (556, "6ef9d117623ed366635a7a898099a3f0609fd5b1", 52035842097, None, corrected["job"], 8108224398)
    source = (corrected["head"], corrected["run"])
    markers = ("M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", reader["scope"], "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", lab["scope"], "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP",
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "M32-022 ouverte",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#51942196506 PASS", "#8103524767", "#160810386387", "#8108224398",
               "#52010788928 PASS avant synchronisation", "#160812416348",
               "#52035842097 PENDING_UNQUALIFIED", "#160892947243", "NON PROVEN/STOP")
    return parent, source, markers


def guard_event_panel(entry, checklist):
    expected = json.loads(r'''{
    "m32_556_postmain_observation": {
        "sha": "6ef9d117623ed366635a7a898099a3f0609fd5b1",
        "run": 52035842097,
        "job": 160892947243,
        "steps": [
            41,
            44,
            69,
            70
        ],
        "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8109032780,
        "chromium_per_mode": 119,
        "connect_none_modes": [
            "vite",
            "precompiled"
        ],
        "hook_simulation_passed": true,
        "security_preflight": "STOP"
    },
    "m32_557_synced_observation": {
        "head": "dac9eb746afa88d20b9fbb2d9ed3077e86bc1641",
        "run": 52036164043,
        "job": 160893998498,
        "steps": [
            35,
            41,
            44,
            55,
            69,
            70
        ],
        "status": "COMPLETED_SUCCESS_EXACT_HEAD",
        "p3b_ts_suite_passed": 4,
        "individual_ts_title_logged": false,
        "p3b_rust_case_passed": true,
        "ipc_invoked": false,
        "chromium_per_mode": 119,
        "postmain_at_checkpoint": "PENDING_UNQUALIFIED",
        "observed_postmain_job": 160905891678
    },
    "m32_068_workshop_candidate": {
        "scope": "P3_ASYNC_EVENT_PAGES_WORKSHOP_FIXTURE_ONLY",
        "panel": "970e7e73151c855f1b1fc3abcd775da68ce5f758",
        "driver": "1731d2a3aa99a9bc75493e023b6ac102fb5e27c6",
        "steps": [
            35,
            44
        ],
        "marker": "M32_068_WORKSHOP_EVENT_PAGES_FIXTURE_PASS",
        "ipc_invoked": false,
        "real_launch_authorized": false,
        "new_standalone_tests": 0
    }
}''')
    for key, value in expected.items():
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError("STOP event panel evidence drift " + key)
    panel = expected["m32_068_workshop_candidate"]
    synced = expected["m32_557_synced_observation"]
    prior = expected["m32_556_postmain_observation"]
    for task, tokens in (("068", (synced["head"], "#52036164043 PASS", "#160893998498",
                                  panel["scope"], panel["panel"], panel["driver"], panel["marker"],
                                  "#52039884301 PENDING_UNQUALIFIED")),
                         ("091", ("M32_SECURITY_PREFLIGHT_STOP", prior["sha"], "#52035842097 PASS",
                                  "#160892947243", "#8109032780"))):
        block = checklist.partition(f"- [ ] **M32-{task}**")[2].partition("\n- [")[0]
        if not all(token in block for token in (*tokens, "OPEN_NOT_ACCEPTED")):
            raise ValueError("STOP panel evidence M32-" + task)
    if entry.get("current_phase") in BOUND_READER_PHASES:
        return guard_bound_reader(entry, checklist)
    parent = (557, "e1e1e93751bef7fa7f9c3a13685fed96bea0889b", 52039884301, None, synced["job"], prior["journal"])
    source = (synced["head"], synced["run"])
    markers = ("M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", panel["scope"], "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP",
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "M32-022 ouverte",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#52035842097 PASS", "#160892947243", "#160893998498", "#8109032780",
               "#52039884301 PENDING_UNQUALIFIED", "#160905891678", "NON PROVEN/STOP")
    return parent, source, markers


def guard_bound_reader(entry, checklist):
    expected = json.loads(r'''{
    "m32_557_postmain_observation": {
        "sha": "e1e1e93751bef7fa7f9c3a13685fed96bea0889b",
        "run": 52039884301,
        "job": 160905891678,
        "steps": [
            35,
            44,
            55,
            70
        ],
        "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8114151428,
        "chromium_per_mode": 119,
        "connect_none_modes": [
            "vite",
            "precompiled"
        ],
        "security_preflight": "STOP"
    },
    "m32_558_panel_observation": {
        "head": "f2a7a0cc29305f5673c22bc8eef01e357ff26482",
        "run": 52040642472,
        "job": 160908304998,
        "steps": [
            35,
            44,
            55,
            70
        ],
        "status": "COMPLETED_SUCCESS_EXACT_HEAD",
        "p3b_ts_suite_passed": 4,
        "individual_ts_title_logged": false,
        "p3b_rust_case_passed": true,
        "ipc_invoked": false,
        "chromium_per_mode": 119,
        "panel_marker": "M32_068_WORKSHOP_EVENT_PAGES_FIXTURE_PASS",
        "panel_modes": [
            "vite",
            "precompiled"
        ],
        "viewport_after_scroll": [
            375,
            480
        ],
        "postmain_at_checkpoint": "PENDING_UNQUALIFIED",
        "observed_postmain_job": 161004850857
    },
    "m32_068_bound_reader_candidate": {
        "scope": "P3_BOUND_WORKSHOP_READER_GOLDEN_PARITY_FIXTURE_ONLY",
        "contract": "f4e563fde07af566a65d2dc47b7fb469f615fe25",
        "panel": "83bebea76f0fabe6e71a28d906b4a455099c37b1",
        "verification": "0a480b98836fe9066a2d84ddc7772022d347bd18",
        "steps": [
            35,
            44,
            55
        ],
        "ipc_invoked": false,
        "real_launch_authorized": false,
        "new_standalone_tests": 0
    }
}''')
    for key, value in expected.items():
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError("STOP bound reader evidence drift " + key)
    reader = expected["m32_068_bound_reader_candidate"]
    panel = expected["m32_558_panel_observation"]
    prior = expected["m32_557_postmain_observation"]
    for task, tokens in (("068", (panel["head"], "#52040642472 PASS", "#160908304998",
                                  reader["scope"], reader["contract"], reader["panel"],
                                  reader["verification"], panel["panel_marker"],
                                  "#52070771805 PENDING_UNQUALIFIED")),
                         ("091", ("M32_SECURITY_PREFLIGHT_STOP", prior["sha"], "#52039884301 PASS",
                                  "#160905891678", "#8114151428"))):
        block = checklist.partition(f"- [ ] **M32-{task}**")[2].partition("\n- [")[0]
        if not all(token in block for token in (*tokens, "OPEN_NOT_ACCEPTED")):
            raise ValueError("STOP bound reader evidence M32-" + task)
    if entry.get("current_phase") in IPV4_PHASES:
        return guard_vite_ipv4(entry, checklist)
    parent = (558, "12a5c3c0c527c9239566352f979f54cf200c8d8d", 52070771805, None, panel["job"], prior["journal"])
    source = (panel["head"], panel["run"])
    markers = ("M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", reader["scope"], "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP",
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "M32-022 ouverte",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#52039884301 PASS", "#160905891678", "#160908304998", "#8114151428",
               "#52070771805 PENDING_UNQUALIFIED", "#161004850857", "NON PROVEN/STOP")
    return parent, source, markers


def guard_vite_ipv4(entry, checklist):
    expected = json.loads(r'''{
    "m32_558_postmain_observation": {
        "sha": "12a5c3c0c527c9239566352f979f54cf200c8d8d",
        "run": 52070771805,
        "job": 161004850857,
        "steps": [
            35,
            44,
            55,
            70
        ],
        "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8115216927,
        "chromium_per_mode": 119,
        "connect_none_modes": [
            "vite",
            "precompiled"
        ],
        "security_preflight": "STOP"
    },
    "m32_559_reader_observation": {
        "head": "9f6cfabee09c5835a34a8a4aa4db40c6d4a004f3",
        "run": 52071242499,
        "job": 161006343244,
        "steps": [
            35,
            44,
            55,
            70
        ],
        "status": "COMPLETED_SUCCESS_EXACT_HEAD",
        "p3b_ts_suite_passed": 4,
        "individual_ts_title_logged": false,
        "p3b_rust_case_passed": true,
        "ipc_invoked": false,
        "chromium_per_mode": 119,
        "panel_marker": "M32_068_WORKSHOP_EVENT_PAGES_FIXTURE_PASS",
        "panel_modes": [
            "vite",
            "precompiled"
        ],
        "postmain_at_checkpoint": "PENDING_UNQUALIFIED",
        "observed_postmain_job": 161025659517
    },
    "m32_091_ipv4_candidate": {
        "scope": "VITE_EXACT_IPV4_CONFIGURATION_ONLY",
        "config": "da0842bc32f9ea928a6af5334ea11fd662486da4",
        "lock": "a90d6d11401d23add05650c54176a9c9532f5cda",
        "audit": "06722562b6ff1212529e1e36c08f3c31fe4f5361",
        "steps": [
            69,
            70
        ],
        "marker": "M32_091_VITE_EXACT_IPV4_CONFIG_ONLY_PASS",
        "host": "127.0.0.1",
        "port": 1420,
        "tauri_dev_url_unchanged": true,
        "ordinary_listener_tested": false,
        "security_preflight": "STOP",
        "real_launch_authorized": false,
        "new_standalone_tests": 0
    }
}''')
    for key, value in expected.items():
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError("STOP Vite IPv4 evidence drift " + key)
    ipv4 = expected["m32_091_ipv4_candidate"]
    reader = expected["m32_559_reader_observation"]
    prior = expected["m32_558_postmain_observation"]
    for task, tokens in (("068", (reader["head"], "#52071242499 PASS", "#161006343244",
                                  reader["panel_marker"], "#52077334540 PENDING_UNQUALIFIED")),
                         ("091", (ipv4["scope"], ipv4["config"], ipv4["lock"], ipv4["audit"],
                                  ipv4["marker"], "M32_SECURITY_PREFLIGHT_STOP", "http://localhost:1420",
                                  prior["sha"], "#52070771805 PASS", "#161004850857", "#8115216927"))):
        block = checklist.partition(f"- [ ] **M32-{task}**")[2].partition("\n- [")[0]
        if not all(token in block for token in (*tokens, "OPEN_NOT_ACCEPTED")):
            raise ValueError("STOP IPv4 scope M32-" + task)
    if entry.get("current_phase") in INTERRUPTION_PHASES:
        return guard_interrupted_journal(entry, checklist)
    parent = (559, "0d5fa7e0ce1345f1a1617f30c51cbfdc262288d8", 52077334540, None, reader["job"], prior["journal"])
    source = (reader["head"], reader["run"])
    markers = ("M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", ipv4["scope"], "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP",
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "M32-022 ouverte",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#52070771805 PASS", "#161004850857", "#161006343244", "#8115216927",
               "#52077334540 PENDING_UNQUALIFIED", "#161025659517", "NON PROVEN/STOP")
    return parent, source, markers


def guard_interrupted_journal(entry, checklist):
    expected = json.loads(r'''{
    "m32_559_postmain_observation": {
        "sha": "0d5fa7e0ce1345f1a1617f30c51cbfdc262288d8",
        "run": 52077334540,
        "job": 161025659517,
        "steps": [
            35,
            44,
            55,
            70
        ],
        "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8116321658,
        "chromium_per_mode": 119,
        "security_preflight": "STOP"
    },
    "m32_560_ipv4_observation": {
        "head": "4d248235d92393d49fcb78d6783653f6e82ba851",
        "run": 52077841197,
        "job": 161027265833,
        "steps": [
            69,
            70
        ],
        "status": "COMPLETED_SUCCESS_EXACT_HEAD",
        "ipv4_marker": "M32_091_VITE_EXACT_IPV4_CONFIG_ONLY_PASS",
        "security_preflight": "STOP",
        "ordinary_listener_tested": false,
        "postmain_at_checkpoint": "PENDING_UNQUALIFIED",
        "observed_postmain_job": 161047652241
    },
    "m32_022_interruption_candidate": {
        "scope": "R5_DISPOSABLE_PREOPEN_REFUSAL_ONLY",
        "guard": "f3f71e694038c9abe64e0ea40b7cb1c1866274a4",
        "verification": "d21d66e9d160afd8da73948e23f2cb21ed4a0b4d",
        "ram": "18a15e4f79fdde9f0ffe4243dd5b885e003ddf1c",
        "windows": "3bbef36be5ba9695005523a7722690ec5f8a8bde",
        "steps": [
            55,
            75,
            85
        ],
        "marker": "M32_022_HOT_JOURNAL_AND_TRUNCATED_WAL_REFUSED_BEFORE_OPEN_PASS",
        "named_cases": [
            "m32_p1_r2_pinned_chain_refuses_unexpected_sidecar_without_editing_it",
            "test_hot_journal_sentinel_refused_before_sqlite",
            "toy_08_unexpected_attached_ram_schema_stops",
            "toy_09_missing_version_row_stops"
        ],
        "sqlite_reopen_after_interruption": false,
        "recovery_authorized": false,
        "live_wal_proven": false,
        "writer_admitted": false,
        "new_standalone_tests": 0
    }
}''')
    for key, value in expected.items():
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError("STOP M32-022 journal evidence drift " + key)
    refusal = expected["m32_022_interruption_candidate"]
    ipv4 = expected["m32_560_ipv4_observation"]
    prior = expected["m32_559_postmain_observation"]
    for task, tokens in (("022", (refusal["scope"], refusal["guard"], refusal["verification"],
                                  refusal["ram"], refusal["windows"], refusal["marker"],
                                  *refusal["named_cases"], "Aucune récupération", "WAL actif NON PROVEN/STOP")),
                         ("068", (prior["sha"], "#52077334540 PASS", "#161025659517", "#8116321658")),
                         ("091", (ipv4["head"], "#52077841197 PASS", "#161027265833",
                                  ipv4["ipv4_marker"], "M32_SECURITY_PREFLIGHT_STOP",
                                  "#52084166169 PENDING_UNQUALIFIED"))):
        closing = task == "022" and entry.get("current_phase") in REFUSAL_CHECKED_PHASES
        mark = "x" if closing else " "
        status = refusal_status(entry) if task == "022" else ("SCOPED_CLOSURE_CANDIDATE" if closing else "OPEN_NOT_ACCEPTED")
        block = checklist.partition(f"- [{mark}] **M32-{task}**")[2].partition("\n- [")[0]
        if not all(token in block for token in (*tokens, status)):
            raise ValueError("STOP interrupted journal scope M32-" + task)
    if entry.get("current_phase") in REFUSAL_CHECKED_PHASES:
        return guard_refusal_candidate(entry, checklist)
    parent = (560, "bb9e9ef0994ffa74ea3a601b39d12be73a949d68", 52084166169, None, ipv4["job"], prior["journal"])
    source = (ipv4["head"], ipv4["run"])
    markers = ("M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", refusal["scope"], "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP",
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "M32-022 ouverte",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#52077334540 PASS", "#161025659517", "#161027265833", "#8116321658",
               "#52084166169 PENDING_UNQUALIFIED", "#161047652241", "NON PROVEN/STOP")
    return parent, source, markers


def guard_refusal_candidate(entry, checklist):
    proof = qualification_windows(checklist, "M32-022")
    if proof is None or entry.get("m32_022_windows_qualification") != proof:
        raise ValueError("STOP M32-022 missing scoped Windows evidence")
    expected = json.loads(r'''{
    "m32_560_postmain_observation": {
        "sha": "bb9e9ef0994ffa74ea3a601b39d12be73a949d68",
        "run": 52084166169,
        "job": 161047652241,
        "steps": [
            69,
            70
        ],
        "status": "COMPLETED_SUCCESS_EXACT_MAIN",
        "journal": 8116787642,
        "ipv4_marker": "M32_091_VITE_EXACT_IPV4_CONFIG_ONLY_PASS",
        "security_preflight": "STOP"
    },
    "m32_022_required_postmain": {
        "sha": "83b3ae44eebe52c6b8cc4d8de1568f892fe965b0",
        "run": 52087083576,
        "job": 161056917658,
        "steps": [
            55,
            75,
            85
        ],
        "status_at_checkpoint": "PENDING_UNQUALIFIED",
        "named_cases_required": 4,
        "marker_required": "M32_022_HOT_JOURNAL_AND_TRUNCATED_WAL_REFUSED_BEFORE_OPEN_PASS"
    }
}''')
    for key, value in expected.items():
        if json.dumps(entry.get(key), sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError("STOP M32-022 workflow drift " + key)
    previous = expected["m32_560_postmain_observation"]
    pending = expected["m32_022_required_postmain"]
    block = checklist.partition("- [ ] **M32-091**")[2].partition("\n- [")[0]
    if not all(token in block for token in (previous["sha"], previous["ipv4_marker"],
                                           "#52084166169 PASS", "#161047652241", "#8116787642")):
        raise ValueError("STOP M32-091 source configuration proof drift")
    if entry.get("current_phase") in SAMPLE_PHASES:
        return guard_sample_reader(entry, checklist)
    parent = (561, pending["sha"], pending["run"], None, proof["job"], proof["journal_comment"])
    source = (proof["sha"], proof["run"])
    markers = ("M32-022 SCOPED_CLOSURE_CANDIDATE", proof["scope"], proof["marker"],
               "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer", "R5 global NON PROVEN",
               "M32-091 ouverte", "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP",
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "M32-022 ouverte sur main",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#52084166169 PASS", "#161047652241", "#161049468784", "#8116787642",
               "#52087083576 PENDING_UNQUALIFIED", "#161056917658", "NON PROVEN/STOP")
    return parent, source, markers


def guard_sample_reader(entry, checklist):
    qualified = {'sha': '9122d8c507c8107057f195833343afc095f688ac',
     'run': 52089806588,
     'job': 161065677097,
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8119940022,
     'steps': [55, 75, 85],
     'named_cases_passed': 4,
     'marker': 'M32_022_HOT_JOURNAL_AND_TRUNCATED_WAL_REFUSED_BEFORE_OPEN_PASS'}
    candidate = {'scope': 'P3_SAMPLE_READER_RESET_OFFLINE_ONLY',
     'contract': 'a72d290fe106322e5eadefae2bdc6045aef2e2eb',
     'golden': 'ec8e61e3e48a2160170037346ed1ccba672963e2',
     'driver': 'c0b23b87bd77217480397f7233676c1bb6db4cb1',
     'marker': 'M32_091_WORKSHOP_OFFLINE_NO_CONSOLE_PASS',
     'steps': [35, 44],
     'cases': [84, 85],
     'modes': ['vite', 'precompiled'],
     'new_standalone_tests': 0,
     'runtime_admission': False,
     'ipc_invoked': False,
     'security_preflight': 'STOP'}
    if (entry.get("m32_022_qualified_postmain") != qualified
            or entry.get("m32_068_091_sample_candidate") != candidate):
        raise ValueError("STOP M32-022 or sample reader evidence drift")
    for task, fields in (
        ("022", ("M32-022 QUALIFIED_SCOPED", qualified["sha"], "#52089806588 PASS",
                 "#161065677097", "#8119940022", "R5 global NON PROVEN")),
        ("068", (candidate["contract"], candidate["golden"], "Aucune liaison Tauri")),
        ("091", (candidate["driver"], candidate["marker"], "M32_SECURITY_PREFLIGHT_STOP")),
    ):
        mark = "x" if task == "022" else " "
        block = checklist.partition(f"- [{mark}] **M32-{task}**")[2].partition("\n- [")[0]
        if not all(token in block for token in fields):
            raise ValueError("STOP sample checkpoint drift M32-" + task)
    if entry.get("current_phase") in STATIC_PHASES:
        return guard_static_descriptors(entry, checklist)
    parent = (562, qualified["sha"], qualified["run"], qualified["job"], 161058857438, qualified["journal"])
    source = ("7a570ba1f3b62451de263dd31de39da0b12cb0c7", 52087685895)
    markers = ("M32-022 QUALIFIED_SCOPED", "R5_DISPOSABLE_PREOPEN_REFUSAL_ONLY", qualified["marker"],
               "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer", "R5 global NON PROVEN",
               "M32-091 ouverte", "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP", candidate["marker"],
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "WAL actif NON PROVEN/STOP",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#52087083576 PASS", "#161058857438", "#8119940022", "#52089806588 PASS", "#161065677097")
    return parent, source, markers


def guard_static_descriptors(entry, checklist):
    observed = {'sha': 'f0de9ef6ade3288e0d2c9ff5364348914337f201',
     'head': '1ca442540a829be924dea079a8cbd4fb7db1a289',
     'run': 52106864850,
     'job': 161120561863,
     'steps': [35, 44, 70],
     'p3b_suite': 4,
     'individual_ts_title_logged': False,
     'chromium_per_mode': 119,
     'modes': ['vite', 'precompiled'],
     'pending_run': 52130312501,
     'pending_job': 161195383400,
     'journal': 8123829571,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED'}
    candidate = {'scope': 'STATIC_CI_SNAPSHOT_DESCRIPTOR_BALANCE_ONLY',
     'snapshot': '1048f165f8b154b72a2aa8efe4a191090a01c8c5',
     'server': 'c7fd6931cfe2d37997d9812b539e6a9bf5f0bd31',
     'test': 'aeef8ba27e728444e1dcb96b52add86c135fee9f',
     'marker': 'M32_091_STATIC_DESCRIPTORS_CLOSED_ON_SUCCESS_AND_READ_ERROR_PASS',
     'steps': [41, 44],
     'cases': ['02', '08'],
     'directory_batch': 16,
     'new_standalone_tests': 0,
     'runtime_admission': False,
     'native_handle_stability_proven': False,
     'process_memory_stability_proven': False}
    if (entry.get("m32_563_sample_observation") != observed
            or entry.get("m32_091_static_descriptor_candidate") != candidate):
        raise ValueError("STOP M32-091 snapshot evidence drift")
    for task, fields in (
        ("068", (observed["head"], "#161120561863", "M32_068_WORKSHOP_EVENT_PAGES_FIXTURE_PASS")),
        ("091", (candidate["scope"], candidate["snapshot"], candidate["server"], candidate["test"],
                 candidate["marker"], "M32_091_WORKSHOP_OFFLINE_NO_CONSOLE_PASS", "M32_SECURITY_PREFLIGHT_STOP")),
    ):
        block = checklist.partition(f"- [ ] **M32-{task}**")[2].partition("\n- [")[0]
        if not all(token in block for token in (*fields, "OPEN_NOT_ACCEPTED", "#52106864850 PASS",
                                                "#52130312501 PENDING_UNQUALIFIED", "#8123829571")):
            raise ValueError("STOP static descriptor scope M32-" + task)
    if entry.get("current_phase") in (STATIC_METRICS_PHASE, *COMMAND_AUDIT_PHASES):
        return guard_static_metrics(entry, checklist)
    parent = (563, observed["sha"], observed["pending_run"], None, observed["job"], observed["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-022 QUALIFIED_SCOPED", "R5_DISPOSABLE_PREOPEN_REFUSAL_ONLY", candidate["marker"],
               "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer", "R5 global NON PROVEN",
               "M32-091 ouverte", "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP",
               "M32_091_WORKSHOP_OFFLINE_NO_CONSOLE_PASS", "M32_068_WORKSHOP_EVENT_PAGES_FIXTURE_PASS",
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "WAL actif NON PROVEN/STOP",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#52089806588 PASS", "#161120561863", "#8123829571", "#52130312501 PENDING_UNQUALIFIED",
               "#161195383400")
    return parent, source, markers


def guard_static_metrics(entry, checklist):
    prior = {'sha': 'f0de9ef6ade3288e0d2c9ff5364348914337f201',
     'run': 52130312501,
     'job': 161195383400,
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8126042797}
    observed = {'sha': 'fab1f057c96b89bf3fd06f38d5e7cd7be3672ca8',
     'head': '08f27e87270bbe743a5384c3ec9b9045b280e163',
     'run': 52130832918,
     'job': 161197051957,
     'steps': [41, 44, 70],
     'static_suite': 9,
     'descriptor_marker': 'M32_091_STATIC_DESCRIPTORS_CLOSED_ON_SUCCESS_AND_READ_ERROR_PASS',
     'chromium_per_mode': 119,
     'modes': ['vite', 'precompiled'],
     'pending_run': 52143965582,
     'pending_job': 161239160064,
     'journal': 8126042797,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED'}
    candidate = {'scope': 'STATIC_CI_DIRECT_CHILD_METRICS_ONLY',
     'driver': '7384287e2d96195cb93d549c67b268daf67ee306',
     'marker': 'M32_091_STATIC_WIN32_RESOURCE_SAMPLES',
     'step': 44,
     'cases': [1, 60, 119],
     'mode': 'precompiled',
     'metrics': ['HandleCount', 'PrivateMemorySize64'],
     'new_standalone_tests': 0,
     'runtime_admission': False,
     'native_handle_stability_proven': False,
     'process_memory_stability_proven': False}
    if (entry.get("m32_563_postmain_observation") != prior
            or entry.get("m32_564_static_observation") != observed
            or entry.get("m32_091_metrics_candidate") != candidate):
        raise ValueError("STOP M32-091 static metrics drift")
    for task, fields in (
        ("068", (prior["sha"], "#161195383400", "M32_068_WORKSHOP_EVENT_PAGES_FIXTURE_PASS")),
        ("091", (candidate["scope"], candidate["driver"], candidate["marker"], *candidate["metrics"],
                 observed["head"], observed["descriptor_marker"], "#52130832918 PASS", "#161197051957",
                 "#52143965582 PENDING_UNQUALIFIED", "M32_091_STATIC_HTTP_DRAIN_AND_EXIT_PASS",
                 "M32_SECURITY_PREFLIGHT_STOP")),
    ):
        block = checklist.partition(f"- [ ] **M32-{task}**")[2].partition("\n- [")[0]
        if not all(token in block for token in (*fields, "OPEN_NOT_ACCEPTED", "#52130312501 PASS", "#8126042797")):
            raise ValueError("STOP static measurement scope M32-" + task)
    if entry.get("current_phase") in COMMAND_AUDIT_PHASES:
        return guard_command_audit(entry, checklist)
    parent = (564, observed["sha"], observed["pending_run"], None, observed["job"], observed["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-022 QUALIFIED_SCOPED", "R5_DISPOSABLE_PREOPEN_REFUSAL_ONLY", candidate["marker"],
               "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer", "R5 global NON PROVEN",
               "M32-091 ouverte", "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP", observed["descriptor_marker"],
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "WAL actif NON PROVEN/STOP",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#52130312501 PASS", "#161197051957", "#8126042797", "#52143965582 PENDING_UNQUALIFIED",
               "#161239160064", "Aucune conclusion de stabilité applicative")
    return parent, source, markers


def guard_command_audit(entry, checklist):
    prior = {'sha': 'fab1f057c96b89bf3fd06f38d5e7cd7be3672ca8',
     'run': 52143965582,
     'job': 161239160064,
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8127430337}
    observed = {'sha': 'f2098bd72568571e9c7656a8459e582f6c2da986',
     'head': '6c91b11171d65ca61b3414d68a13555f80790d2a',
     'run': 52144465844,
     'job': 161240717255,
     'steps': [41, 44, 70],
     'static_suite': 9,
     'descriptor_marker': 'M32_091_STATIC_DESCRIPTORS_CLOSED_ON_SUCCESS_AND_READ_ERROR_PASS',
     'chromium_per_mode': 119,
     'modes': ['vite', 'precompiled'],
     'pending_run': 52152538095,
     'pending_job': 161266580749,
     'journal': 8127430337,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED',
     'server_only': True,
     'cases': [1, 60, 119],
     'handles': [239, 236, 236],
     'private_bytes': [25968640, 27287552, 25796608],
     'delta_handles': -3,
     'delta_private_bytes': -172032}
    candidate = {'scope': 'P3_FICTIONAL_COMMAND_JOURNAL_OFFLINE_ONLY',
     'driver': 'be1b5591a5cc4aabc675c7e864711ddc90522f34',
     'marker': 'M32_091_P3_COMMAND_JOURNAL_OFFLINE_NO_CONSOLE_PASS',
     'step': 44,
     'cases': [84, 85],
     'modes': ['vite', 'precompiled'],
     'new_standalone_tests': 0,
     'runtime_admission': False,
     'application_audit_proven': False}
    if (entry.get("m32_564_postmain_observation") != prior
            or entry.get("m32_565_static_observation") != observed
            or entry.get("m32_091_command_audit_candidate") != candidate):
        raise ValueError("STOP M32-091 command journal drift")
    block = checklist.partition("- [ ] **M32-091**")[2].partition("\n- [")[0]
    fields = (candidate["scope"], candidate["driver"], candidate["marker"], "OPEN_NOT_ACCEPTED",
              prior["sha"], "#52143965582 PASS", "#161239160064", "#8127430337", observed["head"],
              observed["descriptor_marker"], "#52144465844 PASS", "#161240717255",
              "#52152538095 PENDING_UNQUALIFIED", "M32_091_STATIC_HTTP_DRAIN_AND_EXIT_PASS",
              "M32_SECURITY_PREFLIGHT_STOP", "−3 handles et −172032 octets")
    if not all(token in block for token in fields):
        raise ValueError("STOP command audit scope M32-091")
    if entry.get("current_phase") in (STATIC_REUSE_PHASE, *READER_GENERATION_PHASES):
        return guard_static_reuse(entry, checklist)
    parent = (565, observed["sha"], observed["pending_run"], None, observed["job"], observed["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-022 QUALIFIED_SCOPED", "R5_DISPOSABLE_PREOPEN_REFUSAL_ONLY", candidate["marker"],
               "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer", "R5 global NON PROVEN",
               "M32-091 ouverte", "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP", observed["descriptor_marker"],
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "WAL actif NON PROVEN/STOP",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#52143965582 PASS", "#161240717255", "#8127430337", "#52152538095 PENDING_UNQUALIFIED",
               "#161266580749", "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "/".join(map(str, observed["handles"])), "/".join(map(str, observed["private_bytes"])))
    return parent, source, markers


def guard_static_reuse(entry, checklist):
    prior = {'sha': 'f2098bd72568571e9c7656a8459e582f6c2da986',
     'run': 52152538095,
     'job': 161266580749,
     'handles': [239, 236, 236],
     'private_bytes': [25489408, 27787264, 25329664],
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8132752864}
    observed = {'sha': '0d592ee500f6eb4c17cc3865acb41a18a0ffc467',
     'head': '0bcac9bb278db53fb86218b67bfa64a57422c84b',
     'run': 52153031945,
     'job': 161268161283,
     'steps': [41, 44, 70],
     'static_suite': 9,
     'descriptor_marker': 'M32_091_STATIC_DESCRIPTORS_CLOSED_ON_SUCCESS_AND_READ_ERROR_PASS',
     'chromium_per_mode': 119,
     'modes': ['vite', 'precompiled'],
     'pending_run': 52185522969,
     'pending_job': 161372782307,
     'journal': 8132752864,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED',
     'server_only': True,
     'cases': [1, 60, 119],
     'handles': [239, 236, 236],
     'private_bytes': [25526272, 30605312, 29798400],
     'delta_handles': -3,
     'delta_private_bytes': 4272128}
    candidate = {'scope': 'STATIC_HTTP_PRIVATE_BUFFER_REUSE_ONLY',
     'server': 'c0dd8e6d2bb505f884cf981f0caea333f93d2218',
     'snapshot': '8b9e8b43e1156be94f7ed688ad8fb7818faa430c',
     'suite': '3db10bff26dce7de8114fcc4a58e42d97379f2d7',
     'marker': 'M32_091_STATIC_HTTP_BUFFER_REUSE_PASS',
     'step': 41,
     'case': 3,
     'public_get_copy': True,
     'new_standalone_tests': 0,
     'runtime_admission': False,
     'application_stability_proven': False}
    if (entry.get("m32_565_postmain_observation") != prior
            or entry.get("m32_566_static_observation") != observed
            or entry.get("m32_091_static_reuse_candidate") != candidate):
        raise ValueError("STOP M32-091 static reuse drift")
    block = checklist.partition("- [ ] **M32-091**")[2].partition("\n- [")[0]
    fields = (candidate["scope"], candidate["server"], candidate["snapshot"], candidate["suite"], candidate["marker"], "OPEN_NOT_ACCEPTED",
              prior["sha"], "#52152538095 PASS", "#161266580749", "#8132752864", observed["head"],
              observed["descriptor_marker"], "#52153031945 PASS", "#161268161283",
              "#52185522969 PENDING_UNQUALIFIED", "M32_091_STATIC_HTTP_DRAIN_AND_EXIT_PASS",
              "M32_SECURITY_PREFLIGHT_STOP", "−3 handles et +4272128 octets")
    if not all(token in block for token in fields):
        raise ValueError("STOP static reuse scope M32-091")
    if entry.get("current_phase") in READER_GENERATION_PHASES:
        return guard_reader_generation(entry, checklist)
    parent = (566, observed["sha"], observed["pending_run"], None, observed["job"], observed["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-022 QUALIFIED_SCOPED", "R5_DISPOSABLE_PREOPEN_REFUSAL_ONLY", candidate["marker"],
               "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer", "R5 global NON PROVEN",
               "M32-091 ouverte", "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP", observed["descriptor_marker"],
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "WAL actif NON PROVEN/STOP",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#52152538095 PASS", "#161268161283", "#8132752864", "#52185522969 PENDING_UNQUALIFIED",
               "#161372782307", "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_COMMAND_JOURNAL_OFFLINE_NO_CONSOLE_PASS",
               "/".join(map(str, observed["handles"])), "/".join(map(str, observed["private_bytes"])))
    return parent, source, markers


def guard_reader_generation(entry, checklist):
    prior = {'sha': '0d592ee500f6eb4c17cc3865acb41a18a0ffc467',
     'run': 52185522969,
     'job': 161372782307,
     'handles': [239, 236, 236],
     'private_bytes': [25485312, 27176960, 25657344],
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8134549358}
    observed = {'sha': '842b359863c2b719a2aab3c68b040af2f7d2043b',
     'head': '925632e37283d15843a016f3c730e0f5035b2067',
     'run': 52185930361,
     'job': 161374120756,
     'steps': [41, 44, 70],
     'static_suite': 9,
     'descriptor_marker': 'M32_091_STATIC_DESCRIPTORS_CLOSED_ON_SUCCESS_AND_READ_ERROR_PASS',
     'chromium_per_mode': 119,
     'modes': ['vite', 'precompiled'],
     'pending_run': 52196347482,
     'pending_job': 161407619780,
     'journal': 8134549358,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED',
     'server_only': True,
     'cases': [1, 60, 119],
     'handles': [239, 236, 236],
     'private_bytes': [24555520, 24551424, 25157632],
     'delta_handles': -3,
     'delta_private_bytes': 602112}
    candidate = {'scope': 'P3_SAMPLE_READER_LOCAL_SESSION_AND_SINGLE_REQUEST_ONLY',
     'contract': 'e91d3677f77a85123466c97adb9def74c56803c1',
     'panel': 'fedadde866457241b8546f25bc81a37b1d8552bf',
     'golden': '4d43ce6f1559cda9b1c3576d588c87a0664cb57f',
     'marker': 'M32_068_WORKSHOP_EVENT_PAGES_FIXTURE_PASS',
     'steps': [35, 44],
     'shared_state': True,
     'single_use': True,
     'wire_format_changed': False,
     'new_standalone_tests': 0,
     'runtime_admission': False}
    if (entry.get("m32_566_postmain_observation") != prior
            or entry.get("m32_567_static_observation") != observed
            or entry.get("m32_068_reader_generation_candidate") != candidate):
        raise ValueError("STOP M32-068 reader generation drift")
    block = checklist.partition("- [ ] **M32-091**")[2].partition("\n- [")[0]
    reader = checklist.partition("- [ ] **M32-068**")[2].partition("\n- [")[0]
    required = (candidate["scope"], candidate["contract"], candidate["panel"], candidate["golden"],
                candidate["marker"], "OPEN_NOT_ACCEPTED", "Aucune liaison Tauri", "Aucun IPC writer")
    if not all(token in reader for token in required):
        raise ValueError("STOP M32-068 session binding scope")
    fields = ("M32_091_STATIC_HTTP_BUFFER_REUSE_PASS", "M32_CI_STATIC_HTTP_DIGEST_PASS", "OPEN_NOT_ACCEPTED",
              prior["sha"], "#52185522969 PASS", "#161372782307", "#8134549358", observed["head"],
              observed["descriptor_marker"], "#52185930361 PASS", "#161374120756",
              "#52196347482 PENDING_UNQUALIFIED", "M32_091_STATIC_HTTP_DRAIN_AND_EXIT_PASS",
              "M32_SECURITY_PREFLIGHT_STOP", "−3 handles et +602112 octets")
    if not all(token in block for token in fields):
        raise ValueError("STOP static HTTP observation M32-091")
    if entry.get("current_phase") in (EVIDENCE_REVIEW_PHASE, CLOSE_REVIEW_PHASE, *SAMPLE_INDEX_PHASES):
        return guard_evidence_review(entry, checklist)
    parent = (567, observed["sha"], observed["pending_run"], None, observed["job"], observed["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-022 QUALIFIED_SCOPED", "R5_DISPOSABLE_PREOPEN_REFUSAL_ONLY", candidate["marker"],
               "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer", "R5 global NON PROVEN",
               "M32-091 ouverte", "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP", observed["descriptor_marker"],
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "WAL actif NON PROVEN/STOP",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#52185522969 PASS", "#161374120756", "#8134549358", "#52196347482 PENDING_UNQUALIFIED",
               "#161407619780", "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_COMMAND_JOURNAL_OFFLINE_NO_CONSOLE_PASS", "M32_091_STATIC_HTTP_BUFFER_REUSE_PASS",
               "/".join(map(str, observed["handles"])), "/".join(map(str, observed["private_bytes"])))
    return parent, source, markers


def guard_evidence_review(entry, checklist):
    prior = {'sha': '842b359863c2b719a2aab3c68b040af2f7d2043b',
     'run': 52196347482,
     'job': 161407619780,
     'handles': [239, 236, 236],
     'private_bytes': [24162304, 24846336, 25513984],
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8136021420}
    observed = {'sha': 'f256d3747bfa70183ccba55d0700bcc0e78b2d6d',
     'head': '408d99392077e49beaa0e1f28b42d87eae09491c',
     'run': 52196857811,
     'job': 161409238583,
     'reader_marker': 'M32_068_WORKSHOP_EVENT_PAGES_FIXTURE_PASS',
     'steps': [35, 41, 44, 55, 70, 75, 85],
     'static_suite': 9,
     'descriptor_marker': 'M32_091_STATIC_DESCRIPTORS_CLOSED_ON_SUCCESS_AND_READ_ERROR_PASS',
     'chromium_per_mode': 119,
     'modes': ['vite', 'precompiled'],
     'pending_run': 52205264551,
     'pending_job': 161436188793,
     'journal': 8136021420,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED',
     'server_only': True,
     'cases': [1, 60, 119],
     'handles': [239, 236, 236],
     'private_bytes': [24162304, 24182784, 24805376],
     'delta_handles': -3,
     'delta_private_bytes': 643072}
    candidate = {'scope': 'R1_R8_RECORDED_CASES_ONLY',
     'report': 'docs/qualification/M3_2_M32_030_R1_R8_EVIDENCE_REVIEW_20261228.md',
     'sha256': '4bd5f5644fae90c199725362526b7e405f72aa4bae0f57ce8762fa915549ff40',
     'steps': [55, 75, 85],
     'runs': [52196347482, 52196857811],
     'associations': 58,
     'unique_cases': 44,
     'counts': [40, 1, 3],
     'sources': 12,
     'changed_files': 6,
     'changed_case_links': ['020', '023'],
     'independent_review': False,
     'r7_durable_provenance': False,
     'writer_admitted': False}
    if (entry.get("m32_567_postmain_observation") != prior
            or entry.get("m32_568_static_observation") != observed
            or entry.get("m32_030_review_candidate") != candidate):
        raise ValueError("STOP M32-030 evidence review drift")
    block = checklist.partition("- [ ] **M32-091**")[2].partition("\n- [")[0]
    reader = checklist.partition("- [ ] **M32-068**")[2].partition("\n- [")[0]
    if not all(token in reader for token in (observed["reader_marker"], "#52196857811 PASS", "P3b 4/4",
                                               "OPEN_NOT_ACCEPTED", "Aucune liaison Tauri", "Aucun IPC writer")):
        raise ValueError("STOP M32-068 session binding scope")
    import hashlib
    report = (ROOT / candidate["report"]).read_text(encoding="utf-8")
    review = checklist.partition("- [ ] **M32-030**")[2].partition("\n- [")[0]
    required = (candidate["scope"], Path(candidate["report"]).name, "OPEN_NOT_ACCEPTED",
                "44 noms distincts", "R7 sans preuve durable du prédécesseur", "Revue indépendante manquante")
    if (hashlib.sha256(report.encode("utf-8")).hexdigest() != candidate["sha256"]
            or not all(token in review for token in required)
            or not all(f"- [ ] **M32-{n}**" in checklist for n in ("025", "026", "027", "030", "031"))):
        raise ValueError("STOP M32-030 R1-R8 review scope")
    fields = ("M32_091_STATIC_HTTP_BUFFER_REUSE_PASS", "M32_CI_STATIC_HTTP_DIGEST_PASS", "OPEN_NOT_ACCEPTED",
              prior["sha"], "#52196347482 PASS", "#161407619780", "#8136021420", observed["head"],
              observed["descriptor_marker"], "#52196857811 PASS", "#161409238583",
              "#52205264551 PENDING_UNQUALIFIED", "M32_091_STATIC_HTTP_DRAIN_AND_EXIT_PASS",
              "M32_SECURITY_PREFLIGHT_STOP", "−3 handles et +643072 octets")
    if not all(token in block for token in fields):
        raise ValueError("STOP static HTTP observation M32-091")
    if entry.get("current_phase") in (CLOSE_REVIEW_PHASE, *SAMPLE_INDEX_PHASES):
        return guard_close_review(entry, checklist)
    parent = (568, observed["sha"], observed["pending_run"], None, observed["job"], observed["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-030 ouverte", "Revue indépendante manquante", "M32-022 QUALIFIED_SCOPED", "R5_DISPOSABLE_PREOPEN_REFUSAL_ONLY", observed["reader_marker"],
               "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer", "R5 global NON PROVEN",
               "M32-091 ouverte", "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP", observed["descriptor_marker"],
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "WAL actif NON PROVEN/STOP",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#52196347482 PASS", "#161409238583", "#8136021420", "#52205264551 PENDING_UNQUALIFIED",
               "#161436188793", "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_COMMAND_JOURNAL_OFFLINE_NO_CONSOLE_PASS", "M32_091_STATIC_HTTP_BUFFER_REUSE_PASS",
               "/".join(map(str, observed["handles"])), "/".join(map(str, observed["private_bytes"])))
    return parent, source, markers


def guard_close_review(entry, checklist):
    import hashlib
    prior = {'sha': 'f256d3747bfa70183ccba55d0700bcc0e78b2d6d',
     'run': 52205264551,
     'job': 161436188793,
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8138373288}
    observed = {'sha': '60baf5830e3fe5009fe4a1e7b8112bb763d7c62b',
     'head': '0ff87093025ec38e72dc39ec496333a4603d2813',
     'run': 52205943770,
     'job': 161438367818,
     'steps': [55, 75, 85],
     'named_cases': [40, 1, 3],
     'pending_run': 52219866296,
     'pending_job': 161483009546,
     'journal': 8138373288}
    candidate = {'scope': 'R7_DOCUMENTARY_REVIEW_ONLY',
     'report': 'docs/qualification/M3_2_M32_025_R7_CLOSE_PROVENANCE_20261228.md',
     'sha256': '38987c802232b0ea16862a0e4fb14db98031fbcbc793e21e355c857ad8e025da',
     'step': 55,
     'runs': [52205264551, 52205943770],
     'named_cases': 5,
     'refusal_after_final_close_observed': False,
     'durable_predecessor_proven': False,
     'recovery_authorized': False,
     'runtime_admission': False}
    if (entry.get("m32_568_postmain_observation") != prior
            or entry.get("m32_569_review_observation") != observed
            or entry.get("m32_025_provenance_design") != candidate):
        raise ValueError("STOP M32-025 R7 observation drift")
    report = ROOT / candidate["report"]
    if hashlib.sha256(report.read_text(encoding="utf-8").encode("utf-8")).hexdigest() != candidate["sha256"]:
        raise ValueError("STOP M32-025 R7 provenance report drift")
    for task, limit in (("025", "le seul refus précède la fermeture finale"),
                        ("026", "Les interruptions internes aux opérations restent hors preuve"),
                        ("027", "aucune autorisation de récupération"),
                        ("030", "Les cinq cas étudiés sont inclus dans les 44 cas du dossier")):
        note = checklist.partition(f"- [ ] **M32-{task}**")[2].split("\n", 2)
        if len(note) < 2 or not all(t in note[1] for t in (report.name, "OPEN_NOT_ACCEPTED", limit)):
            raise ValueError("STOP R7 review scope M32-" + task)
    if entry.get("current_phase") in SAMPLE_INDEX_PHASES:
        return guard_sample_index(entry, checklist)
    parent = (569, observed["sha"], observed["pending_run"], None, observed["job"], observed["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-025 à 027 ouvertes", "M32-030 ouverte", "Revue indépendante manquante",
               "le refus précède la fermeture finale", "Aucune preuve durable du prédécesseur",
               "M32-022 QUALIFIED_SCOPED", "R5_DISPOSABLE_PREOPEN_REFUSAL_ONLY", "R5 global NON PROVEN",
               "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "WAL actif NON PROVEN/STOP",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer", "M32-091 ouverte",
               "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT",
               "Aucun lancement Tauri", prior["sha"], "#52205264551 PASS", "#161436188793",
               "#161438367818", "#8138373288", "#52219866296 PENDING_UNQUALIFIED", "#161483009546",
               "44 cas nommés aux étapes 55/75/85")
    return parent, source, markers


def guard_sample_index(entry, checklist):
    prior = {'sha': '60baf5830e3fe5009fe4a1e7b8112bb763d7c62b',
     'run': 52219866296,
     'job': 161483009546,
     'handles': [239, 236, 236],
     'private_bytes': [24215552, 24424448, 24879104],
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8147201407}
    observed = {'sha': 'fc9b4f4868f82337d5d1eeca74129089207bfca7',
     'head': '0a75e9b0255ec31501dfee9376c55b9400e63fa8',
     'run': 52220579675,
     'job': 161485303648,
     'steps': [35, 41, 44, 55, 70, 75, 85],
     'r7_cases': 5,
     'static_suite': 9,
     'descriptor_marker': 'M32_091_STATIC_DESCRIPTORS_CLOSED_ON_SUCCESS_AND_READ_ERROR_PASS',
     'chromium_per_mode': 119,
     'modes': ['vite', 'precompiled'],
     'pending_run': 52275514609,
     'pending_job': 161662652194,
     'journal': 8147201407,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED',
     'server_only': True,
     'cases': [1, 60, 119],
     'handles': [239, 236, 236],
     'private_bytes': [24301568, 24662016, 24780800],
     'delta_handles': -3,
     'delta_private_bytes': 479232}
    candidate = {'scope': 'P3_BOUNDED_EVENT_INDEX_FIXTURE_ONLY',
     'contract': 'e3f004fb6cbbcb999f8664209d3cf81cf79c4121',
     'panel': '47010ffca4710ec9feb32477ae8c44d308633c40',
     'golden': '3c9fac7b56a5a9c3036fd36b119595548766e500',
     'marker': 'M32_068_WORKSHOP_EVENT_PAGES_FIXTURE_PASS',
     'steps': [35, 44],
     'max_samples': 512,
     'max_page': 32,
     'lazy_binding': True,
     'strict_upper_bound': True,
     'wire_format_changed': False,
     'new_standalone_tests': 0,
     'runtime_admission': False}
    if (entry.get("m32_569_postmain_observation") != prior
            or entry.get("m32_570_static_observation") != observed
            or entry.get("m32_068_sample_index_candidate") != candidate):
        raise ValueError("STOP M32-068 sample index drift")
    block = checklist.partition("- [ ] **M32-091**")[2].partition("\n- [")[0]
    reader = checklist.partition("- [ ] **M32-068**")[2].partition("\n- [")[0]
    required = (candidate["scope"], candidate["contract"], candidate["panel"], candidate["golden"],
                candidate["marker"], "512 événements", "32 résultats", "OPEN_NOT_ACCEPTED", "Aucune liaison Tauri", "Aucun IPC writer")
    if not all(token in reader for token in required):
        raise ValueError("STOP M32-068 sample index scope")
    r7 = checklist.partition("- [ ] **M32-025**")[2].partition("\n- [")[0]
    if "Les cinq cas R7 de l’étape 55 sont confirmés" not in r7:
        raise ValueError("STOP M32-025 R7 observation")
    fields = ("M32_091_STATIC_HTTP_BUFFER_REUSE_PASS", "M32_CI_STATIC_HTTP_DIGEST_PASS", "OPEN_NOT_ACCEPTED",
              prior["sha"], "#52219866296 PASS", "#161483009546", "#8147201407", observed["head"],
              observed["descriptor_marker"], "#52220579675 PASS", "#161485303648",
              "#52275514609 PENDING_UNQUALIFIED", "M32_091_STATIC_HTTP_DRAIN_AND_EXIT_PASS",
              "M32_SECURITY_PREFLIGHT_STOP", "−3 handles et +479232 octets")
    if not all(token in block for token in fields):
        raise ValueError("STOP static HTTP observation M32-091")
    if entry.get("current_phase") in (PANEL_CANCEL_PHASE, *REVIEW_PHASES):
        return guard_panel_cancel(entry, checklist)
    parent = (570, observed["sha"], observed["pending_run"], None, observed["job"], observed["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-022 QUALIFIED_SCOPED", "R5_DISPOSABLE_PREOPEN_REFUSAL_ONLY", candidate["marker"],
               "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer", "R5 global NON PROVEN",
               "M32-091 ouverte", "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP", observed["descriptor_marker"],
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "WAL actif NON PROVEN/STOP",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#52219866296 PASS", "#161485303648", "#8147201407", "#52275514609 PENDING_UNQUALIFIED",
               "#161662652194", "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_COMMAND_JOURNAL_OFFLINE_NO_CONSOLE_PASS", "M32_091_STATIC_HTTP_BUFFER_REUSE_PASS",
               "/".join(map(str, observed["handles"])), "/".join(map(str, observed["private_bytes"])))
    return parent, source, markers


def guard_panel_cancel(entry, checklist):
    prior = {'sha': 'fc9b4f4868f82337d5d1eeca74129089207bfca7',
     'run': 52275514609,
     'job': 161662652194,
     'handles': [239, 236, 236],
     'private_bytes': [24092672, 23924736, 24567808],
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8151161728}
    observed = {'sha': 'a0705eae156203999299885e93664341605f2c91',
     'head': 'a61d71324916eac0ead69e4efb6185af149dd2e4',
     'run': 52276156044,
     'job': 161664851027,
     'steps': [35, 41, 44, 55, 70, 75, 85],
     'r7_cases': 5,
     'static_suite': 9,
     'descriptor_marker': 'M32_091_STATIC_DESCRIPTORS_CLOSED_ON_SUCCESS_AND_READ_ERROR_PASS',
     'chromium_per_mode': 119,
     'modes': ['vite', 'precompiled'],
     'pending_run': 52300881900,
     'pending_job': 161747196122,
     'journal': 8151161728,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED',
     'server_only': True,
     'cases': [1, 60, 119],
     'handles': [239, 236, 236],
     'private_bytes': [24444928, 24453120, 25063424],
     'delta_handles': -3,
     'delta_private_bytes': 618496}
    candidate = {'scope': 'P3_PANEL_READ_CANCELLATION_FIXTURE_ONLY',
     'contract': 'ced0375c81d868cb902ae7cceec0cdbcdaeb4c8d',
     'panel': 'e2c611fc4b2845491e1c7eab1e65afdc4be426ba',
     'golden': '9d1e2aded480293f1f41dd00efb15ed4bfcf1508',
     'marker': 'M32_068_WORKSHOP_EVENT_PAGES_FIXTURE_PASS',
     'steps': [35, 44],
     'abort_on_unmount': True,
     'release_reservation': True,
     'forward_abort_reason': False,
     'wire_format_changed': False,
     'new_standalone_tests': 0,
     'runtime_admission': False}
    if (entry.get("m32_570_postmain_observation") != prior
            or entry.get("m32_571_static_observation") != observed
            or entry.get("m32_068_panel_cancel_candidate") != candidate):
        raise ValueError("STOP M32-068 panel cancellation drift")
    block = checklist.partition("- [ ] **M32-091**")[2].partition("\n- [")[0]
    reader = checklist.partition("- [ ] **M32-068**")[2].partition("\n- [")[0]
    required = (candidate["scope"], candidate["contract"], candidate["panel"], candidate["golden"],
                candidate["marker"], "Au démontage du panneau fictif", "sans le motif privé", "OPEN_NOT_ACCEPTED", "Aucune liaison Tauri", "Aucun IPC writer")
    if not all(token in reader for token in required):
        raise ValueError("STOP M32-068 panel cancellation scope")
    fields = ("M32_091_STATIC_HTTP_BUFFER_REUSE_PASS", "M32_CI_STATIC_HTTP_DIGEST_PASS", "OPEN_NOT_ACCEPTED",
              prior["sha"], "#52275514609 PASS", "#161662652194", "#8151161728", observed["head"],
              observed["descriptor_marker"], "#52276156044 PASS", "#161664851027",
              "#52300881900 PENDING_UNQUALIFIED", "M32_091_STATIC_HTTP_DRAIN_AND_EXIT_PASS",
              "M32_SECURITY_PREFLIGHT_STOP", "−3 handles et +618496 octets", "Aucun relevé du tas React")
    if not all(token in block for token in fields):
        raise ValueError("STOP static HTTP observation M32-091")
    if entry.get("current_phase") in REVIEW_PHASES:
        return guard_policy_decision(entry, checklist)
    parent = (571, observed["sha"], observed["pending_run"], None, observed["job"], observed["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-022 QUALIFIED_SCOPED", "R5_DISPOSABLE_PREOPEN_REFUSAL_ONLY", candidate["marker"],
               "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer", "R5 global NON PROVEN",
               "M32-091 ouverte", "connect-src 'none'", "M32_SECURITY_PREFLIGHT_STOP", observed["descriptor_marker"],
               "M32-052 QUALIFIED_SCOPED", "M32-021 QUALIFIED_SCOPED", "WAL actif NON PROVEN/STOP",
               "M32-025 ouverte", "Historique réel non authentifié", "Aucune récupération",
               "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucun lancement Tauri",
               "#52275514609 PASS", "#161664851027", "#8151161728", "#52300881900 PENDING_UNQUALIFIED",
               "#161747196122", "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_COMMAND_JOURNAL_OFFLINE_NO_CONSOLE_PASS", "M32_091_STATIC_HTTP_BUFFER_REUSE_PASS",
               "/".join(map(str, observed["handles"])), "/".join(map(str, observed["private_bytes"])))
    return parent, source, markers


def guard_policy_decision(entry, checklist):
    prior = {'sha': 'a0705eae156203999299885e93664341605f2c91',
     'run': 52300881900,
     'job': 161747196122,
     'handles': [239, 236, 236],
     'private_bytes': [24268800, 24788992, 24813568],
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8154771455}
    observed = {'sha': 'fef2dbc68a80ab351a10ed23a42c8f10671b89fa',
     'head': '4b8a2711a3dfdef8b7efbb0a479083dbbefac8b2',
     'run': 52301428556,
     'job': 161749024656,
     'steps': [35, 41, 44, 55, 70, 75, 85],
     'r7_cases': 5,
     'static_suite': 9,
     'descriptor_marker': 'M32_091_STATIC_DESCRIPTORS_CLOSED_ON_SUCCESS_AND_READ_ERROR_PASS',
     'chromium_per_mode': 119,
     'modes': ['vite', 'precompiled'],
     'pending_run': 52323386173,
     'pending_job': 161823544871,
     'journal': 8154771455,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED',
     'server_only': True,
     'cases': [1, 60, 119],
     'handles': [238, 236, 236],
     'private_bytes': [24199168, 24035328, 24850432],
     'delta_handles': -2,
     'delta_private_bytes': 651264}
    failed = {'head': '3bb493adcd84acee9c68bf507c7a8a856c06f7fd',
     'run': 52324419056,
     'job': 161827099408,
     'step': 32,
     'status': 'FAILURE',
     'test': 'test_open_never_receives_a_false_proof'}
    proof = qualification_038(checklist)
    remaining = (8, 25, 26, 27, *range(30, 37), *range(39, 49), 67, 68, 77, 85,
                 *range(87, 92), *range(97, 101), 102, 103)
    if entry.get("current_phase") in G2D_REVIEW_PHASES:
        review = qualification_041(checklist)
        if review is None or entry.get("m32_041_review") != review:
            raise ValueError("STOP M32-041 missing refusal")
        remaining = tuple(number for number in remaining if number != 41)
    if (proof is None or entry.get("m32_038_policy_qualification") != proof
            or entry.get("m32_573_failed_ci") != failed
            or failed["run"] not in entry.get("prior_failed_ci_runs", [])
            or entry.get("m32_571_postmain_observation") != prior
            or entry.get("m32_572_static_observation") != observed
            or any(f"- [ ] **M32-{n:03d}**" not in checklist for n in remaining)):
        raise ValueError("STOP M32-038 qualification phase promotion")
    block = checklist.partition("- [ ] **M32-091**")[2].partition("\n- [")[0]
    if not all(t in block for t in (prior["sha"], observed["head"], "−2 handles et +651264 octets",
                                    "M32_091_STATIC_HTTP_DRAIN_AND_EXIT_PASS", "M32_SECURITY_PREFLIGHT_STOP")):
        raise ValueError("STOP M32-091 observation drift")
    qualified = proof["qualification"]
    post = qualified["postmain"]
    if (entry.get("m32_038_status") != proof["status"]
            or entry.get("m32_038_qualified_postmain") != post
            or entry.get("m32_573_observation") != qualified
            or 52358429990 not in entry.get("prior_failed_ci_runs", [])):
        raise ValueError("STOP M32-038 exact postmain qualification drift")
    review = {'report': 'docs/qualification/M3_2_M32_025_026_030_R7_R9_PHASE_EVIDENCE_20261228.md',
     'sha256': 'b03610ed8c8e98cbd96a55e872df1416388b3616214463213d7ed8f652eaec15',
     'steps': {'55': 43, '75': 1, '85': 3},
     'files': 13,
     'distinct_cases': 47,
     'parent_tests': 3,
     'phase_labels': 6,
     'sql_branches': 4,
     'internal_interruption_proven': False,
     'durable_provenance': False,
     'independent_review': False,
     'writer_admission': False,
     'runtime_admission': False}
    report = ROOT / review["report"]
    if (entry.get("m32_025_026_030_review") != review
            or hashlib.sha256(report.read_text(encoding="utf-8").encode("utf-8")).hexdigest() != review["sha256"]
            or any(report.name not in checklist.partition(f"- [ ] **M32-{n:03d}**")[2].partition("\n- [")[0]
                   for n in (25, 26, 30))):
        raise ValueError("STOP M32-025/026/030 evidence drift")
    if entry.get("current_phase") in (RENDERER_PHASE, RELEASE_PHASE, HISTORY_MANUAL_PHASE, BOUNDED_UTF8_PHASE, LAST_SESSION_PHASE, R7_TARGETS_PHASE, CONNECT_AUDIT_PHASE, P2B_AFTER_581_PHASE, P2B_OUTCOME_PHASE, P2B_COMMIT_REPLY_PHASE, PASSIVE_READER_PHASE, IDLE_CLOSE_PHASE, BUSY_SUCCESSOR_PHASE, SESSION_EVIDENCE_PHASE, ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_renderer_samples(entry, checklist)
    parent = (573, post["sha"], post["run"], post["job"], qualified["job"], post["journal"])
    source = (qualified["head"], qualified["run"])
    markers = ("M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", proof["historical"], "M32-022 QUALIFIED_SCOPED", "R5 global NON PROVEN",
               "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite", "R1 global NON PROVEN",
               "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer", "M32-091 ouverte",
               "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT",
               "Aucune récupération", "Aucun lancement Tauri", "M32-025 ouverte", "47 noms distincts",
               "#161955631419", "#8162114658", "#52366917453 PASS", "#161972841021",
               "M32-026 et M32-030 ouvertes", "Aucune interruption interne attestée",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "239/236/236", "24358912/24805376/25022464")
    return parent, source, markers


def guard_renderer_samples(entry, checklist):
    observed = {'sha': '0eeafdc32d054c02267be553f67149ce4976e59f',
     'head': 'fa65088fe8afb3bb3645f56366772de742b013a7',
     'run': 52371702773,
     'job': 161989307211,
     'steps': [31, 32, 33, 34, 35, 41, 44, 55, 70, 75, 85],
     'tree': '423696193a5ee8844e06908188e993c7e266d494',
     'r1_r8_distinct_names': 47,
     'handles': [239, 236, 236],
     'private_bytes': [24723456, 24875008, 25272320],
     'pending_run': 52439235851,
     'pending_job': 162217876760,
     'journal': 8172697736,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED'}
    post = {'sha': '0eeafdc32d054c02267be553f67149ce4976e59f',
     'run': 52439235851,
     'job': 162217876760,
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8176919507,
     'handles': [239, 236, 236],
     'private_bytes': [24363008, 24379392, 24453120],
     'r1_r8_distinct_names': 47}
    failure = {'head': '6a00fca4ce493f4764686ec24f95681655289784',
     'run': 52439868891,
     'job': 162219978614,
     'status': 'FAILURE',
     'step': 44,
     'case': 84,
     'mode': 'vite',
     'page_errors': 0,
     'network_violations': 0,
     'stage_identified': False,
     'accepted_samples': 0}
    candidate = {'scope': 'CHROMIUM_P3_OFFLINE_RENDERER_COUNTERS_ONLY',
     'driver': '83e063814531327c7a8ee6659055f98b0dad1ec8',
     'marker': 'M32_091_P3_RENDERER_SAMPLES',
     'case': 84,
     'stages': ['initial', 'paged', 'closed', 'reset'],
     'modes': ['vite', 'precompiled'],
     'counters': ['usedSize', 'totalSize', 'documents', 'nodes', 'jsEventListeners'],
     'new_scenarios': 0,
     'stability_proven': False,
     'runtime_admission': False,
     'source': 'Performance.getMetrics',
     'reads_per_stage': 1}
    if (entry.get("m32_574_observation") != observed
            or entry.get("m32_574_postmain_observation") != post
            or entry.get("m32_575_renderer_failure") != failure
            or failure["run"] not in entry.get("prior_failed_ci_runs", [])
            or entry.get("m32_091_renderer_candidate") != candidate):
        raise ValueError("STOP M32-091 renderer observation drift")
    block = checklist.partition("- [ ] **M32-091**")[2].partition("\n- [")[0]
    fields = (candidate["scope"], candidate["driver"], candidate["marker"], "OPEN_NOT_ACCEPTED",
              "Aucun scénario ajouté", "initial, paged, closed et reset", observed["head"],
              observed["sha"], "#52439235851 PENDING_UNQUALIFIED", "#8172697736",
              "#52439235851 PASS", "#8176919507", failure["head"], "#52439868891 FAIL",
              candidate["source"], "Aucun relevé mémoire admis")
    if not all(token in block for token in fields):
        raise ValueError("STOP M32-091 renderer scope")
    if entry.get("current_phase") in (RELEASE_PHASE, HISTORY_MANUAL_PHASE, BOUNDED_UTF8_PHASE, LAST_SESSION_PHASE, R7_TARGETS_PHASE, CONNECT_AUDIT_PHASE, P2B_AFTER_581_PHASE, P2B_OUTCOME_PHASE, P2B_COMMIT_REPLY_PHASE, PASSIVE_READER_PHASE, IDLE_CLOSE_PHASE, BUSY_SUCCESSOR_PHASE, SESSION_EVIDENCE_PHASE, ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_release_wait(entry, checklist)
    parent = (574, post["sha"], post["run"], post["job"], observed["job"], post["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", candidate["marker"], "#161989307211",
               "#8176919507", "#52439235851 PASS", "#162217876760", "#52439868891 FAIL",
               candidate["source"], "Aucun relevé recevable",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "/".join(map(str, observed["handles"])), "/".join(map(str, observed["private_bytes"])))
    return parent, source, markers


def guard_release_wait(entry, checklist):
    observed = {'sha': 'ede3c6979505ba5fab229d41a60a9cd71ab0cb78',
     'head': '468a2b08c8e61aee4a4750c1676bb4fe4e120556',
     'run': 52466130934,
     'job': 162306472520,
     'steps': [31, 32, 33, 34, 35, 41, 44, 55, 70, 75, 85],
     'tree': 'c1103f5a6ba1261e40401ad540d158b96f10f720',
     'r1_r8_distinct_names': 47,
     'handles': [239, 236, 236],
     'private_bytes': [24489984, 24322048, 24793088],
     'pending_run': 52514197983,
     'pending_job': 162467172416,
     'journal': 8184488604,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED',
     'renderer': {'vite': [{'stage': 'initial',
                            'usedSize': 79821812,
                            'totalSize': 125267968,
                            'documents': 5,
                            'nodes': 6577,
                            'jsEventListeners': 765},
                           {'stage': 'paged',
                            'usedSize': 77882940,
                            'totalSize': 127172608,
                            'documents': 5,
                            'nodes': 6927,
                            'jsEventListeners': 828},
                           {'stage': 'closed',
                            'usedSize': 80111880,
                            'totalSize': 127172608,
                            'documents': 5,
                            'nodes': 6931,
                            'jsEventListeners': 830},
                           {'stage': 'reset',
                            'usedSize': 83852652,
                            'totalSize': 127172608,
                            'documents': 5,
                            'nodes': 6948,
                            'jsEventListeners': 835}],
                  'precompiled': [{'stage': 'initial',
                                   'usedSize': 76335056,
                                   'totalSize': 97353728,
                                   'documents': 5,
                                   'nodes': 6573,
                                   'jsEventListeners': 741},
                                  {'stage': 'paged',
                                   'usedSize': 86271516,
                                   'totalSize': 107122688,
                                   'documents': 5,
                                   'nodes': 6923,
                                   'jsEventListeners': 804},
                                  {'stage': 'closed',
                                   'usedSize': 87415412,
                                   'totalSize': 108433408,
                                   'documents': 5,
                                   'nodes': 6927,
                                   'jsEventListeners': 806},
                                  {'stage': 'reset',
                                   'usedSize': 63784764,
                                   'totalSize': 108433408,
                                   'documents': 5,
                                   'nodes': 6944,
                                   'jsEventListeners': 811}]}}
    candidate = {'scope': 'P3_FICTIONAL_READ_RELEASE_ON_REVOCATION_ONLY',
     'contract': '2827b579a4f57be6dc35bfb7a2297c9e8f716382',
     'p3b': 'b3d613ae686d4563a9b56917c6835c10bce9c440',
     'new_scenarios': 0,
     'stability_proven': False,
     'runtime_admission': False}
    if (entry.get("m32_575_observation") != observed
            or entry.get("m32_068_091_release_candidate") != candidate):
        raise ValueError("STOP M32-068/091 release evidence drift")
    for number, fields in (
        ("068", (candidate["scope"], candidate["contract"], candidate["p3b"], "Aucun scénario ajouté")),
        ("091", (observed["head"], observed["sha"], "#52514197983 PENDING_UNQUALIFIED",
                 "#8184488604", "M32_091_P3_RENDERER_SAMPLES", "aucune conclusion de fuite"))):
        block = checklist.partition(f"- [ ] **M32-{number}**")[2].partition("\n- [")[0]
        if not all(token in block for token in (*fields, "OPEN_NOT_ACCEPTED")):
            raise ValueError("STOP P3 release scope")
    if entry.get("current_phase") in (HISTORY_MANUAL_PHASE, BOUNDED_UTF8_PHASE, LAST_SESSION_PHASE, R7_TARGETS_PHASE, CONNECT_AUDIT_PHASE, P2B_AFTER_581_PHASE, P2B_OUTCOME_PHASE, P2B_COMMIT_REPLY_PHASE, PASSIVE_READER_PHASE, IDLE_CLOSE_PHASE, BUSY_SUCCESSOR_PHASE, SESSION_EVIDENCE_PHASE, ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_history_manual(entry, checklist)
    parent = (575, observed["sha"], observed["pending_run"], None, observed["job"], observed["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "M32_091_P3_RENDERER_SAMPLES", "#162306472520",
               "#8184488604", "#52514197983 PENDING_UNQUALIFIED", "#162467172416",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "/".join(map(str, observed["handles"])), "/".join(map(str, observed["private_bytes"])))
    return parent, source, markers


def guard_history_manual(entry, checklist):
    def samples(vite, precompiled):
        keys = ("usedSize", "totalSize", "documents", "nodes", "jsEventListeners")
        stages = ("initial", "paged", "closed", "reset")
        return {mode: [dict(stage=stage, **dict(zip(keys, row))) for stage, row in zip(stages, rows)]
                for mode, rows in (("vite", vite), ("precompiled", precompiled))}

    post = {'sha': 'ede3c6979505ba5fab229d41a60a9cd71ab0cb78',
     'run': 52514197983,
     'job': 162467172416,
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8187678879,
     'r1_r8_distinct_names': 47,
     'handles': [239, 236, 236],
     'private_bytes': [24399872, 24604672, 24702976],
     'renderer': samples(
         [(88077940, 124481536, 3, 3889, 446), (79564052, 125337600, 1, 1578, 243), (81786368, 125337600, 1, 1582, 245), (85535532, 125337600, 1, 1599, 250)],
         [(71020888, 96829440, 3, 4648, 454), (80959496, 104763392, 3, 4998, 517), (82099364, 105811968, 3, 5002, 519), (83856864, 107646976, 3, 5019, 524)])}
    observed = {'sha': 'bb2c1f8aae99e7d40c3b3664da669bfeced18469',
     'head': 'c6319789a337e15a847745f83c893afb41e2be7d',
     'run': 52514925694,
     'job': 162469614464,
     'steps': [31, 32, 33, 34, 35, 41, 44, 55, 70, 75, 85],
     'tree': '1042b6f0948c2f3eceb697c78d8479a7de602e77',
     'r1_r8_distinct_names': 47,
     'handles': [239, 236, 236],
     'private_bytes': [24129536, 24633344, 24608768],
     'pending_run': 52534461136,
     'pending_job': 162536024697,
     'journal': 8187678879,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED',
     'renderer': samples(
         [(63059412, 125267968, 1, 1990, 204), (84461032, 125599744, 1, 2340, 267), (86686704, 125599744, 1, 2344, 269), (64330860, 125861888, 1, 2361, 274)],
         [(57918428, 117800960, 1, 1988, 196), (67861060, 118394880, 1, 2338, 259), (68997420, 118394880, 1, 2342, 261), (70756668, 118394880, 1, 2359, 266)])}
    candidate = {'scope': 'CHROMIUM_LOADED_HISTORY_MANUAL_OFFLINE_ONLY',
     'driver': '0df789c1af67059b726b89532e13c6fd69795d9e',
     'cases': [111, 112],
     'marker': 'M32_091_HISTORY_AND_MANUAL_OFFLINE_NO_CONSOLE_PASS',
     'new_scenarios': 0,
     'stability_proven': False,
     'runtime_admission': False}
    if (entry.get("m32_575_postmain_observation") != post
            or entry.get("m32_576_observation") != observed
            or entry.get("m32_091_history_manual_candidate") != candidate):
        raise ValueError("STOP M32-091 history and manual observation drift")
    block = checklist.partition("- [ ] **M32-091**")[2].partition("\n- [")[0]
    fields = (candidate["scope"], candidate["driver"], candidate["marker"], "OPEN_NOT_ACCEPTED",
              "Aucun scénario ajouté", post["sha"], "#52514197983 PASS", observed["head"],
              observed["sha"], "#52534461136 PENDING_UNQUALIFIED", "#8187678879")
    if not all(token in block for token in fields):
        raise ValueError("STOP M32-091 history and manual scope")
    if entry.get("current_phase") in (BOUNDED_UTF8_PHASE, LAST_SESSION_PHASE, R7_TARGETS_PHASE, CONNECT_AUDIT_PHASE, P2B_AFTER_581_PHASE, P2B_OUTCOME_PHASE, P2B_COMMIT_REPLY_PHASE, PASSIVE_READER_PHASE, IDLE_CLOSE_PHASE, BUSY_SUCCESSOR_PHASE, SESSION_EVIDENCE_PHASE, ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_bounded_utf8(entry, checklist)
    parent = (576, observed["sha"], observed["pending_run"], None, observed["job"], observed["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "M32_091_P3_RENDERER_SAMPLES", "#162469614464",
               "#8187678879", "#52534461136 PENDING_UNQUALIFIED", "#162536024697",
               "#52514197983 PASS", "#162467172416", candidate["marker"],
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "/".join(map(str, observed["handles"])), "/".join(map(str, observed["private_bytes"])))
    return parent, source, markers


def guard_bounded_utf8(entry, checklist):
    def samples(vite, precompiled):
        keys = ("usedSize", "totalSize", "documents", "nodes", "jsEventListeners")
        stages = ("initial", "paged", "closed", "reset")
        return {mode: [dict(stage=stage, **dict(zip(keys, row))) for stage, row in zip(stages, rows)]
                for mode, rows in (("vite", vite), ("precompiled", precompiled))}

    post = {'sha': 'bb2c1f8aae99e7d40c3b3664da669bfeced18469',
     'run': 52534461136,
     'job': 162536024697,
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8208448030,
     'r1_r8_distinct_names': 47,
     'handles': [239, 236, 236],
     'private_bytes': [24158208, 23994368, 23801856],
     'renderer': samples(
         [(79774628, 123432960, 5, 6577, 765), (77894428, 126124032, 5, 6927, 828), (80110588, 126124032, 5, 6931, 830), (83852468, 126124032, 5, 6948, 835)],
         [(75940400, 99713024, 5, 6573, 741), (85868528, 109219840, 5, 6923, 804), (87005628, 110530560, 5, 6927, 806), (62775600, 111579136, 5, 6944, 811)])}
    observed = {'sha': '7052084285e94974b7057d56a92008f771fed1f6',
     'head': 'c77c89d3613f314fe63e4f1f4544b473269f1694',
     'run': 52535174310,
     'job': 162538495294,
     'steps': [31, 32, 33, 34, 35, 41, 44, 55, 70, 75, 85],
     'tree': 'd2ee885cb3840b90ceb557c927ef859a06e0899c',
     'r1_r8_distinct_names': 47,
     'handles': [239, 236, 236],
     'private_bytes': [24203264, 24674304, 25251840],
     'pending_run': 52669826630,
     'pending_job': 162998124034,
     'journal': 8208448030,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED',
     'renderer': samples(
         [(63060276, 124743680, 1, 1990, 204), (84462564, 125337600, 1, 2340, 267), (86679644, 125337600, 1, 2344, 269), (63952440, 125337600, 1, 2361, 274)],
         [(71431040, 100761600, 3, 4649, 454), (81363816, 101879808, 3, 4999, 517), (82501120, 101879808, 3, 5003, 519), (84259392, 102141952, 3, 5020, 524)])}
    candidate = {'scope': 'P3_FICTIONAL_BOUNDED_UTF8_ONLY',
     'contract': '087d59743ee7348ea248de04e573fc8de29a6ce9',
     'p3b': '70947a2b6c79038a9498d1312aa46f12430cebb6',
     'request_bytes': 512,
     'reply_bytes': 32768,
     'local_encodes_after_request': [3, 1],
     'marker': 'M32_091_HISTORY_AND_MANUAL_OFFLINE_NO_CONSOLE_PASS',
     'new_scenarios': 0,
     'stability_proven': False,
     'runtime_admission': False}
    if (entry.get("m32_576_postmain_observation") != post
            or entry.get("m32_577_observation") != observed
            or entry.get("m32_068_091_bounded_utf8_candidate") != candidate):
        raise ValueError("STOP M32-068/091 UTF-8 observation drift")
    block = checklist.partition("- [ ] **M32-091**")[2].partition("\n- [")[0]
    contract = checklist.partition("- [ ] **M32-068**")[2].partition("\n- [")[0]
    required = (candidate["scope"], candidate["contract"], candidate["p3b"], "OPEN_NOT_ACCEPTED",
                "Aucun scénario ajouté", "512 octets par demande", "32 768 par réponse")
    if not all(token in contract for token in required):
        raise ValueError("STOP M32-068 UTF-8 scope")
    fields = (candidate["marker"], "OPEN_NOT_ACCEPTED",
              post["sha"], "#52534461136 PASS", observed["head"],
              observed["sha"], "#52669826630 PENDING_UNQUALIFIED", "#8208448030")
    if not all(token in block for token in fields):
        raise ValueError("STOP M32-091 history and manual scope")
    if entry.get("current_phase") in (LAST_SESSION_PHASE, R7_TARGETS_PHASE, CONNECT_AUDIT_PHASE, P2B_AFTER_581_PHASE, P2B_OUTCOME_PHASE, P2B_COMMIT_REPLY_PHASE, PASSIVE_READER_PHASE, IDLE_CLOSE_PHASE, BUSY_SUCCESSOR_PHASE, SESSION_EVIDENCE_PHASE, ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_last_session(entry, checklist)
    parent = (577, observed["sha"], observed["pending_run"], None, observed["job"], observed["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "M32_091_P3_RENDERER_SAMPLES", "#162538495294",
               "#8208448030", "#52669826630 PENDING_UNQUALIFIED", "#162998124034",
               "#52534461136 PASS", "#162536024697", candidate["marker"],
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "/".join(map(str, observed["handles"])), "/".join(map(str, observed["private_bytes"])))
    return parent, source, markers


def guard_last_session(entry, checklist):
    def samples(vite, precompiled):
        keys = ("usedSize", "totalSize", "documents", "nodes", "jsEventListeners")
        stages = ("initial", "paged", "closed", "reset")
        return {mode: [dict(stage=stage, **dict(zip(keys, row))) for stage, row in zip(stages, rows)]
                for mode, rows in (("vite", vite), ("precompiled", precompiled))}

    post = {'sha': '7052084285e94974b7057d56a92008f771fed1f6',
     'run': 52669826630,
     'job': 162998124034,
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8215590787,
     'r1_r8_distinct_names': 47,
     'handles': [239, 236, 236],
     'private_bytes': [24305664, 23957504, 24748032],
     'renderer': samples(
         [(63048236, 125792256, 1, 1990, 204), (84443332, 126124032, 1, 2340, 267), (86665732, 126124032, 1, 2344, 269), (90409276, 126124032, 1, 2361, 274)],
         [(57910448, 108101632, 1, 1988, 196), (67856072, 108433408, 1, 2338, 259), (68990980, 108433408, 1, 2342, 261), (70753348, 108433408, 1, 2359, 266)])}
    observed = {'sha': '62b8a567becdd940e2e38f11cfc25c403bec770b',
     'head': '8d1312ef9327cc05efde56091496753abb97365b',
     'run': 52670485774,
     'job': 163000312236,
     'steps': [31, 32, 33, 34, 35, 41, 44, 55, 70, 75, 85],
     'tree': '69084aeb7d2f8d238bc465ab3d836b05ae2fc7dd',
     'r1_r8_distinct_names': 47,
     'handles': [239, 236, 236],
     'private_bytes': [24629248, 24854528, 25370624],
     'pending_run': 52715691501,
     'pending_job': 163148615119,
     'journal': 8215590787,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED',
     'renderer': samples(
         [(63063216, 122908672, 1, 1990, 204), (84470336, 124026880, 1, 2340, 267), (86695936, 124026880, 1, 2344, 269), (64483972, 124026880, 1, 2361, 274)],
         [(57799936, 107315200, 1, 1988, 196), (67750004, 107909120, 1, 2338, 259), (68884932, 107909120, 1, 2342, 261), (70649200, 107909120, 1, 2359, 266)])}
    candidate = {'scope': 'DESIGN_ONLY',
     'report': 'docs/qualification/M3_2_M32_025_027_030_R7_LAST_SESSION_20261230.md',
     'sha256': '14afec66b5eaa470508a5d85ed1b357adf53dba788bca6d0fca77e6ca712498e',
     'marker': 'M32_091_HISTORY_AND_MANUAL_OFFLINE_NO_CONSOLE_PASS',
     'independent_review': False,
     'successor_admission': False,
     'recovery_authorized': False,
     'new_scenarios': 0,
     'runtime_admission': False}
    if (entry.get("m32_577_postmain_observation") != post
            or entry.get("m32_578_observation") != observed
            or entry.get("m32_025_027_030_last_session_candidate") != candidate):
        raise ValueError("STOP M32-025/027/030 last session review drift")
    block = checklist.partition("- [ ] **M32-091**")[2].partition("\n- [")[0]
    report = ROOT / candidate["report"]
    if hashlib.sha256(report.read_text(encoding="utf-8").encode("utf-8")).hexdigest() != candidate["sha256"]:
        raise ValueError("STOP last session report drift")
    for number in (25, 27, 30):
        section = checklist.partition(f"- [ ] **M32-{number:03d}**")[2].partition("\n- [")[0]
        if report.name not in section or "OPEN_NOT_ACCEPTED" not in section:
            raise ValueError("STOP last session scope")
    fields = (candidate["marker"], "OPEN_NOT_ACCEPTED",
              post["sha"], "#52669826630 PASS", observed["head"],
              observed["sha"], "#52715691501 PENDING_UNQUALIFIED", "#8215590787")
    if not all(token in block for token in fields):
        raise ValueError("STOP M32-091 history and manual scope")
    if entry.get("current_phase") in (R7_TARGETS_PHASE, CONNECT_AUDIT_PHASE, P2B_AFTER_581_PHASE, P2B_OUTCOME_PHASE, P2B_COMMIT_REPLY_PHASE, PASSIVE_READER_PHASE, IDLE_CLOSE_PHASE, BUSY_SUCCESSOR_PHASE, SESSION_EVIDENCE_PHASE, ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_r7_targets(entry, checklist)
    parent = (578, observed["sha"], observed["pending_run"], None, observed["job"], observed["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "M32_091_P3_RENDERER_SAMPLES", "#163000312236",
               "#8215590787", "#52715691501 PENDING_UNQUALIFIED", "#163148615119",
               "#52669826630 PASS", "#162998124034", candidate["marker"],
               "Aucune preuve de continuité du prédécesseur", "Aucun avis indépendant",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "/".join(map(str, observed["handles"])), "/".join(map(str, observed["private_bytes"])))
    return parent, source, markers


def guard_r7_targets(entry, checklist):
    def samples(vite, precompiled):
        keys = ("usedSize", "totalSize", "documents", "nodes", "jsEventListeners")
        stages = ("initial", "paged", "closed", "reset")
        return {mode: [dict(stage=stage, **dict(zip(keys, row))) for stage, row in zip(stages, rows)]
                for mode, rows in (("vite", vite), ("precompiled", precompiled))}

    post = {'sha': '62b8a567becdd940e2e38f11cfc25c403bec770b',
     'run': 52715691501,
     'job': 163148615119,
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8216491570,
     'r1_r8_distinct_names': 47,
     'handles': [239, 236, 236],
     'private_bytes': [24354816, 24305664, 25018368],
     'renderer': samples(
         [(63066916, 123695104, 1, 1990, 204), (84468996, 124551168, 1, 2340, 267), (86694420, 124551168, 1, 2344, 269), (64497940, 124551168, 1, 2361, 274)],
         [(57912732, 115179520, 1, 1988, 196), (67859020, 115511296, 1, 2338, 259), (68994600, 115511296, 1, 2342, 261), (70756500, 115511296, 1, 2359, 266)])}
    observed = {'sha': '11bd61af47bec072134e2610154952855bcd9f4c',
     'head': '9d1aee2e123aa9ced4b4c5886a20d13a39d7e378',
     'run': 52716448313,
     'job': 163151197732,
     'steps': [31, 32, 33, 34, 35, 41, 44, 55, 70, 75, 85],
     'tree': '9cdc8602b27a398a67a6985216d354bdfb0c6187',
     'r1_r8_distinct_names': 47,
     'handles': [239, 236, 236],
     'private_bytes': [23949312, 25784320, 25718784],
     'pending_run': 52721490949,
     'pending_job': 163168156050,
     'journal': 8216491570,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED',
     'renderer': samples(
         [(63049840, 111898624, 1, 1990, 204), (84444912, 112492544, 1, 2340, 267), (86668152, 112492544, 1, 2344, 269), (90410604, 113541120, 1, 2361, 274)],
         [(76391288, 106266624, 5, 6573, 741), (86315952, 107384832, 5, 6923, 804), (87456948, 108171264, 5, 6927, 806), (63836624, 108433408, 5, 6944, 811)])}
    candidate = {'scope': 'TRACEABILITY_ONLY',
     'targets': {'M32-025': 'src-tauri/src/m32_sqlite_vfs_preopen_tests.rs',
                 'M32-026': 'src-tauri/src/m32_d3b5_phase_matrix_tests.rs',
                 'M32-027': 'docs/qualification/M3_2_V7_P1_R7_SQLITE_NATIVE_RECOVERY_VS_PROFILE_ADMISSION_DECISION_20261029.md'},
     'previous_target': 'tools/test_m32_shared_ram_other_writer_counterexample.py',
     'open_points': {'controlled_close': 'Après SQLITE_BUSY, la fermeture finale réussit '
                                         'localement. Le processus suivant ne peut pas vérifier '
                                         'son résultat.',
                     'commit_checkpoint_interruption': 'Les arrêts encadrent des appels. Aucun '
                                                       'arrêt interne attesté. Le contrôle de busy '
                                                       'seul ne vérifie pas le traitement de '
                                                       'toutes les pages du WAL.',
                     'journal_wal_shm': 'La présence ou la taille des fichiers ne prouve pas leur '
                                        'continuité avec la même session.',
                     'last_session': 'Il manque une preuve durable et indépendante excluant une '
                                     'session ultérieure interrompue sans publication.'},
     'report': 'docs/qualification/M3_2_M32_025_027_030_R7_LAST_SESSION_20261230.md',
     'sha256': '14afec66b5eaa470508a5d85ed1b357adf53dba788bca6d0fca77e6ca712498e',
     'marker': 'M32_091_HISTORY_AND_MANUAL_OFFLINE_NO_CONSOLE_PASS',
     'independent_review': False,
     'successor_admission': False,
     'recovery_authorized': False,
     'new_scenarios': 0,
     'runtime_admission': False}
    if (entry.get("m32_578_postmain_observation") != post
            or entry.get("m32_579_observation") != observed
            or entry.get("m32_025_026_027_targets_candidate") != candidate):
        raise ValueError("STOP M32-025/026/027 targets drift")
    block = checklist.partition("- [ ] **M32-091**")[2].partition("\n- [")[0]
    matrix = json.loads((ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json")
                        .read_text(encoding="utf-8"))
    rows = {row["id"]: row for row in matrix["rows"]}
    for key, path in candidate["targets"].items():
        section = checklist.partition(f"- [ ] **{key}**")[2].partition("\n- [")[0]
        if (f"](../../{path})" not in section or "OPEN_NOT_ACCEPTED" not in section
                or rows[key]["verification_target"] != path or rows[key]["evidence"] != "NONE_ACCEPTED"):
            raise ValueError("STOP R7 target scope")
    if rows["M32-025"].get("open_points") != candidate["open_points"]:
        raise ValueError("STOP R7 open points drift")
    fields = (candidate["marker"], "OPEN_NOT_ACCEPTED",
              post["sha"], "#52715691501 PASS", observed["head"],
              observed["sha"], "#52721490949 PENDING_UNQUALIFIED", "#8216491570")
    if not all(token in block for token in fields):
        raise ValueError("STOP M32-091 history and manual scope")
    if entry.get("current_phase") in (CONNECT_AUDIT_PHASE, P2B_AFTER_581_PHASE, P2B_OUTCOME_PHASE, P2B_COMMIT_REPLY_PHASE, PASSIVE_READER_PHASE, IDLE_CLOSE_PHASE, BUSY_SUCCESSOR_PHASE, SESSION_EVIDENCE_PHASE, ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_connect_audit(entry, checklist)
    parent = (579, observed["sha"], observed["pending_run"], None, observed["job"], observed["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "M32_091_P3_RENDERER_SAMPLES", "#163151197732",
               "#8216491570", "#52721490949 PENDING_UNQUALIFIED", "#163168156050",
               "#52715691501 PASS", "#163148615119", candidate["marker"],
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur", "Aucun avis indépendant",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "/".join(map(str, observed["handles"])), "/".join(map(str, observed["private_bytes"])))
    return parent, source, markers


def guard_connect_audit(entry, checklist):
    def samples(vite, precompiled):
        keys = ("usedSize", "totalSize", "documents", "nodes", "jsEventListeners")
        stages = ("initial", "paged", "closed", "reset")
        return {mode: [dict(stage=stage, **dict(zip(keys, row))) for stage, row in zip(stages, rows)]
                for mode, rows in (("vite", vite), ("precompiled", precompiled))}

    post = {'sha': '11bd61af47bec072134e2610154952855bcd9f4c',
     'run': 52721490949,
     'job': 163168156050,
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8220417137,
     'r1_r8_distinct_names': 47,
     'handles': [239, 236, 236],
     'private_bytes': [24092672, 24145920, 24698880],
     'renderer': samples(
         [(86825376, 118190080, 3, 3889, 443), (82613420, 119832576, 3, 4239, 506), (84830616, 119832576, 3, 4243, 508), (88577776, 121405440, 3, 4260, 513)],
         [(57913816, 108888064, 1, 1988, 196), (67830728, 109219840, 1, 2338, 259), (68974928, 109219840, 1, 2342, 261), (70736912, 109219840, 1, 2359, 266)])}
    observed = {'sha': 'cf48d4f30537d9f44e87be8cda970a2421d0ebca',
     'head': '67bf6efeb786e50170ee9662480b9020607f9e76',
     'run': 52722507529,
     'job': 163171527265,
     'steps': [31, 32, 33, 34, 35, 41, 44, 55, 70, 75, 85],
     'tree': '1991e111b02ed1677c6d4a02a8f449b148cd166c',
     'r1_r8_distinct_names': 47,
     'handles': [239, 236, 236],
     'private_bytes': [24133632, 24248320, 24842240],
     'pending_run': 52747097631,
     'pending_job': 163254458477,
     'journal': 8220417137,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED',
     'renderer': samples(
         [(63050956, 121860096, 1, 1990, 204), (84456612, 122716160, 1, 2340, 267), (86682096, 122716160, 1, 2344, 269), (63918776, 122978304, 1, 2361, 274)],
         [(57980068, 108625920, 1, 1988, 196), (67915152, 109481984, 1, 2338, 259), (69051080, 109481984, 1, 2342, 261), (70808568, 109481984, 1, 2359, 266)])}
    post580 = {'sha': 'cf48d4f30537d9f44e87be8cda970a2421d0ebca',
     'run': 52747097631,
     'job': 163254458477,
     'status': 'COMPLETED_SUCCESS_EXACT_MAIN',
     'journal': 8232918135,
     'handles': [239, 236, 236],
     'private_bytes': [24363008, 24465408, 24379392],
     'r1_r8_distinct_names': 47,
     'renderer': samples(
         [(86814496, 116879360, 3, 3889, 443), (82627772, 119046144, 3, 4239, 506), (84850080, 119046144, 3, 4243, 508), (88595024, 121405440, 3, 4260, 513)],
         [(81167156, 101810176, 7, 8508, 1025), (61651820, 109481984, 1, 1538, 208), (62786168, 109481984, 1, 1542, 210), (64555852, 109481984, 1, 1559, 215)])}
    failure = {'head': 'aeb3cf8d683189bd0ad8f822d863c577c97bd5df',
     'run': 52747682567,
     'job': 163256448026,
     'status': 'FAILURE',
     'step': 44,
     'case': 1,
     'mode': 'vite',
     'page_errors': 0,
     'network_violations': 2,
     'origin_identified': False,
     'precompiled_started': False}
    candidate = {'scope': 'CHROMIUM_FIXTURE_MAIN_DOCUMENT_ONLY',
     'driver': '5156aa4c3bc72289305e45094591ce595b0e56c6',
     'marker': 'M32_091_HISTORY_AND_MANUAL_OFFLINE_NO_CONSOLE_PASS',
     'required_marker': 'M32_091_CONNECT_AUDIT_119_PASS',
     'cases_per_mode': 119,
     'modes': ['vite', 'precompiled'],
     'new_scenarios': 0,
     'runtime_admission': False,
     'application_stability_proven': False,
     'tauri_authorized': False,
     'fixture_config': '23b43820995f7eea0cc76588a25644b06071f4e3',
     'vite_client_marker': 'M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS'}
    if (entry.get("m32_579_postmain_observation") != post
            or entry.get("m32_580_observation") != observed
            or entry.get("m32_580_postmain_observation") != post580
            or entry.get("m32_581_connect_failure") != failure
            or failure["run"] not in entry.get("prior_failed_ci_runs", [])
            or entry.get("m32_091_connect_audit_candidate") != candidate):
        raise ValueError("STOP M32-091 connect audit drift")
    block = checklist.partition("- [ ] **M32-091**")[2].partition("\n- [")[0]
    fields = (candidate["required_marker"], candidate["driver"], candidate["scope"],
              candidate["marker"], "OPEN_NOT_ACCEPTED",
              post["sha"], "#52721490949 PASS", observed["head"],
              observed["sha"], "#52747097631 PENDING_UNQUALIFIED", "#8220417137",
              "#52747097631 PASS", "#8232918135", failure["head"], "#52747682567 FAIL",
              candidate["fixture_config"], candidate["vite_client_marker"])
    if not all(token in block for token in fields):
        raise ValueError("STOP M32-091 connect audit scope")
    if entry.get("current_phase") in (P2B_AFTER_581_PHASE, P2B_OUTCOME_PHASE, P2B_COMMIT_REPLY_PHASE, PASSIVE_READER_PHASE, IDLE_CLOSE_PHASE, BUSY_SUCCESSOR_PHASE, SESSION_EVIDENCE_PHASE, ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_p2b_after_581(entry, checklist, block)
    parent = (580, post580["sha"], post580["run"], post580["job"], observed["job"], post580["journal"])
    source = (observed["head"], observed["run"])
    markers = ("M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "M32_091_P3_RENDERER_SAMPLES", "#163171527265",
               "#8232918135", "#52747097631 PASS", "#163254458477", "#52747682567 FAIL",
               "#52721490949 PASS", "#163168156050", candidate["marker"], candidate["required_marker"],
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur", "Aucun avis indépendant",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "/".join(map(str, observed["handles"])), "/".join(map(str, observed["private_bytes"])))
    return parent, source, markers


def guard_p2b_after_581(entry, checklist, audit_block):
    # The first RAM run was on #580. Keep the result with its original HEAD.
    candidate = {'scope': 'P2B_EXPLICIT_RAM_CLOSE_ONLY',
     'actor': '1118909fc571a936af167521830bd056dbda660d',
     'case': 'p2b_actor_shutdown_and_drop_revoke_cloned_clients',
     'step': 55,
     'new_standalone_tests': 0,
     'local_rust': False,
     'successor_admission': False,
     'durable_provenance': False,
     'runtime_admission': False,
     'recovery_authorized': False}
    initial = {'head': '254c5c5dbea0c72eca7a773889dbb560455d6576',
     'base': 'cf48d4f30537d9f44e87be8cda970a2421d0ebca',
     'run': 52858764851,
     'job': 163634631783,
     'step': 55,
     'case': 'p2b_actor_shutdown_and_drop_revoke_cloned_clients',
     'actor': '1118909fc571a936af167521830bd056dbda660d',
     'status': 'COMPLETED_SUCCESS_EXACT_HEAD',
     'transferred': False}
    observed = {'sha': 'a74318666ead9d2b623a62f3cdf1eb5f02bdc854',
     'head': '7f030db73e9b9e276c2d29183cd7dc36ebaef7d8',
     'run': 52828983411,
     'job': 163533556729,
     'checkout': 'a7bec26e9ddfc05803e14e1864cfa137c77beced',
     'tree': 'ddb28dc9f354fbaca5b8c116b4fad83174126849',
     'steps': [31, 32, 33, 34, 35, 41, 44, 55, 70, 75, 85],
     'r1_r8_distinct_names': 47,
     'chromium_per_mode': 119,
     'modes': ['vite', 'precompiled'],
     'vite_client_removed': True,
     'connect_audit': True,
     'context_and_child_closed': True,
     'renderer': {'vite': [{'stage': 'initial',
                            'usedSize': 86322904,
                            'totalSize': 123695104,
                            'documents': 3,
                            'nodes': 3889,
                            'jsEventListeners': 430},
                           {'stage': 'paged',
                            'usedSize': 77379356,
                            'totalSize': 125337600,
                            'documents': 1,
                            'nodes': 1571,
                            'jsEventListeners': 232},
                           {'stage': 'closed',
                            'usedSize': 79598112,
                            'totalSize': 125337600,
                            'documents': 1,
                            'nodes': 1575,
                            'jsEventListeners': 234},
                           {'stage': 'reset',
                            'usedSize': 83340160,
                            'totalSize': 125337600,
                            'documents': 1,
                            'nodes': 1592,
                            'jsEventListeners': 239}],
                  'precompiled': [{'stage': 'initial',
                                   'usedSize': 71546372,
                                   'totalSize': 110198784,
                                   'documents': 3,
                                   'nodes': 4648,
                                   'jsEventListeners': 455},
                                  {'stage': 'paged',
                                   'usedSize': 81484844,
                                   'totalSize': 111054848,
                                   'documents': 3,
                                   'nodes': 4998,
                                   'jsEventListeners': 518},
                                  {'stage': 'closed',
                                   'usedSize': 82620552,
                                   'totalSize': 111054848,
                                   'documents': 3,
                                   'nodes': 5002,
                                   'jsEventListeners': 520},
                                  {'stage': 'reset',
                                   'usedSize': 84383688,
                                   'totalSize': 111054848,
                                   'documents': 3,
                                   'nodes': 5019,
                                   'jsEventListeners': 525}]},
     'server': [{'caseNumber': 1, 'handles': 239, 'privateBytes': 24141824},
                {'caseNumber': 60, 'handles': 236, 'privateBytes': 24006656},
                {'caseNumber': 119, 'handles': 236, 'privateBytes': 24760320}],
     'pending_run': 52920897447,
     'pending_job': 163840452287,
     'postmain_at_checkpoint': 'PENDING_UNQUALIFIED',
     'journal': 8247209375}
    if (entry.get("m32_025_p2b_close_candidate") != candidate
            or entry.get("m32_582_initial_ci") != initial
            or entry.get("m32_581_observation") != observed
            or entry["m32_580_postmain_observation"]["sha"] != initial["base"]
            or entry["m32_580_postmain_observation"]["status"] != "COMPLETED_SUCCESS_EXACT_MAIN"):
        raise ValueError("STOP M32-025 P2b RAM close evidence drift")
    section = checklist.partition("- [ ] **M32-025**")[2].partition("\n- [")[0]
    for token in (candidate["scope"], candidate["actor"], candidate["case"],
                  "Connection::close", "OPEN_NOT_ACCEPTED", "aucun témoin durable",
                  initial["head"], "#52858764851 PASS", "#163634631783"):
        if token not in section:
            raise ValueError("STOP M32-025 P2b scope drift")
    markers = ("M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS", "M32_091_CONNECT_AUDIT_119_PASS",
               "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS", "#52828983411 PASS", "#163533556729",
               "#52920897447 PENDING_UNQUALIFIED", "#163840452287", "#8247209375")
    if not all(token in audit_block for token in markers + (
            observed["head"], observed["sha"], observed["checkout"], observed["tree"])):
        raise ValueError("STOP M32-091 pending postmain drift")
    if entry.get("current_phase") in (P2B_OUTCOME_PHASE, P2B_COMMIT_REPLY_PHASE, PASSIVE_READER_PHASE, IDLE_CLOSE_PHASE, BUSY_SUCCESSOR_PHASE, SESSION_EVIDENCE_PHASE, ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_p2b_outcome(entry, section, audit_block)
    markers += ("M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", candidate["scope"], candidate["case"],
               "#8232918135", "#52747097631 PASS", "#163254458477", "#52747682567 FAIL",
               "#52858764851 PASS", initial["head"], "#163634631783", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24141824/24006656/24760320")
    parent = (581, observed["sha"], observed["pending_run"], observed["pending_job"],
              observed["job"], observed["journal"])
    return parent, (observed["head"], observed["run"]), markers


def guard_p2b_outcome(entry, section, audit_block):
    candidate = {'scope': 'P2B_RAM_CLOSE_UNCONFIRMED_OUTCOME_ONLY',
     'actor': '8b945d5e91945ebd9d5846d27605ac8d36ff29e0',
     'case': 'p2b_actor_shutdown_and_drop_revoke_cloned_clients',
     'step': 55,
     'error': 'ClosedWithUnconfirmedOutcome',
     'new_standalone_tests': 0,
     'local_rust': False,
     'durable_provenance': False,
     'recovery_authorized': False,
     'runtime_admission': False}
    post = entry.get("m32_581_postmain_observation")
    head = entry.get("m32_582_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "005156373d0ecb36a2b87a0366dab744d86a6e3de73786d3d4249a77a421e2fe"
            or entry.get("m32_025_close_outcome_candidate") != candidate):
        raise ValueError("STOP P2b close outcome evidence drift")
    shared = ("#52921555210 PASS", "#163842639916", head["head"])
    fields = shared + (candidate["scope"], candidate["actor"], candidate["case"],
                       candidate["error"], head["actor"], head["sha"], "#8247929970",
                       "#52925546183 PENDING_UNQUALIFIED", "#163855665026")
    audit = shared + (post["sha"], "#52920897447 PASS", "#163840452287",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS")
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP P2b close scope or Chromium audit drift")
    if entry.get("current_phase") in (P2B_COMMIT_REPLY_PHASE, PASSIVE_READER_PHASE, IDLE_CLOSE_PHASE, BUSY_SUCCESSOR_PHASE, SESSION_EVIDENCE_PHASE, ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_p2b_commit_reply(entry, section, audit_block)
    markers = audit[4:] + ("#52920897447 PASS", "#52925546183 PENDING_UNQUALIFIED",
               "#163855665026", "#8247929970", "#163842639916", candidate["scope"],
               candidate["case"], candidate["error"], "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24522752/24526848/24510464")
    parent = (582, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_p2b_commit_reply(entry, section, audit_block):
    candidate = {'scope': 'P2B_RAM_COMMIT_VETO_AND_LATE_REPLY_ONLY',
     'actor': 'b079da27890e8a0da68216cba9a4a2ad083e0752',
     'case': 'p2b_actor_shutdown_and_drop_revoke_cloned_clients',
     'step': 55,
     'error': 'ClosedWithUnconfirmedOutcome',
     'veto_code': 531,
     'deadline_forced_after_readback': True,
     'wal_proven': False,
     'new_standalone_tests': 0,
     'local_rust': False,
     'durable_provenance': False,
     'recovery_authorized': False,
     'runtime_admission': False}
    post = entry.get("m32_582_postmain_observation")
    head = entry.get("m32_583_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "3c9b4180579ee8aebe4f1282d7e0ee63b84b506c5be4a1f8ab17eb6cc8c5ecc5"
            or entry.get("m32_025_commit_reply_candidate") != candidate):
        raise ValueError("STOP P2b commit reply evidence drift")
    shared = ("#52926118014 PASS", "#163857523408", head["head"])
    fields = shared + (candidate["scope"], candidate["actor"], candidate["case"],
                       candidate["error"], "SQLITE_CONSTRAINT_COMMITHOOK 531", "OutcomeUnknown", head["actor"], head["sha"], "#8249867127",
                       "#52937968024 PENDING_UNQUALIFIED", "#163896753260")
    audit = shared + (post["sha"], "#52925546183 PASS", "#163855665026",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS")
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP P2b commit reply scope or Chromium audit drift")
    if entry.get("current_phase") in (PASSIVE_READER_PHASE, IDLE_CLOSE_PHASE, BUSY_SUCCESSOR_PHASE, SESSION_EVIDENCE_PHASE, ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_passive_reader(entry, section, audit_block)
    markers = audit[4:] + ("veto SQLite 531", "#52937968024 PENDING_UNQUALIFIED",
               "#163896753260", "#8249867127", "#163857523408", candidate["scope"],
               candidate["case"], candidate["error"], "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24694784/25001984/25583616")
    parent = (583, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_passive_reader(entry, section, audit_block):
    candidate = {'scope': 'R4_STOCK_PASSIVE_READER_DISPOSABLE_ONLY',
     'fixture': 'bed8fbf168c9c00da56e93da60738d681f3aeb49',
     'case': 'm32_r4_default_win32_wal_shm_sidecar_identity_and_reader_snapshot_disposable',
     'step': 55,
     'checkpoint': 'PRAGMA main.wal_checkpoint(PASSIVE)',
     'incomplete_with_reader_required': True,
     'complete_after_release_required': True,
     'live_wal_index_proven': False,
     'new_standalone_tests': 0,
     'local_rust': False,
     'durable_provenance': False,
     'recovery_authorized': False,
     'runtime_admission': False}
    post = entry.get("m32_583_postmain_observation")
    head = entry.get("m32_584_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "97c05e4610632f4db05f24a7688dc2ce40090860c53e0de69bb29596a132aba2"
            or entry.get("m32_025_passive_reader_candidate") != candidate):
        raise ValueError("STOP R4 passive reader evidence drift")
    shared = ("#52938671319 PASS", "#163899092064", head["head"])
    fields = shared + (candidate["scope"], candidate["fixture"], candidate["case"],
                       candidate["checkpoint"], "SQLITE_CONSTRAINT_COMMITHOOK 531", "OutcomeUnknown", head["actor"], head["sha"], "#8261624549",
                       "#53012443920 PENDING_UNQUALIFIED", "#164145350359")
    audit = shared + (post["sha"], "#52937968024 PASS", "#163896753260",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS")
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP R4 passive reader scope or Chromium audit drift")
    if entry.get("current_phase") in (IDLE_CLOSE_PHASE, BUSY_SUCCESSOR_PHASE, SESSION_EVIDENCE_PHASE, ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_idle_close(entry, section, audit_block)
    markers = audit[4:] + ("#52937968024 PASS", "veto SQLite 531", "#53012443920 PENDING_UNQUALIFIED",
               "#164145350359", "#8261624549", "#163899092064", candidate["scope"],
               candidate["case"], "checkpoint PASSIVE", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24133632/24240128/24702976")
    parent = (584, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_idle_close(entry, section, audit_block):
    candidate = {'scope': 'R4_EXPLICIT_IDLE_CLOSE_DISPOSABLE_ONLY',
     'fixture': '1c6e92c7c49c9ee038574400f95dde2e12a5a8f3',
     'case': 'm32_r4_default_win32_wal_shm_sidecar_identity_and_reader_snapshot_disposable',
     'step': 55,
     'checkpoint': 'PRAGMA main.wal_checkpoint(PASSIVE)',
     'incomplete_with_reader_required': True,
     'complete_after_release_required': True,
     'autocommit_required': True,
     'transaction_state_all': 'None',
     'explicit_close_required': ['reader', 'writer', 'db'],
     'busy_injected': False,
     'live_wal_index_proven': False,
     'new_standalone_tests': 0,
     'local_rust': False,
     'durable_provenance': False,
     'recovery_authorized': False,
     'runtime_admission': False}
    post = entry.get("m32_584_postmain_observation")
    head = entry.get("m32_585_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "0eda9329a7f214741014edc9a97de0d84ab7a9667baf0de66e86590ff4d413ab"
            or entry.get("m32_025_idle_close_candidate") != candidate):
        raise ValueError("STOP R4 idle close evidence drift")
    shared = ("#53013318200 PASS", "#164148261911", head["head"])
    fields = shared + (candidate["scope"], candidate["fixture"], candidate["case"],
                       candidate["checkpoint"], "TransactionState::None", head["fixture"], post["actor_case"], head["actor"], head["sha"], "#8274329931",
                       "#53096989346 PENDING_UNQUALIFIED", "#164421101318")
    audit = shared + (post["sha"], "#53012443920 PASS", "#164145350359",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS")
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP R4 idle close scope or Chromium audit drift")
    if entry.get("current_phase") in (BUSY_SUCCESSOR_PHASE, SESSION_EVIDENCE_PHASE, ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_busy_successor(entry, section, audit_block)
    markers = audit[4:] + ("#53012443920 PASS", "veto SQLite 531", "#53096989346 PENDING_UNQUALIFIED",
               "#164421101318", "#8274329931", "#164148261911", candidate["scope"],
               candidate["case"], "checkpoint PASSIVE", "TransactionState::None", "fermeture explicite réussie", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24707072/25292800/25026560")
    parent = (585, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_busy_successor(entry, section, audit_block):
    candidate = {'scope': 'D3B3_BUSY_CLOSE_MUTEX_REFUSAL_DISPOSABLE_ONLY',
     'fixture': 'e3c5d89bfb3f20ef05e590adf03b923455f2c647',
     'case': 'm32_d3b_busy_close_does_not_attest_restart_even_after_final_close',
     'step': 55,
     'required_observer_results': ['WAIT_TIMEOUT', 'WAIT_TIMEOUT'],
     'successor_result': 'WAIT_OBJECT_0',
     'required_decision': 'RecoveryRequiredNotAuthorized',
     'same_process': True,
     'successor_sqlite_open': False,
     'durable_provenance': False,
     'independent_review': False,
     'new_standalone_tests': 0,
     'local_rust': False,
     'recovery_authorized': False,
     'runtime_admission': False}
    post = entry.get("m32_585_postmain_observation")
    head = entry.get("m32_586_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "5340f8f82b0092d221e2670acebc5592a808e62373a070dc76923de2f9380c54"
            or entry.get("m32_025_busy_successor_candidate") != candidate):
        raise ValueError("STOP D3b-3 busy successor evidence drift")
    shared = ("#53097349323 PASS", "#164422230226", head["head"])
    fields = shared + (candidate["scope"], candidate["fixture"], candidate["case"],
                       candidate["required_decision"], "WAIT_TIMEOUT", "WAIT_OBJECT_0", "TransactionState::None",
                       head["fixture"], head["case"], head["busy_fixture"], head["sha"], "#8274606697",
                       "#53098748037 PENDING_UNQUALIFIED", "#164426649846")
    audit = shared + (post["sha"], "#53096989346 PASS", "#164421101318",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS")
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP D3b-3 busy successor scope or Chromium audit drift")
    if entry.get("current_phase") in (SESSION_EVIDENCE_PHASE, ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_session_evidence(entry, section, audit_block)
    markers = audit[4:] + ("#53096989346 PASS", "SQLITE_BUSY", "WAIT_TIMEOUT", "WAIT_OBJECT_0", candidate["required_decision"], "#53098748037 PENDING_UNQUALIFIED",
               "#164426649846", "#8274606697", "#164422230226", candidate["scope"],
               candidate["case"], "checkpoint PASSIVE", "TransactionState::None", "trois fermetures explicites", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24096768/24432640/24813568")
    parent = (586, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_session_evidence(entry, section, audit_block):
    candidate = {'scope': 'R7_R9_SESSION_EVIDENCE_REVIEW_ONLY',
     'report': 'docs/qualification/M3_2_M32_025_027_030_R7_SESSION_EVIDENCE_20270101.md',
     'sha256': '62ee6223dc48563f6f92a97fcde118d1968f46c45d2f26742114ba1e4109ff9a',
     'distinct_cases': 47,
     'associations': 61,
     'source_files': 13,
     'success_lines_per_job': 48,
     'changed_files_between_jobs': 1,
     'operator_usn_access': False,
     'independent_review': False,
     'durable_provenance': False,
     'recovery_authorized': False,
     'runtime_admission': False,
     'new_tests': 0}
    post = entry.get("m32_586_postmain_observation")
    head = entry.get("m32_587_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "eeb941ef252f6a33b491248baa5dfa6fa4cec3327c444f63d680d6501a24ff37"
            or entry.get("m32_025_027_030_session_evidence") != candidate):
        raise ValueError("STOP R7/R9 session evidence drift")
    report = ROOT / candidate["report"]
    if hashlib.sha256(report.read_text(encoding="utf-8").encode()).hexdigest() != candidate["sha256"]:
        raise ValueError("STOP R7/R9 session report drift")
    shared = ("#53099175425 PASS", "#164428030967", head["head"])
    fields = shared + (candidate["scope"], report.name, head["busy_case"], post["busy_fixture"],
                       "RecoveryRequiredNotAuthorized", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "TransactionState::None",
                       head["fixture"], head["case"], head["busy_fixture"], head["sha"], "#8277342772",
                       "#53115372798 PENDING_UNQUALIFIED", "#164478327786")
    audit = shared + (post["sha"], "#53098748037 PASS", "#164426649846",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS")
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP R7/R9 session scope or Chromium audit drift")
    if entry.get("current_phase") in (ACTION_AUDIT_PHASE, READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_action_audit(entry, section, audit_block)
    markers = audit[4:] + ("#53098748037 PASS", "SQLITE_BUSY", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "RecoveryRequiredNotAuthorized", "#53115372798 PENDING_UNQUALIFIED",
               "#164478327786", "#8277342772", "#164428030967", candidate["scope"],
               head["busy_case"], "61 associations sur 13 fichiers", "USN_REASON_CLOSE", "checkpoint PASSIVE", "TransactionState::None", "trois fermetures explicites", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24498176/24649728/25186304")
    parent = (587, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_action_audit(entry, section, audit_block):
    candidate = {'scope': 'P3_UNICODE_AND_CHROMIUM_ACTIONS_ONLY',
     'contract': '45d1fbadd9e92200400504d536a953dc24cbbc74',
     'p3a': '806e2ab1da3c1e366c7235fe5b645d4e5cb7e3d7',
     'driver': '36c6af9d0b8624ad3feebd06306baa031f0ec8a6',
     'marker': 'M32_091_ACTION_IO_119_PASS',
     'case_count_per_mode': 119,
     'modes': ['vite', 'precompiled'],
     'offline_windows': 4,
     'retain_payloads': False,
     'runtime_admission': False,
     'new_tests': 0}
    post = entry.get("m32_587_postmain_observation")
    head = entry.get("m32_588_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "2588070039af7adb45b97e586c643860921907210352e9febead7c1370b2a970"
            or entry.get("m32_068_091_action_audit_candidate") != candidate):
        raise ValueError("STOP P3 action evidence drift")



    shared = ("#53115923772 PASS", "#164480043099", head["head"])
    fields = shared + (head["busy_case"], post["busy_fixture"],
                       "RecoveryRequiredNotAuthorized", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "TransactionState::None",
                       head["fixture"], head["case"], head["busy_fixture"], head["sha"], "#8277928852",
                       "#53119016381 PENDING_UNQUALIFIED", "#164489799986")
    audit = shared + (post["sha"], "#53115372798 PASS", "#164478327786",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS",
                      candidate["scope"], candidate["driver"], candidate["marker"])
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP P3 action scope or Chromium audit drift")
    if entry.get("current_phase") in (READER_RELEASE_PHASE, SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_reader_release(entry, section, audit_block)
    markers = audit[4:8] + (candidate["marker"],) + ("#53115372798 PASS", "SQLITE_BUSY", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "RecoveryRequiredNotAuthorized", "#53119016381 PENDING_UNQUALIFIED",
               "#164489799986", "#8277928852", "#164480043099", candidate["scope"],
               head["busy_case"], "checkpoint PASSIVE", "TransactionState::None", "trois fermetures explicites", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24059904/24834048/24797184")
    parent = (588, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_reader_release(entry, section, audit_block):
    candidate = {'scope': 'P3_FICTIONAL_READER_RELEASE_ONLY',
     'contract': '4b4c1321a799ab406492314e65b57f6df17deda6',
     'p3b': 'cdeb25767ebde61c7295a25dcf9d25aa09ad328b',
     'driver': '36c6af9d0b8624ad3feebd06306baa031f0ec8a6',
     'marker': 'M32_091_ACTION_IO_119_PASS',
     'revoke_on': ['commit', 'reset', 'close'],
     'before_decode': True,
     'gc_proven': False,
     'runtime_admission': False,
     'new_tests': 0}
    post = entry.get("m32_588_postmain_observation")
    head = entry.get("m32_589_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "7d08c4f621b5545af390b7dfbb4eca27b0f8b5873362a2e5ed0e89e75fbd559c"
            or entry.get("m32_068_091_reader_release_candidate") != candidate):
        raise ValueError("STOP P3 reader release evidence drift")

    shared = ("#53119763422 PASS", "#164492151326", head["head"])
    fields = shared + (head["busy_case"], post["busy_fixture"],
                       "RecoveryRequiredNotAuthorized", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "TransactionState::None",
                       head["fixture"], head["case"], head["busy_fixture"], head["sha"], "#8280218292",
                       "#53133446978 PENDING_UNQUALIFIED", "#164534899024")
    audit = shared + (post["sha"], "#53119016381 PASS", "#164489799986",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS",
                      candidate["scope"], candidate["driver"], candidate["marker"], candidate["contract"],
                      "+371 nœuds et +70 écouteurs", "Aucun lien causal établi")
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP P3 reader release scope or Chromium audit drift")
    if entry.get("current_phase") in (SQLITE_SOURCE_PHASE, REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_sqlite_source(entry, section, audit_block)
    markers = audit[4:7] + (candidate["marker"], "P3a 11/11", "P3b 4/4", "#53119016381 PASS", "SQLITE_BUSY", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "RecoveryRequiredNotAuthorized", "#53133446978 PENDING_UNQUALIFIED",
               "#164534899024", "#8280218292", "#164492151326", candidate["scope"],
               head["busy_case"], "checkpoint PASSIVE", "TransactionState::None", "trois fermetures explicites", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24657920/24625152/25055232")
    parent = (589, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_sqlite_source(entry, section, audit_block):
    candidate = {'scope': 'R7_R9_SQLITE_SOURCE_FIXTURES_ONLY',
     'r4': '2f62b7fb672df88967c0fa71c0a59dbe3700d95e',
     'p3b': '2e774ebbd542c2a579418a076a0697f3d0298011',
     'lock': 'ec4b98f9c135e49b5fc05224c82cf18405f673ae',
     'rusqlite_commit': 'e88f112bef7899234a497baed5cc3c3d553deeb8',
     'sqlite_version': '3.53.2',
     'sqlite_version_number': 3053002,
     'sqlite_source_id': '2026-06-03 19:12:13 '
                         'd6e03d8c777cfa2d35e3b60d8ec3e0187f3e9f99d8e2ee9cac695fd6fcdf1a24',
     'expected_wal_synchronous': 2,
     'step': 55,
     'runtime_admission': False,
     'recovery_authorized': False,
     'new_tests': 0}
    post = entry.get("m32_589_postmain_observation")
    head = entry.get("m32_590_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "c081434f53a1d4996247f734980371f469639cfc2de324dd507e688bff88587e"
            or entry.get("m32_025_030_sqlite_source_candidate") != candidate):
        raise ValueError("STOP SQLite source evidence drift")

    shared = ("#53133935683 PASS", "#164536437538", head["head"])
    fields = shared + (candidate["scope"], candidate["r4"], candidate["p3b"], candidate["sqlite_source_id"],
                       head["ram_case"], "FULL (2)", head["busy_case"], post["busy_fixture"],
                       "RecoveryRequiredNotAuthorized", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "TransactionState::None",
                       head["fixture"], head["case"], head["busy_fixture"], head["sha"], "#8283070586",
                       "#53150830523 PENDING_UNQUALIFIED", "#164589398510")
    audit = shared + (post["sha"], "#53133446978 PASS", "#164534899024",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS",
                      "M32_091_ACTION_IO_119_PASS", "−2297 et −6921 nœuds", "+371 dans les deux modes")
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP SQLite source scope or Chromium audit drift")
    if entry.get("current_phase") in (REFUSED_START_PHASE, WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_refused_start(entry, section, audit_block)
    markers = audit[4:8] + ("SQLite 3.53.2", "synchronous=FULL", "P3a 11/11", "P3b 4/4", "#53133446978 PASS", "SQLITE_BUSY", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "RecoveryRequiredNotAuthorized", "#53150830523 PENDING_UNQUALIFIED",
               "#164589398510", "#8283070586", "#164536437538", candidate["scope"],
               head["busy_case"], "checkpoint PASSIVE", "TransactionState::None", "trois fermetures explicites", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24657920/24375296/24395776")
    parent = (590, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_refused_start(entry, section, audit_block):
    candidate = {'scope': 'P2B_REFUSED_START_CLOSE_RAM_ONLY',
     'actor': 'eeccfe0837ee6a7a0b5b7e33a9c14a162b30e554',
     'report': 'docs/qualification/M3_2_M32_025_027_030_REFUSED_START_COMPARISON_20270101.md',
     'sha256': '440fe8d2a680152c9f5cf6215d8c03ad415fe1a5a7060cb0671e3beb38e0211e',
     'refusal': 'p2b_actor_rejects_unqualified_v6_and_query_only',
     'shutdown': 'p2b_actor_shutdown_and_drop_revoke_cloned_clients',
     'expected': 'RejectedAfterClose',
     'step': 55,
     'runtime_admission': False,
     'recovery_authorized': False,
     'independent_review': False,
     'new_tests': 0}
    post = entry.get("m32_590_postmain_observation")
    head = entry.get("m32_591_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "38a9e420f4630bb7a4a864dccff1a2fb1d92ba1d3ebd286730c9e22ca8917b5d"
            or entry.get("m32_025_027_030_refused_start_candidate") != candidate):
        raise ValueError("STOP P2b refused start evidence drift")
    report = ROOT / candidate["report"]
    if hashlib.sha256(report.read_text(encoding="utf-8").encode()).hexdigest() != candidate["sha256"]:
        raise ValueError("STOP refused start comparison drift")
    shared = ("#53151475424 PASS", "#164591422733", head["head"])
    fields = shared + (candidate["scope"], candidate["actor"], candidate["refusal"], candidate["shutdown"],
                       report.name, candidate["expected"], post["fixture"], "SQLite 3.53.2",
                       head["ram_case"], "FULL (2)", head["busy_case"], post["busy_fixture"],
                       "RecoveryRequiredNotAuthorized", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "TransactionState::None",
                       head["fixture"], head["case"], head["busy_fixture"], head["sha"], "#8283644440",
                       "#53154361666 PENDING_UNQUALIFIED", "#164600515716")
    audit = shared + (post["sha"], "#53150830523 PASS", "#164589398510",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS",
                      "M32_091_ACTION_IO_119_PASS", "P3a 11/11", "P3b 4/4")
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP P2b refused start scope or Chromium audit drift")
    if entry.get("current_phase") in (WORKER_READY_PHASE, VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_worker_ready(entry, section, audit_block)
    markers = audit[4:] + ("SQLite 3.53.2", "synchronous=FULL", candidate["expected"], "#53150830523 PASS", "SQLITE_BUSY", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "RecoveryRequiredNotAuthorized", "#53154361666 PENDING_UNQUALIFIED",
               "#164600515716", "#8283644440", "#164591422733", candidate["scope"],
               head["busy_case"], "checkpoint PASSIVE", "TransactionState::None", "trois fermetures explicites", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24104960/24584192/25124864")
    parent = (591, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_worker_ready(entry, section, audit_block):
    candidate = {'scope': 'P2B_WORKER_READY_RAM_ONLY',
     'actor': '550661cb2eefe4854075a56912f4cfefd0c29fbd',
     'report': 'docs/qualification/M3_2_M32_025_027_030_WORKER_READY_20270101.md',
     'sha256': '4c2d43852f4bed0d3025403ac78edbe6a6a98ea984429c952ea41076b9381d9a',
     'refusal': 'p2b_actor_rejects_unqualified_v6_and_query_only',
     'shutdown': 'p2b_actor_shutdown_and_drop_revoke_cloned_clients',
     'expected': 'WorkerRejectedAfterClose',
     'unconfirmed': 'StartupUnconfirmed',
     'step': 55,
     'runtime_admission': False,
     'recovery_authorized': False,
     'independent_review': False,
     'new_tests': 0}
    post = entry.get("m32_591_postmain_observation")
    head = entry.get("m32_592_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "8a50f8d1abef641e4b39c99fb31826a16754b79ef63cae8d2b72436ad7a6348e"
            or entry.get("m32_025_027_030_worker_ready_candidate") != candidate):
        raise ValueError("STOP P2b worker ready evidence drift")
    report = ROOT / candidate["report"]
    if hashlib.sha256(report.read_text(encoding="utf-8").encode()).hexdigest() != candidate["sha256"]:
        raise ValueError("STOP worker ready comparison drift")
    shared = ("#53155091709 PASS", "#164602801210", head["head"])
    fields = shared + (candidate["scope"], candidate["actor"], candidate["refusal"], candidate["shutdown"],
                       report.name, candidate["unconfirmed"], candidate["expected"], post["fixture"], "SQLite 3.53.2",
                       head["ram_case"], "FULL (2)", head["busy_case"], post["busy_fixture"],
                       "RecoveryRequiredNotAuthorized", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "TransactionState::None",
                       head["fixture"], head["case"], head["busy_fixture"], head["sha"], "#8284308723",
                       "#53158361547 PENDING_UNQUALIFIED", "#164613011548")
    audit = shared + (post["sha"], "#53154361666 PASS", "#164600515716",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS",
                      "M32_091_ACTION_IO_119_PASS", "P3a 11/11", "P3b 4/4")
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP P2b worker ready scope or Chromium audit drift")
    if entry.get("current_phase") in (VITE_HTTP_CLOSE_PHASE, SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_vite_http_close(entry, section, audit_block)
    markers = audit[4:] + ("SQLite 3.53.2", "synchronous=FULL", candidate["expected"], "#53154361666 PASS", "SQLITE_BUSY", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "RecoveryRequiredNotAuthorized", "#53158361547 PENDING_UNQUALIFIED",
               "#164613011548", "#8284308723", "#164602801210", candidate["scope"],
               head["busy_case"], "checkpoint PASSIVE", "TransactionState::None", "trois fermetures explicites", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24137728/24293376/24436736")
    parent = (592, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_vite_http_close(entry, section, audit_block):
    candidate = {'scope': 'VITE_HTTP_CLOSE_WINDOWS_CI_ONLY',
     'actor': '550661cb2eefe4854075a56912f4cfefd0c29fbd',
     'report': 'docs/qualification/M3_2_M32_091_VITE_HTTP_CLOSE_20270101.md',
     'sha256': '479ea08f6603fcdec132670c250a94f3a881ab4ed62d22ef4113b13a61a5e424',
     'refusal': 'p2b_actor_rejects_unqualified_v6_and_query_only',
     'shutdown': 'p2b_actor_shutdown_and_drop_revoke_cloned_clients',
     'expected': 'WorkerRejectedAfterClose',
     'unconfirmed': 'StartupUnconfirmed',
     'step': 44,
     'driver': '7f67a359dd684542d6a309ce1f1d05d81d865e1c',
     'child': '8c2a5169308e046a1d0af86301feb76ab1858a5c',
     'marker': 'M32_091_VITE_HTTP_CLOSE_AND_EXIT_PASS',
     'cases_per_mode': 119,
     'runtime_admission': False,
     'recovery_authorized': False,
     'independent_review': False,
     'new_tests': 0}
    post = entry.get("m32_592_postmain_observation")
    head = entry.get("m32_593_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "8f5f8cb6a627ab3b0d1ce70ccd04e86f6414c7045209caa5aaef4dd97ab1dec5"
            or entry.get("m32_091_vite_http_close_candidate") != candidate):
        raise ValueError("STOP Vite HTTP close evidence drift")
    report = ROOT / candidate["report"]
    if hashlib.sha256(report.read_text(encoding="utf-8").encode()).hexdigest() != candidate["sha256"]:
        raise ValueError("STOP Vite HTTP close comparison drift")
    shared = ("#53159340471 PASS", "#164616108519", head["head"])
    fields = shared + (candidate["scope"], candidate["actor"], candidate["refusal"], candidate["shutdown"],
                       report.name, candidate["unconfirmed"], candidate["expected"], post["fixture"], "SQLite 3.53.2",
                       head["ram_case"], "FULL (2)", head["busy_case"], post["busy_fixture"],
                       "RecoveryRequiredNotAuthorized", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "TransactionState::None",
                       head["fixture"], head["case"], head["busy_fixture"], head["sha"], "#8285989764",
                       "#53168580039 PENDING_UNQUALIFIED", "#164645204568")
    audit = shared + (post["sha"], "#53158361547 PASS", "#164613011548",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS",
                      "M32_091_ACTION_IO_119_PASS", "P3a 11/11", "P3b 4/4", candidate["driver"], candidate["child"], candidate["marker"], report.name)
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP Vite HTTP close scope or Chromium audit drift")
    if entry.get("current_phase") in (SERVER_RESOURCES_PHASE, EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_server_resources(entry, section, audit_block)
    markers = audit[4:10] + (candidate["marker"],)  + ("SQLite 3.53.2", "synchronous=FULL", candidate["expected"], "#53158361547 PASS", "SQLITE_BUSY", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "RecoveryRequiredNotAuthorized", "#53168580039 PENDING_UNQUALIFIED",
               "#164645204568", "#8285989764", "#164616108519", candidate["scope"],
               head["busy_case"], "checkpoint PASSIVE", "TransactionState::None", "trois fermetures explicites", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24125440/23977984/24580096")
    parent = (593, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_server_resources(entry, section, audit_block):
    candidate = {'scope': 'SERVER_RESOURCES_WINDOWS_CI_ONLY',
     'actor': '550661cb2eefe4854075a56912f4cfefd0c29fbd',
     'report': 'docs/qualification/M3_2_M32_091_SERVER_RESOURCES_20270101.md',
     'sha256': 'b25b334638d2a53514cf87b00155daf9dbf646e3cdfa0053b5eaac4e974b49ef',
     'refusal': 'p2b_actor_rejects_unqualified_v6_and_query_only',
     'shutdown': 'p2b_actor_shutdown_and_drop_revoke_cloned_clients',
     'expected': 'WorkerRejectedAfterClose',
     'unconfirmed': 'StartupUnconfirmed',
     'step': 44,
     'driver': '4337ee0513692622b7b7ebe45cda845ac3f03226',
     'child': 'a041658694d723fa0b0bd64cb29ea02e3bd15ef5',
     'marker': 'M32_091_VITE_HTTP_CLOSE_AND_EXIT_PASS',
     'samples': 'M32_091_VITE_WIN32_RESOURCE_SAMPLES',
     'totals': 'M32_091_VITE_HTTP_TOTALS',
     'positions': [1, 60, 119],
     'cases_per_mode': 119,
     'runtime_admission': False,
     'recovery_authorized': False,
     'independent_review': False,
     'new_tests': 0}
    post = entry.get("m32_593_postmain_observation")
    head = entry.get("m32_594_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "bf131264b9ce5d667230f7591a75d27be2c238e34645a8acba711cfabd8ed929"
            or entry.get("m32_091_server_resources_candidate") != candidate):
        raise ValueError("STOP server resource evidence drift")
    report = ROOT / candidate["report"]
    if hashlib.sha256(report.read_text(encoding="utf-8").encode()).hexdigest() != candidate["sha256"]:
        raise ValueError("STOP server resource comparison drift")
    shared = ("#53169268929 PASS", "#164647413364", head["head"])
    fields = shared + (candidate["scope"], candidate["actor"], candidate["refusal"], candidate["shutdown"],
                       report.name, candidate["unconfirmed"], candidate["expected"], post["fixture"], "SQLite 3.53.2",
                       head["ram_case"], "FULL (2)", head["busy_case"], post["busy_fixture"],
                       "RecoveryRequiredNotAuthorized", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "TransactionState::None",
                       head["fixture"], head["case"], head["busy_fixture"], head["sha"], "#8291453719",
                       "#53202923528 PENDING_UNQUALIFIED", "#164753957656")
    audit = shared + (post["sha"], "#53168580039 PASS", "#164645204568",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS",
                      "M32_091_ACTION_IO_119_PASS", "P3a 11/11", "P3b 4/4", candidate["driver"], candidate["child"], candidate["marker"], candidate["samples"], candidate["totals"], report.name)
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP server resource scope or Chromium audit drift")
    if entry.get("current_phase") in (EVENT_ROW_BOUNDS_PHASE, OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_event_row_bounds(entry, section, audit_block)
    markers = audit[4:10] + (candidate["marker"], candidate["samples"], candidate["totals"]) + ("SQLite 3.53.2", "synchronous=FULL", candidate["expected"], "#53168580039 PASS", "SQLITE_BUSY", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "RecoveryRequiredNotAuthorized", "#53202923528 PENDING_UNQUALIFIED",
               "#164753957656", "#8291453719", "#164647413364", candidate["scope"],
               head["busy_case"], "checkpoint PASSIVE", "TransactionState::None", "trois fermetures explicites", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24358912/25526272/25120768")
    parent = (594, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_event_row_bounds(entry, section, audit_block):
    candidate = {'scope': 'P3B_EVENT_ROW_BOUNDS_RAM_ONLY',
     'actor': '1d6306a6c06cf741d2aee31070ec5363e1aeb064',
     'report': 'docs/qualification/M3_2_M32_068_091_EVENT_ROW_BOUNDS_20270101.md',
     'sha256': '4beb0daa46e6f2c85b9fd09957024c905ee45f62d23dcb673da7eb23f7bed656',
     'refusal': 'p2b_actor_rejects_unqualified_v6_and_query_only',
     'shutdown': 'p2b_actor_shutdown_and_drop_revoke_cloned_clients',
     'expected': 'WorkerRejectedAfterClose',
     'unconfirmed': 'StartupUnconfirmed',
     'steps': [35, 44, 55],
     'service': 'd3ac2068fcea4b9cf3a7b4396912665653af8f8c',
     'p3b': 'fb666f677513bd79affa51e5bbb86d695feae203',
     'max_units': 160,
     'max_name_bytes': 480,
     'driver': '4337ee0513692622b7b7ebe45cda845ac3f03226',
     'child': 'a041658694d723fa0b0bd64cb29ea02e3bd15ef5',
     'marker': 'M32_091_VITE_HTTP_CLOSE_AND_EXIT_PASS',
     'samples': 'M32_091_VITE_WIN32_RESOURCE_SAMPLES',
     'totals': 'M32_091_VITE_HTTP_TOTALS',
     'positions': [1, 60, 119],
     'cases_per_mode': 119,
     'runtime_admission': False,
     'recovery_authorized': False,
     'independent_review': False,
     'new_tests': 0}
    post = entry.get("m32_594_postmain_observation")
    head = entry.get("m32_595_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "555ad64b49f275913d927cefbb04359dbd6fe14bd0a885b2bcded95e91ab2b96"
            or entry.get("m32_068_091_event_row_bounds_candidate") != candidate):
        raise ValueError("STOP event row bounds evidence drift")
    report = ROOT / candidate["report"]
    if hashlib.sha256(report.read_text(encoding="utf-8").encode()).hexdigest() != candidate["sha256"]:
        raise ValueError("STOP event row bounds comparison drift")
    shared = ("#53203513716 PASS", "#164755844722", head["head"])
    fields = shared + (candidate["scope"], candidate["actor"], candidate["refusal"], candidate["shutdown"],
                       report.name, candidate["unconfirmed"], candidate["expected"], post["fixture"], "SQLite 3.53.2",
                       head["ram_case"], "FULL (2)", head["busy_case"], post["busy_fixture"],
                       "RecoveryRequiredNotAuthorized", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "TransactionState::None",
                       head["fixture"], head["case"], head["busy_fixture"], head["sha"], "#8292069946",
                       "#53206796586 PENDING_UNQUALIFIED", "#164766261162")
    audit = shared + (post["sha"], "#53202923528 PASS", "#164753957656",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS",
                      "M32_091_ACTION_IO_119_PASS", "P3a 11/11", "P3b 4/4", candidate["driver"], candidate["child"], candidate["marker"], candidate["samples"], candidate["totals"], "8/8 sockets", "4411/4411 réponses", "0 interruption", report.name)
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP event row bounds scope or Chromium audit drift")
    if entry.get("current_phase") in (OPEN_REVIEW_PHASE, LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_open_review(entry, section, audit_block)
    markers = audit[4:10] + (candidate["marker"], "160 unités UTF-16", "4411/4411 réponses", candidate["samples"], candidate["totals"]) + ("SQLite 3.53.2", "synchronous=FULL", candidate["expected"], "#53202923528 PASS", "SQLITE_BUSY", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "RecoveryRequiredNotAuthorized", "#53206796586 PENDING_UNQUALIFIED",
               "#164766261162", "#8292069946", "#164755844722", candidate["scope"],
               head["busy_case"], "checkpoint PASSIVE", "TransactionState::None", "trois fermetures explicites", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24195072/24797184/24772608")
    parent = (595, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_open_review(entry, section, audit_block):
    candidate = {'scope': 'OPEN_REVIEW_DOCUMENTATION_ONLY',
     'actor': '1d6306a6c06cf741d2aee31070ec5363e1aeb064',
     'report': 'docs/qualification/M3_2_M32_OPEN_REVIEW_20270101.md',
     'sha256': 'a848d3809f91f06392f77f85296a3b911ae29361b188c822695475eb942fade6',
     'refusal': 'p2b_actor_rejects_unqualified_v6_and_query_only',
     'shutdown': 'p2b_actor_shutdown_and_drop_revoke_cloned_clients',
     'expected': 'WorkerRejectedAfterClose',
     'unconfirmed': 'StartupUnconfirmed',
     'steps': [35, 44, 55],
     'service': 'd3ac2068fcea4b9cf3a7b4396912665653af8f8c',
     'p3b': 'fb666f677513bd79affa51e5bbb86d695feae203',
     'max_units': 160,
     'max_name_bytes': 480,
     'driver': '4337ee0513692622b7b7ebe45cda845ac3f03226',
     'child': 'a041658694d723fa0b0bd64cb29ea02e3bd15ef5',
     'marker': 'M32_091_VITE_HTTP_CLOSE_AND_EXIT_PASS',
     'samples': 'M32_091_VITE_WIN32_RESOURCE_SAMPLES',
     'totals': 'M32_091_VITE_HTTP_TOTALS',
     'positions': [1, 60, 119],
     'cases_per_mode': 119,
     'runtime_admission': False,
     'recovery_authorized': False,
     'independent_review': False,
     'new_tests': 0,
     'open_ids': ['M32-008',
                  'M32-025',
                  'M32-026',
                  'M32-027',
                  'M32-030',
                  'M32-031',
                  'M32-032',
                  'M32-033',
                  'M32-034',
                  'M32-035',
                  'M32-036',
                  'M32-039',
                  'M32-040',
                  'M32-041',
                  'M32-042',
                  'M32-043',
                  'M32-044',
                  'M32-045',
                  'M32-046',
                  'M32-047',
                  'M32-048',
                  'M32-067',
                  'M32-068',
                  'M32-077',
                  'M32-085',
                  'M32-087',
                  'M32-088',
                  'M32-089',
                  'M32-090',
                  'M32-091',
                  'M32-097',
                  'M32-098',
                  'M32-099',
                  'M32-100',
                  'M32-102',
                  'M32-103']}
    post = entry.get("m32_595_postmain_observation")
    head = entry.get("m32_596_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "32f120204f1f5c48a308548806c72569a5cdd8c1d33e585e0c488833242f03f2"
            or entry.get("m32_open_review_candidate") != candidate):
        raise ValueError("STOP open review evidence drift")
    report = ROOT / candidate["report"]
    if hashlib.sha256(report.read_text(encoding="utf-8").encode()).hexdigest() != candidate["sha256"]:
        raise ValueError("STOP open review comparison drift")
    rows = re.findall(r"^[|] (M32-[0-9]{3}) [|]", report.read_text(encoding="utf-8"), re.M)
    if rows != candidate["open_ids"]:
        raise ValueError("STOP open review table drift")
    shared = ("#53207585862 PASS", "#164768764703", head["head"])
    fields = shared + (candidate["scope"], candidate["actor"], candidate["refusal"], candidate["shutdown"],
                       report.name, candidate["unconfirmed"], candidate["expected"], post["fixture"], "SQLite 3.53.2",
                       head["ram_case"], "FULL (2)", head["busy_case"], post["busy_fixture"],
                       "RecoveryRequiredNotAuthorized", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "TransactionState::None",
                       head["fixture"], head["case"], head["busy_fixture"], head["sha"], "#8292701914",
                       "#53210806677 PENDING_UNQUALIFIED", "#164778971921")
    audit = shared + (post["sha"], "#53206796586 PASS", "#164766261162",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS",
                      "M32_091_ACTION_IO_119_PASS", "P3a 11/11", "P3b 4/4", candidate["driver"], candidate["child"], candidate["marker"], candidate["samples"], candidate["totals"], "8/8 sockets", "4411/4411 réponses", "0 interruption", report.name)
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP open review scope or Chromium audit drift")
    if entry.get("current_phase") in (LEASE_CONFLICT_PHASE, OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_lease_conflict(entry, section, audit_block)
    markers = audit[4:10] + (candidate["marker"], "160 unités UTF-16", "4411/4411 réponses", candidate["samples"], candidate["totals"]) + ("SQLite 3.53.2", "synchronous=FULL", candidate["expected"], "#53206796586 PASS", "SQLITE_BUSY", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "RecoveryRequiredNotAuthorized", "#53210806677 PENDING_UNQUALIFIED",
               "#164778971921", "#8292701914", "#164768764703", candidate["scope"],
               head["busy_case"], "checkpoint PASSIVE", "TransactionState::None", "trois fermetures explicites", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24248320/25399296/25128960")
    parent = (596, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_lease_conflict(entry, section, audit_block):
    candidate = {'scope': 'READ_LEASE_CONFLICT_DISPOSABLE_ONLY',
     'actor': '1d6306a6c06cf741d2aee31070ec5363e1aeb064',
     'report': 'docs/qualification/M3_2_M32_039_READ_LEASE_CONFLICT_20270102.md',
     'sha256': '775e1da915185cec7f7697757aacae276b7bb865a4ed905cd283921d355d7ae5',
     'refusal': 'p2b_actor_rejects_unqualified_v6_and_query_only',
     'shutdown': 'p2b_actor_shutdown_and_drop_revoke_cloned_clients',
     'expected': 'WorkerRejectedAfterClose',
     'unconfirmed': 'StartupUnconfirmed',
     'steps': [35, 44, 55, 75],
     'service': 'd3ac2068fcea4b9cf3a7b4396912665653af8f8c',
     'p3b': 'fb666f677513bd79affa51e5bbb86d695feae203',
     'max_units': 160,
     'max_name_bytes': 480,
     'driver': '4337ee0513692622b7b7ebe45cda845ac3f03226',
     'child': 'a041658694d723fa0b0bd64cb29ea02e3bd15ef5',
     'marker': 'M32_091_VITE_HTTP_CLOSE_AND_EXIT_PASS',
     'samples': 'M32_091_VITE_WIN32_RESOURCE_SAMPLES',
     'totals': 'M32_091_VITE_HTTP_TOTALS',
     'positions': [1, 60, 119],
     'cases_per_mode': 119,
     'runtime_admission': False,
     'recovery_authorized': False,
     'independent_review': False,
     'new_tests': 0,
     'lease_test': '7dd78ce9e482adc5464edc2ee7a844edfb62f37d',
     'lease_path': 'tools/test_m3_2_g3_win_read_lease_toy.py',
     'lease_digest': '820819ffe69e73e27658c5512eaf29c628e770cf1e32bbf65a82d014277633ae',
     'read_first': 'M32_039_READ_FIRST_WRITE_REFUSED_32_LEASE_CLOSED_PASS',
     'write_first': 'M32_039_WRITE_FIRST_LEASE_REFUSED_32_WRITER_CLOSED_PASS',
     'expected_error': 32,
     'lease_status': 'NEW_HEAD_AND_POSTMAIN_REQUIRED',
     'g2b_accepted': False}
    post = entry.get("m32_596_postmain_observation")
    head = entry.get("m32_597_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "27450c59ffae6c8e2b1fc857d320a612fc49e2836ee1edf20d6a399e2e48f273"
            or entry.get("m32_039_lease_candidate") != candidate):
        raise ValueError("STOP lease conflict evidence drift")
    report = ROOT / candidate["report"]
    if hashlib.sha256(report.read_text(encoding="utf-8").encode()).hexdigest() != candidate["sha256"]:
        raise ValueError("STOP lease conflict comparison drift")
    if entry.get("current_phase") == LEASE_CONFLICT_PHASE:
        test_text = (ROOT / candidate["lease_path"]).read_text(encoding="utf-8")
        if hashlib.sha256(test_text.encode()).hexdigest() != candidate["lease_digest"]:
            raise ValueError("STOP lease test evidence drift")


    shared = ("#53211673235 PASS", "#164781711773", head["head"])
    fields = shared + (candidate["scope"], candidate["actor"], candidate["refusal"], candidate["shutdown"],
                       report.name, candidate["unconfirmed"], candidate["expected"], post["fixture"], "SQLite 3.53.2",
                       head["ram_case"], "FULL (2)", head["busy_case"], post["busy_fixture"],
                       "RecoveryRequiredNotAuthorized", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "TransactionState::None",
                       head["fixture"], head["case"], head["busy_fixture"], head["sha"], "#8303044013",
                       "#53274135831 PENDING_UNQUALIFIED", "#164981471062")
    audit = shared + (post["sha"], "#53210806677 PASS", "#164778971921",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS",
                      "M32_091_ACTION_IO_119_PASS", "P3a 11/11", "P3b 4/4", candidate["driver"], candidate["child"], candidate["marker"], candidate["samples"], candidate["totals"], "8/8 sockets", "4411/4411 réponses", "0 interruption", report.name)
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP lease conflict scope or Chromium audit drift")
    if entry.get("current_phase") in (OVERLAP_PHASE, *G2D_REVIEW_PHASES):
        return guard_overlap(entry, section, audit_block)
    markers = audit[4:10] + (candidate["marker"], "160 unités UTF-16", "4411/4411 réponses", candidate["samples"], candidate["totals"]) + ("SQLite 3.53.2", "synchronous=FULL", candidate["expected"], "#53210806677 PASS", "SQLITE_BUSY", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "RecoveryRequiredNotAuthorized", "#53274135831 PENDING_UNQUALIFIED",
               "#164981471062", "#8303044013", "#164781711773", candidate["scope"],
               head["busy_case"], "checkpoint PASSIVE", "TransactionState::None", "trois fermetures explicites", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24121344/23851008/24592384")
    parent = (597, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_overlap(entry, section, audit_block):
    candidate = {'scope': 'OVERLAPPING_READERS_DISPOSABLE_ONLY',
     'actor': '1d6306a6c06cf741d2aee31070ec5363e1aeb064',
     'report': 'docs/qualification/M3_2_M32_039_OVERLAPPING_READERS_20270102.md',
     'sha256': 'f88304b9ad08e0afb480a6be3db1cc5e31bad93127b14cced7cae5cd1d4310f8',
     'refusal': 'p2b_actor_rejects_unqualified_v6_and_query_only',
     'shutdown': 'p2b_actor_shutdown_and_drop_revoke_cloned_clients',
     'expected': 'WorkerRejectedAfterClose',
     'unconfirmed': 'StartupUnconfirmed',
     'steps': [35, 44, 55, 75],
     'service': 'd3ac2068fcea4b9cf3a7b4396912665653af8f8c',
     'p3b': 'fb666f677513bd79affa51e5bbb86d695feae203',
     'max_units': 160,
     'max_name_bytes': 480,
     'driver': '4337ee0513692622b7b7ebe45cda845ac3f03226',
     'child': 'a041658694d723fa0b0bd64cb29ea02e3bd15ef5',
     'marker': 'M32_091_VITE_HTTP_CLOSE_AND_EXIT_PASS',
     'samples': 'M32_091_VITE_WIN32_RESOURCE_SAMPLES',
     'totals': 'M32_091_VITE_HTTP_TOTALS',
     'positions': [1, 60, 119],
     'cases_per_mode': 119,
     'runtime_admission': False,
     'recovery_authorized': False,
     'independent_review': False,
     'new_tests': 0,
     'lease_test': '613da8491f922156ddee73532daf5c40382dc2be',
     'lease_path': 'tools/test_m3_2_g3_win_read_lease_toy.py',
     'lease_digest': '093d438e7636628b33097652622b1bf1e1998f8c11890d071a6fa4ba5952a131',
     'read_first': 'M32_039_READ_FIRST_WRITE_REFUSED_32_LEASE_CLOSED_PASS',
     'write_first': 'M32_039_WRITE_FIRST_LEASE_REFUSED_32_WRITER_CLOSED_PASS',
     'expected_error': 32,
     'lease_status': 'NEW_HEAD_AND_POSTMAIN_REQUIRED',
     'g2b_accepted': False,
     'overlap': 'M32_039_OVERLAP_FILE_ID_32_32_32_WRITE_OPEN_AFTER_RELEASE_PASS',
     'released': 'M32_039_READ_OPEN_AFTER_WRITER_RELEASE_PASS',
     'identity_source': '7f673f405c54139d05070c9adf142c71f0fc480f',
     'post_release_identity_proven': False,
     'interprocess_proven': False}
    post = entry.get("m32_597_postmain_observation")
    head = entry.get("m32_598_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "994801171d1596889b22b1cf3661419e6f9af6a3247ca0a974fb4a0d126479f5"
            or entry.get("m32_039_overlap_candidate") != candidate):
        raise ValueError("STOP overlap evidence drift")
    report = ROOT / candidate["report"]
    if hashlib.sha256(report.read_text(encoding="utf-8").encode()).hexdigest() != candidate["sha256"]:
        raise ValueError("STOP overlap comparison drift")
    test_text = (ROOT / candidate["lease_path"]).read_text(encoding="utf-8")
    if hashlib.sha256(test_text.encode()).hexdigest() != candidate["lease_digest"]:
        raise ValueError("STOP overlap test evidence drift")
    if set(head["lease_markers"]) != {candidate["write_first"], candidate["read_first"]}:
        raise ValueError("STOP #598 marker drift")

    shared = ("#53274551881 PASS", "#164982816241", head["head"])
    fields = shared + (candidate["scope"], candidate["actor"], candidate["refusal"], candidate["shutdown"],
                       report.name, candidate["unconfirmed"], candidate["expected"], post["fixture"], "SQLite 3.53.2",
                       head["ram_case"], "FULL (2)", head["busy_case"], post["busy_fixture"],
                       "RecoveryRequiredNotAuthorized", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "TransactionState::None",
                       head["fixture"], head["case"], head["busy_fixture"], head["sha"], "#8305220634",
                       "#53287512218 PENDING_UNQUALIFIED", "#165024223297")
    audit = shared + (post["sha"], "#53274135831 PASS", "#164981471062",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS",
                      "M32_091_ACTION_IO_119_PASS", "P3a 11/11", "P3b 4/4", candidate["driver"], candidate["child"], candidate["marker"], candidate["samples"], candidate["totals"], "8/8 sockets", "4411/4411 réponses", "0 interruption", report.name)
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP overlap scope or Chromium audit drift")
    if entry.get("current_phase") in G2D_REVIEW_PHASES:
        return guard_g2d_review(entry, section, audit_block)
    markers = ("M32-039 ouverte", "code 32", "chevauchement") + audit[4:10] + (candidate["marker"], "160 unités UTF-16", "4411/4411 réponses", candidate["samples"], candidate["totals"]) + ("SQLite 3.53.2", "synchronous=FULL", candidate["expected"], "#53274135831 PASS", "SQLITE_BUSY", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "RecoveryRequiredNotAuthorized", "#53287512218 PENDING_UNQUALIFIED",
               "#165024223297", "#8305220634", "#164982816241", candidate["scope"],
               head["busy_case"], "checkpoint PASSIVE", "TransactionState::None", "trois fermetures explicites", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24125440/24633344/24600576")
    parent = (598, head["sha"], head["pending_run"], head["pending_job"],
              head["job"], head["journal"])
    return parent, (head["head"], head["run"]), markers


def guard_g2d_review(entry, section, audit_block):
    candidate = entry["m32_039_overlap_candidate"]
    post = entry.get("m32_598_postmain_observation")
    head = entry.get("m32_599_observation")
    # Keep the complete CI records pinned, including the per-mode samples.
    records = json.dumps([post, head], sort_keys=True, separators=(",", ":")).encode()
    if (hashlib.sha256(records).hexdigest() != "52e9f7dd0c5289c708ef59ced13d174ebe47a81cc32b1d9ea1db68064a246599"
            or entry.get("m32_041_review", {}).get("scope") != "G2D_DOCUMENTARY_REFUSAL_ONLY"):
        raise ValueError("STOP G2-D records drift")
    if (post["step_80_cases"] != entry["m32_041_review"]["cases"]
            or set(head["step_80_cases"]) != set(post["step_80_cases"])
            or set(head["lease_markers"]) != {candidate[k] for k in ("read_first", "write_first", "overlap", "released")}):
        raise ValueError("STOP G2-D review and #599 attribution drift")
    report = ROOT / candidate["report"]
    shared = ("#53287947322 PASS", "#165025608166", head["head"])
    fields = shared + (candidate["scope"], candidate["actor"], candidate["refusal"], candidate["shutdown"],
                       report.name, candidate["unconfirmed"], candidate["expected"], post["fixture"], "SQLite 3.53.2",
                       head["ram_case"], "FULL (2)", head["busy_case"], post["busy_fixture"],
                       "RecoveryRequiredNotAuthorized", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "TransactionState::None",
                       head["fixture"], head["case"], head["busy_fixture"], head["sha"], "#8309257675",
                       "#53311857315 PENDING_UNQUALIFIED", "#165100602378")
    audit = shared + (post["sha"], "#53287512218 PASS", "#165024223297",
                      "M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS",
                      "M32_091_CONNECT_AUDIT_119_PASS", "M32_091_CONTEXT_AND_CHILD_CLOSED_PASS",
                      "M32_091_ACTION_IO_119_PASS", "P3a 11/11", "P3b 4/4", candidate["driver"], candidate["child"], candidate["marker"], candidate["samples"], candidate["totals"], "8/8 sockets", "4411/4411 réponses", "0 interruption", report.name)
    if not all(token in section for token in fields) or not all(token in audit_block for token in audit):
        raise ValueError("STOP G2-D review scope or Chromium audit drift")
    historic = ("M32-041 SCOPED_CLOSURE_CANDIDATE", "BLOCKED_BEFORE_OPEN", "G2D NOT_AUTHORIZED", "M32-039 ouverte", "code 32", "chevauchement") + audit[4:10] + (candidate["marker"], "160 unités UTF-16", "4411/4411 réponses", candidate["samples"], candidate["totals"]) + ("SQLite 3.53.2", "synchronous=FULL", candidate["expected"], "#53287512218 PASS", "SQLITE_BUSY", "WAIT_TIMEOUT", "WAIT_OBJECT_0", "RecoveryRequiredNotAuthorized", "#53311857315 PENDING_UNQUALIFIED",
               "#165100602378", "#8309257675", "#165025608166", candidate["scope"],
               head["busy_case"], "checkpoint PASSIVE", "TransactionState::None", "trois fermetures explicites", "183 contrôles de passation",
               "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY", "prospective NOT_STARTED",
               "G5 non signé", "PENDING_EXTERNAL_ATTESTATION(21/3/2)", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "M32-009 QUALIFIED_SCOPED", "R2 STOP avant SQLite",
               "R1 global NON PROVEN", "M32-068 ouverte", "Aucune liaison Tauri", "Aucun IPC writer",
               "M32-091 ouverte", "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED",
               "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT", "Aucune récupération", "Aucun lancement Tauri",
               "M32-025 ouverte", "M32-026 et M32-030 ouvertes", "47 noms distincts",
               "Aucune interruption interne attestée", "Aucun avis indépendant",
               "Les quatre volets de M32-025 restent incomplets", "Aucune preuve de continuité du prédécesseur",
               "Aucune conclusion de stabilité applicative", "M32_091_STATIC_WIN32_RESOURCE_SAMPLES",
               "M32_091_P3_RENDERER_SAMPLES", "239/236/236", "24395776/25026560/25235456")
    prior = (ROOT / "docs/continuity/NEXT.md").read_text(encoding="utf-8").split("\n\n")
    if not any(all(t in block for t in historic) for block in prior[1:]):
        raise ValueError("STOP M32-041 candidate checkpoint drift")
    decision = entry["m32_041_review"]["qualification"]
    source, postmain = decision["head"], decision["postmain"]
    markers = ("M32-041 QUALIFIED_SCOPED", "G2D_DOCUMENTARY_REFUSAL_ONLY", "BLOCKED_BEFORE_OPEN",
               "G2D NOT_AUTHORIZED", "Quiescence NOT_PROVEN", "NOT_ASSESSED", "NOT_RESERVED",
               "#53311857315 PASS", "M32-038 QUALIFIED_SCOPED", "APPROVED_POLICY_ONLY",
               "prospective NOT_STARTED", "G5 non signé", "M32-022 QUALIFIED_SCOPED",
               "R5 global NON PROVEN", "R2 STOP avant SQLite", "M32-009 QUALIFIED_SCOPED",
               "Aucune liaison Tauri", "Aucun IPC writer", "Aucune récupération",
               "M32_SECURITY_PREFLIGHT_STOP", "M32_CSP_UNCONFIGURED", "M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT",
               f"#{source['job']}", f"#{postmain['job']}", f"#{decision['journal']}",
               f"postmain #{postmain['run']} PASS")
    parent = (600, postmain["sha"], postmain["run"], postmain["job"], source["job"], decision["journal"])
    if entry["current_phase"] == CONSENT_PHASE:
        if not any(all(t in block for t in markers) for block in prior[1:]):
            raise ValueError("STOP M32-041 qualified checkpoint drift")
        observed = entry["m32_601_observation"]
        payload = json.dumps(observed, sort_keys=True, separators=(",", ":")).encode()
        if hashlib.sha256(payload).hexdigest() != "afd3c779e95c61db12cba77809e82ec16eb412737a7369b7361b2e869a38f95b":
            raise ValueError("STOP #601 evidence drift")
        source, postmain = observed["head"], observed["postmain"]
        parent = (601, postmain["sha"], postmain["run"], postmain["job"], source["job"], observed["journal"])
        markers = markers[:-4] + (
            "M32-008 ouverte", "NO_OPERATOR_REQUEST", "Durée préalable non établie",
            f"#{source['job']}", f"#{postmain['job']}", f"#{observed['journal']}",
            f"postmain #{postmain['run']} PASS",
        )
    return parent, (source["sha"], source["run"]), markers


def guard_dated_status(short, entry, leads, checklist):
    if entry.get("current_phase") == CONSENT_PHASE:
        page = checklist.partition("- [ ] **M32-008**")[2].partition("\n- [")[0]
        notice = entry.get("m32_008_review")
        pinned = json.dumps(notice, sort_keys=True, separators=(",", ":")).encode()
        if (hashlib.sha256(pinned).hexdigest() != "780222183f8c1a0789fd002ec59a13fb5e1ea96909d92c9564ec558cf1eb2fbb"
                or not all(t in page for t in ("OPEN_NOT_ACCEPTED", "NO_OPERATOR_REQUEST",
                                               "Durée préalable non établie", "#6393215331", "#6395247470",
                                               Path(notice["report"]).name))):
            raise ValueError("STOP M32-008 disclosure or consumed consent drift")
    if entry.get("current_phase") in G2D_REVIEW_PHASES:
        review = qualification_041(checklist)
        if (review is None or entry.get("m32_041_review") != review
                or entry.get("m32_041_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_041_qualification") != review["qualification"]):
            raise ValueError("STOP M32-041 scope drift")
    if entry.get("current_phase") == OVERLAP_PHASE:
        lease = entry.get("m32_039_overlap_candidate")
        page = checklist.partition("- [ ] **M32-039**")[2].partition("\n- [")[0]
        if not isinstance(lease, dict) or not all(lease.get(k) and lease[k] in page
                for k in ("scope", "lease_test", "read_first", "write_first", "overlap", "released")):
            raise ValueError("STOP M32-039 overlap markers missing")
    if entry.get("current_phase") == LEASE_CONFLICT_PHASE:
        lease = entry.get("m32_039_lease_candidate")
        page = checklist.partition("- [ ] **M32-039**")[2].partition("\n- [")[0]
        if not isinstance(lease, dict) or not all(lease.get(k) and lease[k] in page
                for k in ("scope", "lease_test", "read_first", "write_first")):
            raise ValueError("STOP M32-039 lease markers missing")
    if entry.get("current_phase") == OPEN_REVIEW_PHASE:
        review = entry.get("m32_open_review_candidate")
        if not isinstance(review, dict):
            raise ValueError("STOP missing open review")
        expected = re.findall(r"^- \[ \] [*][*](M32-[0-9]{3})[*][*]", checklist, re.M)
        if review.get("open_ids") != expected or len(set(expected)) != 36:
            raise ValueError("STOP open review inventory drift")
        page = checklist.partition("- [ ] **M32-068**")[2].partition("\n- [")[0]
        if not all(review.get(k) and review[k] in page for k in ("scope", "actor", "service", "p3b")):
            raise ValueError("STOP M32-068 event row evidence drift")
    if entry.get("current_phase") == EVENT_ROW_BOUNDS_PHASE:
        page = checklist.partition("- [ ] **M32-068**")[2].partition("\n- [")[0]
        bounds = entry.get("m32_068_091_event_row_bounds_candidate")
        if not isinstance(bounds, dict) or not all(bounds.get(key) and bounds[key] in page
                for key in ("scope", "actor", "service", "p3b")):
            raise ValueError("STOP M32-068 event row evidence drift")
    sha, run, closed = guard_checkpoint(short, entry, leads, checklist)
    try:
        day = date.fromisoformat(entry["date"])
    except (TypeError, KeyError, ValueError) as exc:
        raise ValueError("STOP invalid checkpoint date") from exc
    stamp = day.strftime("%d/%m/%Y")
    line = next((line for line in short.splitlines() if line.startswith("main=")), "")
    if f"date={day.isoformat()}" not in line:
        raise ValueError("STOP short date drift")
    for path, lead in leads.items():
        if not lead.startswith(f"**{stamp} — "):
            raise ValueError("STOP checkpoint date drift " + path)
    phase = entry.get("current_phase")
    # The first count belongs to the branch. A matching main count cannot
    # stand in for it when both values happen to be identical.
    counts_in_short = re.findall(r"(?<![\d/])(\d+/\d+)(?![\d/])", line)
    branch_count = f"{closed}/{104-closed}"
    if not counts_in_short or counts_in_short[0] != branch_count:
        raise ValueError("STOP short count drift")
    if phase in HOSTED_PHASES:
        main_count = f"{entry.get('qualified_closed')}/{entry.get('qualified_open')}"
        if (counts_in_short != [branch_count, main_count]
                or f"· {branch_count} branche, {main_count} main qualifiées ·" not in line):
            raise ValueError("STOP short count drift")
    scoped_phase = "SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED"
    if phase in (*REPLY_PHASES, SERVICE_PHASE, READER_PHASE, COMMAND_PHASE, LIFETIME_PHASE, "M32_024_029_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED", "M32_010_084_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED",
                 "M32_010_R1_FIXTURE_CLAIM_REFUSAL_HEAD_CI_REQUIRED",
                 "M32_022_R5_REFUSAL_WITHOUT_REPAIR_HEAD_CI_REQUIRED",
                 "M32_021_FICTIONAL_RAM_PROVENANCE_HEAD_CI_REQUIRED",
                 "M32_011_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED",
                 "M32_012_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED",
                 "M32_011_HELD_CHAIN_FINAL_PATH_HEAD_CI_REQUIRED",
                 "M32_012_OBSERVED_ANCESTOR_ABA_HEAD_CI_REQUIRED",
                 "M32_013_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED",
                 "M32_018_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED",
                 "M32_016_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED",
                 "M32_016_DISTINCT_SIDECARS_HEAD_CI_REQUIRED",
                 "M32_018_CONTROLLED_TRIAD_SUBSTITUTION_HEAD_CI_REQUIRED"):
        # Shared qualified baseline. The independent substitution candidate
        # records a pending push, never a successful postmain for PR 530.
        triad = phase == "M32_018_CONTROLLED_TRIAD_SUBSTITUTION_HEAD_CI_REQUIRED"
        closing_sidecars = phase == "M32_016_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED"
        closing_triad = phase == "M32_018_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED"
        closing_main = phase == "M32_013_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED"
        refusal_only = phase in ("M32_022_R5_REFUSAL_WITHOUT_REPAIR_HEAD_CI_REQUIRED",
                                 "M32_010_R1_FIXTURE_CLAIM_REFUSAL_HEAD_CI_REQUIRED",
                                 *REPLY_PHASES, SERVICE_PHASE, READER_PHASE, COMMAND_PHASE, LIFETIME_PHASE, "M32_024_029_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED", "M32_010_084_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED")
        provenance = refusal_only or phase == "M32_021_FICTIONAL_RAM_PROVENANCE_HEAD_CI_REQUIRED"
        closing_chain = provenance or phase == "M32_011_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED"
        closing_ancestors = closing_chain or phase == "M32_012_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED"
        chain_candidate = closing_ancestors or phase == "M32_011_HELD_CHAIN_FINAL_PATH_HEAD_CI_REQUIRED"
        ancestor_candidate = chain_candidate or phase == "M32_012_OBSERVED_ANCESTOR_ABA_HEAD_CI_REQUIRED"
        sidecars_checked = closing_sidecars or closing_triad or closing_main or ancestor_candidate
        qualified_counts = (53, 51) if closing_main else (52, 52)
        counts = (54, 53, 51) if closing_triad else (53 if closing_sidecars else 52, 52, 52)
        sidecar_status = "SCOPED_CLOSURE_CANDIDATE" if closing_sidecars else "OPEN_NOT_ACCEPTED"
        if closing_main or ancestor_candidate:
            # The observations for M32-013 stay attached to PR 532.
            main_status = "MERGED_PENDING_POSTMAIN" if ancestor_candidate else "SCOPED_CLOSURE_CANDIDATE"
            if chain_candidate:
                main_status = "QUALIFIED_SCOPED"
            triad_status = "QUALIFIED_SCOPED" if ancestor_candidate else "MERGED_PENDING_POSTMAIN"
            sidecar_status = "QUALIFIED_SCOPED"
            delegated = qualification_013(checklist)
            sidecars = qualification_016(checklist)
            substitutions = qualification_018(checklist)
            if (delegated is None or entry.get("m32_013_delegated_main_qualification") != delegated
                    or entry.get("m32_013_status") != main_status
                    or sidecars is None or entry.get("m32_016_sidecar_qualification") != sidecars
                    or entry.get("m32_016_qualified_postmain") != {"sha":"1d646bd8f7c0be9093ceac4916cd1d6981a21628","run":51237450422,"job":158265455186,"status":"COMPLETED_SUCCESS_EXACT_MAIN","journal":7979519513}
                    or substitutions is None or entry.get("m32_018_substitution_qualification") != substitutions
                    or entry.get("m32_018_status") != triad_status
                    or any(f"- [x] **M32-{n}**" not in checklist for n in ("013", "016", "018"))):
                raise ValueError("STOP M32-013 scoped candidate phase promotion")
            if ancestor_candidate:
                counts = (57, 56, 48) if closing_chain else (56 if closing_ancestors else 55, 55, 49)
                ancestor_status = "SCOPED_CLOSURE_CANDIDATE" if closing_ancestors else "OPEN_NOT_ACCEPTED"
                if closing_chain:
                    ancestor_status = "QUALIFIED_SCOPED" if provenance else "MERGED_PENDING_POSTMAIN"
                if provenance:
                    if phase in (COMMAND_PHASE, READER_PHASE, SERVICE_PHASE, *REPLY_PHASES):
                        counts = (64 if phase == SERVICE_PHASE else 63, 63, 41)
                        if phase in REPLY_PHASES:
                            counts = (65 if phase in R5_CLOSURE_PHASES else 64, 64, 40)
                            if phase in HOSTED_PHASES:
                                counts = (66 if phase in OWNER_PHASES else 65, 65, 39)
                                if phase in WIRE_PHASES:
                                    counts = (67 if phase == REFUSAL_CANDIDATE_PHASE else 66, 66, 38)
                                    if phase in SAMPLE_PHASES:
                                        counts = (69, 69, 35) if phase in G2D_REVIEW_PHASES else (68, 68, 36) if phase in REVIEW_PHASES else (67, 67, 37)
                    elif phase == LIFETIME_PHASE:
                        counts = (63, 61, 43)
                    elif phase == "M32_024_029_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED":
                        counts = (61, 59, 45)
                    else:
                        counts = (59 if phase == "M32_010_084_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED" else 57, 57, 47)
                candidate = entry.get("m32_012_candidate")
                if (entry.get("m32_018_qualified_postmain") != {"sha":"d4e0b513a21360ae2ca0e1f81eacebc8d9cabf01","run":51248389512,"job":158301463669,"status":"COMPLETED_SUCCESS_EXACT_MAIN","journal":7985647328}
                        or entry.get("m32_012_status") != ancestor_status
                        or candidate != {"scope":"R2_OBSERVED_ANCESTOR_REPLACEMENT_BEFORE_XOPEN_DISPOSABLE_ONLY","blob":"4a371ec391e1cda8983505d8bf62c60b5b5d26b6","test":"m32_r23_pinned_ancestors_and_actual_sqlite_handle_match_on_fresh_fixture","targets":["fictional-profile","database"],"local_execution":"NOT_RUN","new_standalone_tests":0,"expected_same_main_file_id":True,"expected_restoration_refusal":True,"unobserved_aba_excluded":False,"atomic_custody_proven":False,"runtime_admission":False,"writer_admission":False,"operator_acceptance":False}
                        or ("- [x] **M32-012**" if closing_ancestors else "- [ ] **M32-012**") not in checklist
                        or not all(candidate[k] in checklist for k in ("blob", "scope", "test"))):
                    raise ValueError("STOP M32-012 candidate phase promotion")
                if chain_candidate:
                    proof_status = "COMPLETED_SUCCESS_EXACT_MAIN" if closing_ancestors else "PENDING_UNQUALIFIED"
                    qualified_counts = (56, 48) if provenance else (55, 49)
                    chain_status = "SCOPED_CLOSURE_CANDIDATE" if closing_chain else "OPEN_NOT_ACCEPTED"
                    if refusal_only:
                        qualified_counts = (59, 45) if phase == LIFETIME_PHASE else (57, 47)
                        if phase == COMMAND_PHASE:
                            qualified_counts = (61, 43)
                        elif phase in (READER_PHASE, SERVICE_PHASE, *REPLY_PHASES):
                            qualified_counts = (64, 40) if phase in LINEAGE_PHASES else (63, 41)
                            if phase in HOSTED_PHASES:
                                qualified_counts = (66, 38) if phase in QUALIFIED_OWNER_PHASES else (65, 39)
                                if phase in SAMPLE_PHASES:
                                    qualified_counts = (69, 35) if phase in G2D_REVIEW_PHASES else (68, 36) if phase in REVIEW_PHASES else (67, 37)
                        chain_status = "QUALIFIED_SCOPED"
                    elif provenance:
                        chain_status = "MERGED_PENDING_POSTMAIN"
                    chain = entry.get("m32_011_candidate")
                    if (entry.get("m32_013_qualified_postmain") != {"sha":"6c4c1ee88921d2f7972428cdfcc9a70eda386dbc","run":51287717271,"job":158430820067,"status":"COMPLETED_SUCCESS_EXACT_MAIN","journal":7987636953}
                            or entry.get("m32_012_source_ci") != {"head":"5d1042d1ca26c00bdfd33adea8d7e4b6406b75fc","run":51288355091,"job":158432959791,"step":55,"named_case_passed":True,"postmain_at_checkpoint":proof_status}
                            or entry.get("m32_011_status") != chain_status
                            or chain != {"scope":"R2_HELD_CHAIN_FINAL_PATH_REFUSALS_DISPOSABLE_ONLY","blob":"29d372648761c0d7592b4e897ac5088b6b2f30de","test":"m32_p1_r2_held_parent_handles_and_main_id_stop_at_unmapped_shm","local_execution":"NOT_RUN","new_standalone_tests":0,"sqlite_openers":0,"final_name_api":"GetFinalPathNameByHandleW","refusal_targets":["junction","alternate_data_stream","device_path","verbatim_path","wrong_final_name"],"unobserved_aba_excluded":False,"atomic_custody_proven":False,"runtime_admission":False,"writer_admission":False,"operator_acceptance":False}
                            or ("- [x] **M32-011**" if closing_chain else "- [ ] **M32-011**") not in checklist
                            or not all(chain[k] in checklist for k in ("blob", "scope", "test"))):
                        raise ValueError("STOP M32-011 candidate phase promotion")
                    if closing_chain:
                        # The narrow observations remain attached to PRs 535 and 536.
                        held = qualification_011(checklist)
                        observed = qualification_012(checklist)
                        if (held is None or entry.get("m32_011_chain_qualification") != held
                                or observed is None or entry.get("m32_012_ancestor_qualification") != observed
                                or entry.get("m32_011_source_ci") != {"head":"c0902a3e23318f2b61f3c2caed4e1d15c98482ec","run":51301276265,"job":158476683164,"step":55,"named_case_passed":True,"postmain_at_checkpoint":"COMPLETED_SUCCESS_EXACT_MAIN"}):
                            raise ValueError("STOP M32-011 scoped closure provenance")
                        if provenance:
                            ram = entry.get("m32_021_candidate")
                            closing_r5 = phase in R5_CLOSURE_PHASES
                            lineage_status = "SCOPED_CLOSURE_CANDIDATE" if closing_r5 else "OPEN_NOT_ACCEPTED"
                            if phase in HOSTED_PHASES:
                                lineage_status = "QUALIFIED_SCOPED"
                            lineage_mark = "x" if closing_r5 else " "
                            if (entry.get("m32_012_qualified_postmain") != {"sha":"ebe50c77604020e7a20f55c3d5e5145441bcf05b","run":51336083098,"job":158595232255,"status":"COMPLETED_SUCCESS_EXACT_MAIN","journal":7993766410}
                                    or entry.get("m32_021_status") != lineage_status
                                    or ram != {"scope":"R5_PREOPENED_FICTIONAL_RAM_IDENTITY_AND_LINEAGE_ONLY","blob":"18eb3c626094972b9835f1308ceebde66ed1bd70","test":"m32_r5_intact_ram_database_requires_independent_profile_and_lineage","versions":[6,7],"local_sql_only":{"conforming":2,"refused":18,"integrity_ok":20,"inspection_changes":0},"local_rust":"NOT_RUN","new_sqlite_openers":0,"real_profile_authenticated":False,"real_journal_proven":False,"global_r5_proven":False,"runtime_admission":False,"writer_admission":False,"operator_acceptance":False}
                                    or f"- [{lineage_mark}] **M32-021**" not in checklist
                                    or ("- [x] **M32-022**" if phase in REFUSAL_CHECKED_PHASES else "- [ ] **M32-022**") not in checklist
                                    or not all(ram[k] in checklist for k in ("blob", "scope", "test"))):
                                raise ValueError("STOP M32-021 fictional provenance promotion")
                            if refusal_only:
                                parent, source, markers = guard_r5_refusal(entry, checklist)
                            else:
                                parent = (538, "7bac34fefbd86bc2a6f9343429f91920ed71ebf9", 51340041954, None, 158597269847, 7993783942)
                                source = ("0d224d3aac1dd1610389f61f5c4f30a0627dc40c", 51336684943)
                                markers = (ram["scope"], ram["blob"], ram["test"], "M32-021 ouverte",
                                           "#7993766410", "#7993783942", "#158597269847", "#158595232255",
                                           "PENDING_UNQUALIFIED", "M32-012 QUALIFIED_SCOPED",
                                           "M32-011 MERGED_PENDING_POSTMAIN", "NON PROVEN/STOP")
                        else:
                            parent = (537, "ebe50c77604020e7a20f55c3d5e5145441bcf05b", 51336083098, None, 158566785141, 7993164062)
                            source = ("a42d353000111ba10cca3ea0b1c3c9d24206d19b", 51327731939)
                            markers = (held["scope"], held["test_blob"], held["postmain_sha"],
                                       "#7993149297", "#7993164062", "PENDING_UNQUALIFIED", "#158566785141",
                                       "M32-012 MERGED_PENDING_POSTMAIN", "M32-011 SCOPED_CLOSURE_CANDIDATE",
                                       "NON PROVEN/STOP")
                    elif closing_ancestors:
                        # PR 535 establishes the limited observation. The PR 536 push is still pending.
                        observed = qualification_012(checklist)
                        if (observed is None or entry.get("m32_012_ancestor_qualification") != observed
                                or entry.get("m32_011_source_ci") != {"head":"c0902a3e23318f2b61f3c2caed4e1d15c98482ec","run":51301276265,"job":158476683164,"step":55,"named_case_passed":True,"postmain_at_checkpoint":"PENDING_UNQUALIFIED"}):
                            raise ValueError("STOP M32-012 scoped closure provenance")
                        parent = (536, "b8ada83efad60c9959a259af40f9eb11fc2d6949", 51326709666, None, 158476683164, 7991704274)
                        source = ("c0902a3e23318f2b61f3c2caed4e1d15c98482ec", 51301276265)
                        markers = (observed["scope"], observed["test_blob"], observed["postmain_sha"],
                                   "#7991686202", "#7991704274", "PENDING_UNQUALIFIED", "#158476683164",
                                   "M32-012 SCOPED_CLOSURE_CANDIDATE", "M32-011 ouverte", "NON PROVEN/STOP")
                    else:
                        parent = (535, "d5c762eb12b6a48a84ac6aee74e81ed4c17b2fa2", 51300588930, None, 158432959791, 7987656108)
                        source = ("5d1042d1ca26c00bdfd33adea8d7e4b6406b75fc", 51288355091)
                        markers = (chain["scope"], chain["blob"], chain["test"], chain["final_name_api"],
                                   "#7987636953", "#7987656108", "PENDING_UNQUALIFIED", "#158432959791",
                                   "M32-013 QUALIFIED_SCOPED", "M32-012 ouverte", "NON PROVEN/STOP")
                else:
                    qualified_counts = (54, 50)
                    parent = (534, "6c4c1ee88921d2f7972428cdfcc9a70eda386dbc", 51287717271, None, 158303299668, 7985665048)
                    source = ("f735a1df9379a192a5165e99b3554c5a0f68308b", 51248941267)
                    markers = (candidate["scope"], candidate["blob"], candidate["test"],
                               "#7985647328", "#7985665048", "PENDING_UNQUALIFIED", "#158303299668",
                               "M32-018 QUALIFIED_SCOPED", "M32-013 MERGED_PENDING_POSTMAIN", "NON PROVEN/STOP")
            else:
                counts = (55, 54, 50)
                parent = (533, "d4e0b513a21360ae2ca0e1f81eacebc8d9cabf01", 51248389512, None, 158267182765, 7979531411)
                source = ("56bdd865f3cabd9608d4f1dd4588ebccb51652b1", 51237965470)
                markers = (delegated["scope"], delegated["test_blob"], delegated["postmain_sha"],
                           "#7979549427", "#7979531411", "#7979519513", "PENDING_UNQUALIFIED", "#158267182765",
                           "M32-016 QUALIFIED_SCOPED", "M32-018 MERGED_PENDING_POSTMAIN", "M32-013 SCOPED_CLOSURE_CANDIDATE")
        elif closing_triad:
            # PR 531 supplies the five cases. PR 532 has no postmain attestation here.
            sidecar_status = "MERGED_PENDING_POSTMAIN"
            observed = qualification_018(checklist)
            sidecars = qualification_016(checklist)
            candidate = entry.get("m32_018_candidate")
            if (observed is None or entry.get("m32_018_substitution_qualification") != observed
                    or sidecars is None or entry.get("m32_016_sidecar_qualification") != sidecars
                    or entry.get("m32_018_status") != "SCOPED_CLOSURE_CANDIDATE"
                    or not isinstance(candidate, dict)
                    or any(candidate.get(k) != observed[k] for k in ("targets", "scope"))
                    or candidate.get("blob") != observed["test_blob"]
                    or any(candidate.get(k) is not False for k in (
                        "atomic_custody_proven", "unobserved_aba_proven", "opaque_sqlite_mapping_proven",
                        "runtime_admission", "writer_admission", "operator_acceptance"))
                    or "- [x] **M32-018**" not in checklist):
                raise ValueError("STOP M32-018 scoped candidate phase promotion")
            parent = (532, "1d646bd8f7c0be9093ceac4916cd1d6981a21628", 51237450422, None, 158198232460, 7977837829)
            source = ("215a1ad557cc3e5a3d5a3407ccc251997b27bcf7", 51217263640)
            markers = (observed["scope"], observed["test_blob"], observed["postmain_sha"],
                       "#7977826307", "#7977837829", "PENDING_UNQUALIFIED", "#158198232460",
                       "M32-016 MERGED_PENDING_POSTMAIN", "M32-018 SCOPED_CLOSURE_CANDIDATE")
        elif closing_sidecars:
            # Evidence comes from PR 530. The pending PR 531 push is not that evidence.
            sidecars = qualification_016(checklist)
            if (sidecars is None or entry.get("m32_016_sidecar_qualification") != sidecars
                    or entry.get("m32_016_source_ci") != {"run":51123924383,"job":157876540071,"head":"2c641817f1b0be523ca21b576720db90349fe799","step":55,"named_case_passed":True,"postmain_at_checkpoint":"COMPLETED_SUCCESS_EXACT_MAIN"}
                    or entry.get("m32_018_status") != "OPEN_NOT_ACCEPTED"
                    or entry.get("m32_018_candidate") != {"scope":"R4_CONTROLLED_TRIAD_FILEID_SUBSTITUTION_DISPOSABLE_ONLY","blob":"9189c8c50b4e474e3be8afa0df8896bd33221a51","test":"r4_preheld_wal_main_shm_native_identity_triad_aba_poison_disposable","targets":["main","-wal","-shm"],"new_standalone_tests":0,"local_execution":"NOT_RUN","opaque_sqlite_mapping_proven":False,"atomic_custody_proven":False,"unobserved_aba_proven":False,"runtime_admission":False,"writer_admission":False,"operator_acceptance":False}
                    or "- [ ] **M32-018**" not in checklist):
                raise ValueError("STOP M32-016 candidate phase promotion")
            parent = (531, "d63cfca17dfe59554e44f03b146ce463177478aa", 51216576021, None, 158026004786, 7974647843)
            source = ("d171427f8d86d002d048c0c3e67b96c6d9de3684", 51166777073)
            markers = (sidecars["scope"], sidecars["owned_vfs_blob"], sidecars["postmain_sha"],
                       "#7974629122", "#7974647843", "PENDING_UNQUALIFIED", "#158026004786")
        elif triad:
            parent = (530, "ca1cbe08f13e4521a7c7a070a34d3773ab1a47d2", 51165894391, None, 157876540071, 7967123138)
            source = ("2c641817f1b0be523ca21b576720db90349fe799", 51123924383)
            markers = ("R4_CONTROLLED_TRIAD_FILEID_SUBSTITUTION_DISPOSABLE_ONLY", "9189c8c50b4e474e3be8afa0df8896bd33221a51",
                       "#7967123138", "PENDING_UNQUALIFIED", "#157876540071")
            if (entry.get("m32_016_source_ci") != {"run":51123924383,"job":157876540071,"head":"2c641817f1b0be523ca21b576720db90349fe799","step":55,"named_case_passed":True,"postmain_at_checkpoint":"PENDING_UNQUALIFIED"}
                    or entry.get("m32_018_status") != "OPEN_NOT_ACCEPTED"
                    or entry.get("m32_018_candidate") != {"scope":"R4_CONTROLLED_TRIAD_FILEID_SUBSTITUTION_DISPOSABLE_ONLY","blob":"9189c8c50b4e474e3be8afa0df8896bd33221a51","test":"r4_preheld_wal_main_shm_native_identity_triad_aba_poison_disposable","targets":["main","-wal","-shm"],"new_standalone_tests":0,"local_execution":"NOT_RUN","opaque_sqlite_mapping_proven":False,"atomic_custody_proven":False,"unobserved_aba_proven":False,"runtime_admission":False,"writer_admission":False,"operator_acceptance":False}
                    or "- [ ] **M32-018**" not in checklist
                    or any(t not in checklist for t in markers[:2])):
                raise ValueError("STOP M32-018 candidate phase promotion")
        else:
            parent = (529, "fd2b515d667dbb35119b62e97a4c4bea222076e2", 50732358578, 156548956334, 156535257867, 7907450545)
            source = ("e38f78b56f0da08d2c61a1c0361dbd003cef343a", 50728033065)
            markers = ("R4_DISTINCT_ROLLBACK_JOURNAL_WAL_SHM_STOCK_WIN32_DISPOSABLE_ONLY", "#7907450545")
        if (entry.get("parent_pr"), sha, run, entry.get("parent_postmain_job"),
                entry.get("parent_windows_job"), entry.get("issue38_comment")) != parent:
            raise ValueError("STOP R4 candidate phase promotion")
        proof = qualification_020(checklist)
        if (proof is None or entry.get("m32_020_explicit_limit_qualification") != proof
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or (closed, entry.get("main_closed"), entry.get("main_open")) != counts
                or (entry.get("qualified_closed"), entry.get("qualified_open")) != qualified_counts
                or qualification_017(checklist) is None
                or entry.get("m32_017_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_017_qualified_postmain") != {"sha":"02569cf1ffba3fcbd637c7d3ec23fadbc51872f9", "run":50674292662, "job":156365189887, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7894262668}
                or qualification_014(checklist) is None
                or entry.get("m32_014_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_014_qualified_postmain") != {"sha":"93aa0bea73cb31b43d9c585c365007671151a0cf", "run":50717973816, "job":156503422401, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7900945389}
                or entry.get("m32_020_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_020_qualified_postmain") != {"sha":"fd2b515d667dbb35119b62e97a4c4bea222076e2", "run":50732358578, "job":156548956334, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7907450545}
                or entry.get("m32_016_status") != sidecar_status
                or entry.get("m32_016_candidate") != {"scope":"R4_DISTINCT_ROLLBACK_JOURNAL_WAL_SHM_STOCK_WIN32_DISPOSABLE_ONLY","blob":"551b3240721f40bc595fcbfa18362180ffeb6786","test":"m32_r4_default_win32_wal_shm_sidecar_identity_and_reader_snapshot_disposable","local_execution":"NOT_RUN","new_standalone_tests":0,"external_mapping_only":True,"internal_mapping_proven":False,"exhaustive_lifetime_proven":False,"atomic_custody_proven":False,"aba_proven":False,"runtime_admission":False,"writer_admission":False,"operator_acceptance":False}
                or entry.get("m32_014_candidate") != {"scope":"R3_TWO_WINDOWS_PROCESSES_MAIN_NATIVE_LOCK_PHASES_DISPOSABLE_ONLY","blob":"614e17e5d4e989505dc88ca7635f4b2c6563d0c7","test":"m32_r3_win32_native_reserved_pending_exclusive_phase_matrix_without_sqlite_writer","local_execution":"NOT_RUN","new_standalone_tests":0,"child_reuses_test_entry":True,"runtime_admission":False,"writer_admission":False,"operator_acceptance":False}
                or "- [x] **M32-020**" not in checklist
                or ("- [x] **M32-016**" if sidecars_checked else "- [ ] **M32-016**") not in checklist
                or any(entry.get(k) is not False for k in ("requirement_acceptance", "runtime_admitted", "historical_execution", "semantic_equivalence", "old_pr35_admitted", "old_pr215_admitted", "m32_092_scanner_verified"))
                or any(f"- [ ] **M32-{n}**" not in checklist for n in (
                    ("025", "077", "102") if phase in (LIFETIME_PHASE, COMMAND_PHASE, READER_PHASE, SERVICE_PHASE, *REPLY_PHASES) else
                    ("023", "025", "028", "077", "102") if phase == "M32_024_029_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED"
                    else ("023", "024", "025", "028", "029", "077", "102")))
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_019(checklist) is None
                or entry.get("m32_019_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_019_qualified_postmain") != {"sha":"8079354c23b21e940a732ae92f7bc5dc4a9fe7ec", "run":50664792024, "job":156335388556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7892617898}
                or qualification_015(checklist) is None
                or entry.get("m32_015_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_015_close_qualification") != qualification_015(checklist)
                or entry.get("m32_015_qualified_postmain") != {"sha":"de49eeed007f6d8e38565c7b14a43439f1a9956b", "run":50489206219, "job":155787904401, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7874124735}
                or qualification_064(checklist) is None
                or entry.get("m32_064_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_064_persistence_qualification") != qualification_064(checklist)
                or qualification_078(checklist) is None
                or entry.get("m32_078_matrix_qualification") != qualification_078(checklist)
                or any(qualification_security(checklist, task) is None for task in ("M32-092", "M32-093"))):
            raise ValueError("STOP R4 sidecar candidate phase promotion")
        if entry.get("source_ci_head") != source[0]:
            raise ValueError("STOP source CI proof drift R4 sidecar")
        if entry.get("source_ci_run") != source[1]:
            raise ValueError("STOP source CI unlinked R4 sidecar")
        for path, lead in leads.items():
            if not all(token in lead for token in markers + ("551b3240721f40bc595fcbfa18362180ffeb6786", "FUTURE_POSTMAIN_REQUIRED", "#160 CLOSED", "NO_RUNTIME_ADMISSION")):
                raise ValueError("STOP R4 sidecar candidate lead drift " + path)
    elif phase == "M32_020_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_020(checklist)
        if (proof is None or entry.get("m32_020_explicit_limit_qualification") != proof
                or (entry.get("parent_pr"), sha, run) != (528, proof["postmain_sha"], proof["postmain_run"])
                or entry.get("parent_postmain_job") != proof["postmain_job"]
                or entry.get("parent_windows_job") != proof["source_ci_job"]
                or entry.get("issue38_comment") != proof["journal_comment"]
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (52, 51, 53)
                or (entry.get("qualified_closed"), entry.get("qualified_open")) != (52, 52)
                or qualification_017(checklist) is None
                or entry.get("m32_017_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_017_qualified_postmain") != {"sha":"02569cf1ffba3fcbd637c7d3ec23fadbc51872f9", "run":50674292662, "job":156365189887, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7894262668}
                or qualification_014(checklist) is None
                or entry.get("m32_014_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_014_qualified_postmain") != {"sha":"93aa0bea73cb31b43d9c585c365007671151a0cf", "run":50717973816, "job":156503422401, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7900945389}
                or entry.get("m32_020_status") != "SCOPED_CLOSURE_CANDIDATE"
                or entry.get("m32_014_candidate") != {"scope":"R3_TWO_WINDOWS_PROCESSES_MAIN_NATIVE_LOCK_PHASES_DISPOSABLE_ONLY","blob":"614e17e5d4e989505dc88ca7635f4b2c6563d0c7","test":"m32_r3_win32_native_reserved_pending_exclusive_phase_matrix_without_sqlite_writer","local_execution":"NOT_RUN","new_standalone_tests":0,"child_reuses_test_entry":True,"runtime_admission":False,"writer_admission":False,"operator_acceptance":False}
                or "- [x] **M32-020**" not in checklist
                or "- [ ] **M32-016**" not in checklist
                or any(entry.get(k) is not False for k in ("requirement_acceptance", "runtime_admitted", "historical_execution", "semantic_equivalence", "old_pr35_admitted", "old_pr215_admitted", "m32_092_scanner_verified"))
                or any(f"- [ ] **M32-{n}**" not in checklist for n in ("023","024","025","028","029","077","102"))
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_019(checklist) is None
                or entry.get("m32_019_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_019_qualified_postmain") != {"sha":"8079354c23b21e940a732ae92f7bc5dc4a9fe7ec", "run":50664792024, "job":156335388556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7892617898}
                or qualification_015(checklist) is None
                or entry.get("m32_015_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_015_close_qualification") != qualification_015(checklist)
                or entry.get("m32_015_qualified_postmain") != {"sha":"de49eeed007f6d8e38565c7b14a43439f1a9956b", "run":50489206219, "job":155787904401, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7874124735}
                or qualification_064(checklist) is None
                or entry.get("m32_064_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_064_persistence_qualification") != qualification_064(checklist)
                or qualification_078(checklist) is None
                or entry.get("m32_078_matrix_qualification") != qualification_078(checklist)
                or any(qualification_security(checklist, task) is None for task in ("M32-092", "M32-093"))):
            raise ValueError("STOP M32-020 candidate phase promotion")
        if entry.get("source_ci_head") != proof["source_ci_head"]:
            raise ValueError("STOP source CI proof drift M32-020")
        if entry.get("source_ci_run") != proof["source_ci_run"]:
            raise ValueError("STOP source CI unlinked M32-020")
        for path, lead in leads.items():
            if not all(token in lead for token in (proof["scope"], proof["test_blob"], f"#{proof['journal_comment']}", "FUTURE_POSTMAIN_REQUIRED", "#160 CLOSED", "NO_RUNTIME_ADMISSION")):
                raise ValueError("STOP M32-020 candidate lead drift " + path)
    elif phase == "M32_014_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_014(checklist)
        if (proof is None or entry.get("m32_014_native_lock_qualification") != proof
                or (entry.get("parent_pr"), sha, run) != (527, proof["postmain_sha"], proof["postmain_run"])
                or entry.get("parent_postmain_job") != proof["postmain_job"]
                or entry.get("parent_windows_job") != proof["source_ci_job"]
                or entry.get("issue38_comment") != proof["journal_comment"]
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (51, 50, 54)
                or (entry.get("qualified_closed"), entry.get("qualified_open")) != (51, 53)
                or qualification_017(checklist) is None
                or entry.get("m32_017_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_017_qualified_postmain") != {"sha":"02569cf1ffba3fcbd637c7d3ec23fadbc51872f9", "run":50674292662, "job":156365189887, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7894262668}
                or entry.get("m32_014_status") != "SCOPED_CLOSURE_CANDIDATE"
                or entry.get("m32_014_candidate") != {"scope":"R3_TWO_WINDOWS_PROCESSES_MAIN_NATIVE_LOCK_PHASES_DISPOSABLE_ONLY","blob":"614e17e5d4e989505dc88ca7635f4b2c6563d0c7","test":"m32_r3_win32_native_reserved_pending_exclusive_phase_matrix_without_sqlite_writer","local_execution":"NOT_RUN","new_standalone_tests":0,"child_reuses_test_entry":True,"runtime_admission":False,"writer_admission":False,"operator_acceptance":False}
                or "- [x] **M32-014**" not in checklist
                or any(entry.get(k) is not False for k in ("requirement_acceptance", "runtime_admitted", "historical_execution", "semantic_equivalence", "old_pr35_admitted", "old_pr215_admitted", "m32_092_scanner_verified"))
                or any(f"- [ ] **M32-{n}**" not in checklist for n in ("023","024","025","028","029","077","102"))
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_019(checklist) is None
                or entry.get("m32_019_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_019_qualified_postmain") != {"sha":"8079354c23b21e940a732ae92f7bc5dc4a9fe7ec", "run":50664792024, "job":156335388556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7892617898}
                or qualification_015(checklist) is None
                or entry.get("m32_015_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_015_close_qualification") != qualification_015(checklist)
                or entry.get("m32_015_qualified_postmain") != {"sha":"de49eeed007f6d8e38565c7b14a43439f1a9956b", "run":50489206219, "job":155787904401, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7874124735}
                or qualification_064(checklist) is None
                or entry.get("m32_064_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_064_persistence_qualification") != qualification_064(checklist)
                or qualification_078(checklist) is None
                or entry.get("m32_078_matrix_qualification") != qualification_078(checklist)
                or any(qualification_security(checklist, task) is None for task in ("M32-092", "M32-093"))):
            raise ValueError("STOP M32-014 candidate phase promotion")
        if entry.get("source_ci_head") != proof["source_ci_head"]:
            raise ValueError("STOP source CI proof drift M32-014")
        if entry.get("source_ci_run") != proof["source_ci_run"]:
            raise ValueError("STOP source CI unlinked M32-014")
        for path, lead in leads.items():
            if not all(token in lead for token in (proof["scope"], proof["test_blob"], f"#{proof['journal_comment']}", "FUTURE_POSTMAIN_REQUIRED", "#160 CLOSED", "NO_RUNTIME_ADMISSION")):
                raise ValueError("STOP M32-014 candidate lead drift " + path)
    elif phase == "M32_014_INTERPROCESS_NATIVE_LOCKS_HEAD_CI_REQUIRED":
        proof = qualification_017(checklist)
        if (proof is None or entry.get("m32_017_shm_qualification") != proof
                or (entry.get("parent_pr"), sha, run) != (526, "02569cf1ffba3fcbd637c7d3ec23fadbc51872f9", 50674292662)
                or entry.get("parent_postmain_job") != 156365189887
                or entry.get("parent_windows_job") != 156351085349
                or entry.get("issue38_comment") != 7894262668
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (50, 50, 54)
                or (entry.get("qualified_closed"), entry.get("qualified_open")) != (50, 54)
                or entry.get("m32_017_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_017_qualified_postmain") != {"sha":"02569cf1ffba3fcbd637c7d3ec23fadbc51872f9", "run":50674292662, "job":156365189887, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7894262668}
                or entry.get("m32_014_status") != "OPEN_NOT_ACCEPTED"
                or entry.get("m32_014_candidate") != {"scope":"R3_TWO_WINDOWS_PROCESSES_MAIN_NATIVE_LOCK_PHASES_DISPOSABLE_ONLY","blob":"614e17e5d4e989505dc88ca7635f4b2c6563d0c7","test":"m32_r3_win32_native_reserved_pending_exclusive_phase_matrix_without_sqlite_writer","local_execution":"NOT_RUN","new_standalone_tests":0,"child_reuses_test_entry":True,"runtime_admission":False,"writer_admission":False,"operator_acceptance":False}
                or "- [ ] **M32-014**" not in checklist
                or any(entry.get(k) is not False for k in ("requirement_acceptance", "runtime_admitted", "historical_execution", "semantic_equivalence", "old_pr35_admitted", "old_pr215_admitted", "m32_092_scanner_verified"))
                or any(f"- [ ] **M32-{n}**" not in checklist for n in ("023","024","025","028","029","077","102"))
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_019(checklist) is None
                or entry.get("m32_019_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_019_qualified_postmain") != {"sha":"8079354c23b21e940a732ae92f7bc5dc4a9fe7ec", "run":50664792024, "job":156335388556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7892617898}
                or qualification_015(checklist) is None
                or entry.get("m32_015_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_015_close_qualification") != qualification_015(checklist)
                or entry.get("m32_015_qualified_postmain") != {"sha":"de49eeed007f6d8e38565c7b14a43439f1a9956b", "run":50489206219, "job":155787904401, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7874124735}
                or qualification_064(checklist) is None
                or entry.get("m32_064_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_064_persistence_qualification") != qualification_064(checklist)
                or qualification_078(checklist) is None
                or entry.get("m32_078_matrix_qualification") != qualification_078(checklist)
                or any(qualification_security(checklist, task) is None for task in ("M32-092", "M32-093"))):
            raise ValueError("STOP M32-014 candidate phase promotion")
        if entry.get("source_ci_head") != "d3c88506fe98ee8d63e2d21432f429cbcd5998ae":
            raise ValueError("STOP source CI proof drift M32-014")
        if entry.get("source_ci_run") != 50669805335:
            raise ValueError("STOP source CI unlinked M32-014")
        for path, lead in leads.items():
            if not all(token in lead for token in ("R3_TWO_WINDOWS_PROCESSES_MAIN_NATIVE_LOCK_PHASES_DISPOSABLE_ONLY", "614e17e5d4e989505dc88ca7635f4b2c6563d0c7", "#7894262668", "FUTURE_POSTMAIN_REQUIRED", "#160 CLOSED", "NO_RUNTIME_ADMISSION")):
                raise ValueError("STOP M32-014 candidate lead drift " + path)
    elif phase == "M32_017_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_017(checklist)
        if (proof is None or entry.get("m32_017_shm_qualification") != proof
                or (entry.get("parent_pr"), sha, run) != (525, proof["postmain_sha"], proof["postmain_run"])
                or entry.get("parent_postmain_job") != proof["postmain_job"]
                or entry.get("parent_windows_job") != proof["source_ci_job"]
                or entry.get("issue38_comment") != proof["journal_comment"]
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (50, 49, 55)
                or (entry.get("qualified_closed"), entry.get("qualified_open")) != (50, 54)
                or entry.get("m32_017_status") != "SCOPED_CLOSURE_CANDIDATE"
                or any(entry.get(k) is not False for k in ("requirement_acceptance", "runtime_admitted", "historical_execution", "semantic_equivalence", "old_pr35_admitted", "old_pr215_admitted", "m32_092_scanner_verified"))
                or any(f"- [ ] **M32-{n}**" not in checklist for n in ("023","024","025","028","029","077","102"))
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_019(checklist) is None
                or entry.get("m32_019_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_019_qualified_postmain") != {"sha":"8079354c23b21e940a732ae92f7bc5dc4a9fe7ec", "run":50664792024, "job":156335388556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7892617898}
                or qualification_015(checklist) is None
                or entry.get("m32_015_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_015_close_qualification") != qualification_015(checklist)
                or entry.get("m32_015_qualified_postmain") != {"sha":"de49eeed007f6d8e38565c7b14a43439f1a9956b", "run":50489206219, "job":155787904401, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7874124735}
                or qualification_064(checklist) is None
                or entry.get("m32_064_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_064_persistence_qualification") != qualification_064(checklist)
                or qualification_078(checklist) is None
                or entry.get("m32_078_matrix_qualification") != qualification_078(checklist)
                or any(qualification_security(checklist, task) is None for task in ("M32-092", "M32-093"))):
            raise ValueError("STOP M32-017 candidate phase promotion")
        if entry.get("source_ci_head") != proof["source_ci_head"]:
            raise ValueError("STOP source CI proof drift M32-017")
        if entry.get("source_ci_run") != proof["source_ci_run"]:
            raise ValueError("STOP source CI unlinked M32-017")
        for path, lead in leads.items():
            if not all(token in lead for token in (proof["scope"], proof["test_blob"], f"#{proof['journal_comment']}", "FUTURE_POSTMAIN_REQUIRED", "#160 CLOSED", "NO_RUNTIME_ADMISSION")):
                raise ValueError("STOP M32-017 candidate lead drift " + path)
    elif phase == "M32_019_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_019(checklist)
        if (proof is None or entry.get("m32_019_multiprocess_qualification") != proof
                or (entry.get("parent_pr"), sha, run) != (524, proof["postmain_sha"], proof["postmain_run"])
                or entry.get("parent_postmain_job") != proof["postmain_job"]
                or entry.get("parent_windows_job") != proof["source_ci_job"]
                or entry.get("issue38_comment") != proof["journal_comment"]
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (49, 48, 56)
                or (entry.get("qualified_closed"), entry.get("qualified_open")) != (49, 55)
                or entry.get("m32_019_status") != "SCOPED_CLOSURE_CANDIDATE"
                or any(entry.get(k) is not False for k in ("requirement_acceptance", "runtime_admitted", "historical_execution", "semantic_equivalence", "old_pr35_admitted", "old_pr215_admitted", "m32_092_scanner_verified"))
                or any(f"- [ ] **M32-{n}**" not in checklist for n in ("023","024","025","028","029","077","102"))
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_015(checklist) is None
                or entry.get("m32_015_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_015_close_qualification") != qualification_015(checklist)
                or entry.get("m32_015_qualified_postmain") != {"sha":"de49eeed007f6d8e38565c7b14a43439f1a9956b", "run":50489206219, "job":155787904401, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7874124735}
                or qualification_064(checklist) is None
                or entry.get("m32_064_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_064_persistence_qualification") != qualification_064(checklist)
                or qualification_078(checklist) is None
                or entry.get("m32_078_matrix_qualification") != qualification_078(checklist)
                or any(qualification_security(checklist, task) is None for task in ("M32-092", "M32-093"))):
            raise ValueError("STOP M32-019 candidate phase promotion")
        if entry.get("source_ci_head") != proof["source_ci_head"]:
            raise ValueError("STOP source CI proof drift M32-019")
        if entry.get("source_ci_run") != proof["source_ci_run"]:
            raise ValueError("STOP source CI unlinked M32-019")
        for path, lead in leads.items():
            if not all(token in lead for token in (proof["scope"], proof["test_blob"], f"#{proof['journal_comment']}", "FUTURE_POSTMAIN_REQUIRED", "#160 CLOSED", "NO_RUNTIME_ADMISSION")):
                raise ValueError("STOP M32-019 candidate lead drift " + path)
    elif phase == "M32_015_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_015(checklist)
        if (proof is None or entry.get("m32_015_close_qualification") != proof
                or (entry.get("parent_pr"), sha, run) != (521, proof["postmain_sha"], proof["postmain_run"])
                or entry.get("parent_postmain_job") != proof["postmain_job"]
                or entry.get("parent_windows_job") != proof["source_ci_job"]
                or entry.get("issue38_comment") != proof["journal_comment"]
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (48, 47, 57)
                or (entry.get("qualified_closed"), entry.get("qualified_open")) != (48, 56)
                or entry.get("m32_015_status") != "SCOPED_CLOSURE_CANDIDATE"
                or any(entry.get(k) is not False for k in ("requirement_acceptance", "runtime_admitted", "historical_execution", "semantic_equivalence", "old_pr35_admitted", "old_pr215_admitted", "m32_092_scanner_verified"))
                or any(f"- [ ] **M32-{n}**" not in checklist for n in ("023","024","025","028","029","077","102"))
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_064(checklist) is None
                or entry.get("m32_064_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_064_persistence_qualification") != qualification_064(checklist)
                or qualification_078(checklist) is None
                or entry.get("m32_078_matrix_qualification") != qualification_078(checklist)
                or any(qualification_security(checklist, task) is None for task in ("M32-092", "M32-093"))):
            raise ValueError("STOP M32-015 candidate phase promotion")
        if entry.get("source_ci_head") != proof["source_ci_head"]:
            raise ValueError("STOP source CI proof drift M32-015")
        if entry.get("source_ci_run") != proof["source_ci_run"]:
            raise ValueError("STOP source CI unlinked M32-015")
        for path, lead in leads.items():
            if not all(token in lead for token in (proof["scope"], proof["test_blob"], f"#{proof['journal_comment']}", "FUTURE_POSTMAIN_REQUIRED", "#160 CLOSED", "NO_RUNTIME_ADMISSION")):
                raise ValueError("STOP M32-015 candidate lead drift " + path)
    elif phase == "M32_064_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_064(checklist)
        if (proof is None or entry.get("m32_064_persistence_qualification") != proof
                or (entry.get("parent_pr"), sha, run) != (519, proof["postmain_sha"], proof["postmain_run"])
                or entry.get("parent_postmain_job") != proof["postmain_job"]
                or entry.get("parent_windows_job") != proof["source_ci_job"]
                or entry.get("issue38_comment") != proof["journal_comment"]
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (47, 46, 58)
                or (entry.get("qualified_closed"), entry.get("qualified_open")) != (47, 57)
                or entry.get("m32_064_status") != "SCOPED_CLOSURE_CANDIDATE"
                or any(entry.get(k) is not False for k in ("requirement_acceptance", "runtime_admitted", "historical_execution", "semantic_equivalence", "old_pr35_admitted", "old_pr215_admitted", "m32_092_scanner_verified"))
                or any(f"- [ ] **M32-{n}**" not in checklist for n in ("023","024","025","028","029","077","102"))
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_078(checklist) is None
                or entry.get("m32_078_matrix_qualification") != qualification_078(checklist)
                or any(qualification_security(checklist, task) is None for task in ("M32-092", "M32-093"))):
            raise ValueError("STOP M32-064 candidate phase promotion")
        if entry.get("source_ci_head") != proof["source_ci_head"]:
            raise ValueError("STOP source CI proof drift M32-064")
        if entry.get("source_ci_run") != proof["source_ci_run"]:
            raise ValueError("STOP source CI unlinked M32-064")
        for path, lead in leads.items():
            if not all(token in lead for token in (proof["scope"], proof["test_blob"], f"#{proof['journal_comment']}", "FUTURE_POSTMAIN_REQUIRED", "#160 CLOSED", "NO_RUNTIME_ADMISSION")):
                raise ValueError("STOP M32-064 candidate lead drift " + path)
    elif phase == "M32_092_093_SCOPED_CLOSURE_HEAD_CI_REQUIRED":
        if ((entry.get("parent_pr"), sha, run) != (515, "9a5b1ecebf67f5da45d60510010d7282eff3a928", 50114959245)
                or entry.get("parent_windows_job") != 154497006226
                or entry.get("parent_postmain_job") != 154521545975
                or entry.get("issue38_comment") != 7816214574
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (46, 44, 60)
                or (entry.get("qualified_closed"), entry.get("qualified_open")) != (46, 58)
                or any(entry.get(k) is not False for k in ("requirement_acceptance", "runtime_admitted", "historical_execution", "semantic_equivalence", "old_pr35_admitted", "old_pr215_admitted", "m32_092_scanner_verified"))
                or any(f"- [ ] **M32-{n}**" not in checklist for n in ("023", "024", "025", "028", "029", "077", "102"))
                or any(entry.get(f"m32_{n}_status") != "SCOPED_CLOSURE_CANDIDATE" for n in ("092", "093"))
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_078(checklist) is None
                or entry.get("m32_078_matrix_qualification") != qualification_078(checklist)
                or any(qualification_security(checklist, task) is None for task in ("M32-092", "M32-093"))):
            raise ValueError("STOP M32-092/093 candidate phase promotion")
        if entry.get("security_closure_candidate") != {"scope":"DEPENDABOT_FIXED_ALERTS_1_TO_9_ONLY", "operator_screenshot_journal":7814756586, "security_issue_journal":7814757525, "fixed_alerts":list(range(1,10)), "remaining_open_alert":10, "scanner_directly_accessed":False, "runtime_admission":False, "writer_admission":False, "linux_distribution_authorized":False}:
            raise ValueError("STOP M32-092/093 candidate phase promotion: screenshot boundary")
        if entry.get("m32_029_postmain_qualification") != {"scope":"P2B_RAM_PROGRESS_ONLY", "sha":"9a5b1ecebf67f5da45d60510010d7282eff3a928", "run":50114959245, "job":154521545975, "hard_bound":False, "requirement_acceptance":False}:
            raise ValueError("STOP M32-029 candidate phase promotion")
        if entry.get("source_ci_head") != "d853fdc33d46939154b54b6685fa69fa9629cc1c":
            raise ValueError("STOP source CI proof drift M32-092/093")
        if entry.get("source_ci_run") != 50107968171:
            raise ValueError("STOP source CI unlinked M32-092/093")
        for path, lead in leads.items():
            if not all(token in lead for token in ("VITE_LAUNCH_EDITOR_ALERTS_2_TO_9_FIXED_ONLY", "GLIB_ALERT_1_FIXED_GRAPH_ONLY", "#7814756586", "#7814757525", "COOKIE_10_OPEN", "FUTURE_POSTMAIN_REQUIRED", "OPEN_NOT_REMEDIATED")):
                raise ValueError("STOP M32-092/093 candidate lead drift " + path)
    elif phase == "M32_029_RAM_PROGRESS_HEAD_CI_REQUIRED":
        candidate = entry.get("m32_029_candidate") or {}
        if ((entry.get("parent_pr"), sha, run) != (514, "cf98f31a3ed2fa005144ec757b5cc02143359273", 49975796876)
                or entry.get("parent_windows_job") != 154035602757
                or entry.get("parent_postmain_job") != 154044791308
                or entry.get("issue38_comment") != 7809214053
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (44, 44, 60)
                or (entry.get("qualified_closed"), entry.get("qualified_open")) != (44, 60)
                or any(entry.get(k) is not False for k in ("requirement_acceptance", "runtime_admitted", "historical_execution", "semantic_equivalence", "old_pr35_admitted", "old_pr215_admitted", "m32_092_scanner_verified"))
                or any(f"- [ ] **M32-{n}**" not in checklist for n in ("023", "024", "025", "028", "029", "077", "092", "093"))
                or entry.get("m32_029_status") != "OPEN_NOT_ACCEPTED"
                or entry.get("m32_093_status") != "OPEN_NOT_ACCEPTED"
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_078(checklist) is None
                or entry.get("m32_078_matrix_qualification") != qualification_078(checklist)):
            raise ValueError("STOP M32-029 candidate phase promotion")
        if candidate != {"scope":"P2B_RAM_PROGRESS_ONLY", "actor_blob":"128333e6bb578082b610a1e7f83f3a3d9aea6ec3", "service_blob":"ae300f7ed73a2d85f9d568637f2d4ab52cfd6d95", "manifest_blob":"283fa3385811e0b124586dd224da77c29c0df1b2", "journal":7813649928, "local_rust":"NOT_RUN", "cooperative":True, "hard_bound":False, "runtime_admission":False, "requirement_acceptance":False}:
            raise ValueError("STOP M32-029 candidate phase promotion: progress evidence")
        if entry.get("m32_093_postmain_qualification") != {"scope":"GLIB_LOCK_GRAPH_ONLY", "sha":"cf98f31a3ed2fa005144ec757b5cc02143359273", "run":49975796876, "job":154044791308, "windows_step":57, "linux_step":58, "glib":"0.22.11", "scanner_verified":False, "requirement_acceptance":False}:
            raise ValueError("STOP M32-093 candidate phase promotion: scanner boundary")
        if entry.get("source_ci_head") != "4b66b0b5514d958e64d79e3b509dbd3cf71d518d":
            raise ValueError("STOP source CI proof drift M32-029")
        if entry.get("source_ci_run") != 49973011446:
            raise ValueError("STOP source CI unlinked M32-029")
        for path, lead in leads.items():
            if not all(token in lead for token in ("P2B_RAM_PROGRESS_ONLY", candidate["actor_blob"], candidate["service_blob"], candidate["manifest_blob"], "#7813649928", "FUTURE_POSTMAIN_REQUIRED", "OPEN_NOT_REMEDIATED")):
                raise ValueError("STOP M32-029 candidate lead drift " + path)
    elif phase == "M32_093_GLIB_LOCK_HEAD_CI_REQUIRED":
        candidate = entry.get("m32_093_candidate") or {}
        if (entry.get("parent_pr"), sha, run) != (513, "233156091d6bc20ec111f2ba39f6b9d01db703e2", 49877362185) or entry.get("parent_windows_job") != 153684563593 or entry.get("parent_postmain_job") != 153703437618 or entry.get("issue38_comment") != 7782551807 or entry.get("candidate_status") != phase or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED" or entry.get("postmain_required") is not True or entry.get("m32_093_status") != "OPEN_NOT_ACCEPTED" or "- [ ] **M32-093**" not in checklist or "- [ ] **M32-092**" not in checklist or "- [ ] **M32-077**" not in checklist or (closed, entry.get("main_closed"), entry.get("main_open")) != (44, 44, 60) or (entry.get("qualified_closed"), entry.get("qualified_open")) != (44, 60) or any(entry.get(k) is not False for k in ("requirement_acceptance", "runtime_admitted", "historical_execution", "semantic_equivalence", "old_pr35_admitted", "old_pr215_admitted", "m32_092_scanner_verified")) or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051} or qualification_078(checklist) is None or entry.get("m32_078_matrix_qualification") != qualification_078(checklist):
            raise ValueError("STOP M32-093 candidate phase promotion")
        if candidate != {"scope":"GLIB_LOCK_CANDIDATE_ONLY", "run":49882464877, "head":"a262b9fe885326c507352ab3c34a2663748b6822", "job":153721490202, "journal":7783957821, "lock_sha256":"52dd4c80ee94d5092c843b30ae5e69d4fb8544e45b6b1bda5ec0516b5a700e61", "lock_blob":"288d3dd2634fd00465b12e952306e0a60ee80513", "glib":"0.22.11", "scanner_verified":False, "runtime_admission":False, "requirement_acceptance":False}:
            raise ValueError("STOP M32-093 candidate phase promotion: lock evidence")
        if entry.get("source_ci_head") != "82204c431c7d347c2365f740f721e8fd448152e1":
            raise ValueError("STOP source CI proof drift M32-093")
        if entry.get("source_ci_run") != 49872042800:
            raise ValueError("STOP source CI unlinked M32-093")
        for path, lead in leads.items():
            if not all(token in lead for token in ("GLIB_LOCK_CANDIDATE_ONLY", candidate["lock_sha256"], candidate["lock_blob"], "#49882464877", "#7783957821", "FUTURE_POSTMAIN_REQUIRED", "OPEN_NOT_REMEDIATED")):
                raise ValueError("STOP M32-093 candidate lead drift " + path)
    elif phase in ("M32_077_FICTIONAL_REFUSAL_AND_RESET_HEAD_CI_REQUIRED", "M32_077_FICTIONAL_SESSION_HEAD_CI_REQUIRED", "M32_023_024_RAM_SESSION_HEAD_CI_REQUIRED", "M32_029_RAM_RESPONSE_HEAD_CI_REQUIRED", "M32_025_029_RAM_SHUTDOWN_HEAD_CI_REQUIRED", "M32_028_029_RAM_RECEIPT_HEAD_CI_REQUIRED"):
        session = phase == "M32_077_FICTIONAL_SESSION_HEAD_CI_REQUIRED"
        ram = phase == "M32_023_024_RAM_SESSION_HEAD_CI_REQUIRED"
        response = phase == "M32_029_RAM_RESPONSE_HEAD_CI_REQUIRED"
        shutdown = phase == "M32_025_029_RAM_SHUTDOWN_HEAD_CI_REQUIRED"
        receipt = phase == "M32_028_029_RAM_RECEIPT_HEAD_CI_REQUIRED"
        if receipt:
            parent = (512, "f88df8df64548414623c3b086064de265027f2f1", 49825417302)
            windows, push, journal = 153507767276, 153518906789, 7781317441
            head, source_run = "fbba5fc5fc9f1e8afd160d7d72519a4fca5affcb", 49822310396
            scope = "P2B_RAM_SHUTDOWN_RECEIPT_ONLY"
        elif shutdown:
            parent = (511, "08f9ddaa7890a111e1aec6e1b4730440d7ff5fc8", 49673837495)
            windows, push, journal = 152900520887, 153004802910, 7774439349
            head, source_run = "8b270bc4a0c8959d6b42519d64be6f3b424cfd0a", 49644621592
            scope = "P2B_RAM_SHUTDOWN_WAIT_ONLY"
        elif response:
            parent = (510, "21a5fbf3ce96b341b42b7b37026ae6f37b6d3698", 49634867078)
            windows, push, journal = 152835844942, 152865645554, 7749401096
            head, source_run = "632c828b62a84776e2b4ad2c578490d90747e36e", 49626556390
            scope = "P2B_RAM_RESPONSE_ONLY"
        elif ram:
            parent = (509, "4ca550bf279193cbb5af848b2fdba66ee99a4003", 49620422170)
            windows, push, journal = 152188747236, 152813869288, 7746966804
            head, source_run = "179f72a7b38e6720556647cb6090a7e62a4f5aae", 49440599156
            scope = "P2B_RAM_GENERATION_ONLY"
        elif session:
            parent = (508, "7f5889a0ef5aa4a7f3065be23ddc6310f2e95871", 49435567190)
            windows, push, journal = 152161082580, 152171486491, 7719947852
            head, source_run = "03f010069b83fa1cf570d36d191b65b54cc02d72", 49432541938
            scope = "FICTIONAL_SESSION_ONLY"
        else:
            parent = (507, "0084c5db58d57480ad93180e82ad485ff155daae", 49346907998)
            windows, push, journal = 151845887323, 151857167598, 7718132680
            head, source_run = "8d4377ea7717ac5a4ffef6724c4c930217e414da", 49343772524
            scope = "FICTIONAL_COMMAND_REFUSAL_AND_RESET_ONLY"
        matrix_proof = qualification_078(checklist)
        candidate = entry.get("m32_023_024_candidate" if ram else "m32_077_candidate") or {}
        if response or shutdown or receipt:
            candidate = entry.get("m32_025_029_candidate" if shutdown else "m32_029_candidate") or {}
            if receipt:
                candidate = entry.get("m32_028_029_candidate") or {}
                if (candidate.get("late_completion_receipt") is not True
                        or entry.get("m32_028_status") != "OPEN_NOT_ACCEPTED"
                        or "- [ ] **M32-028**" not in checklist):
                    raise ValueError("STOP M32-028 receipt scope drift")
            if (shutdown or receipt) and (candidate.get("shutdown_wait_seconds") != 5
                             or candidate.get("timeout_error") != "ShutdownUnconfirmed"
                             or entry.get("m32_025_status") != "OPEN_NOT_ACCEPTED"
                             or "- [ ] **M32-025**" not in checklist):
                raise ValueError("STOP M32-025/029 shutdown scope drift")
            if (candidate.get("response_budget_seconds") != 5
                    or candidate.get("transaction_interrupt_proven") is not False
                    or candidate.get("shutdown_bounded") is not False
                    or entry.get("m32_029_status") != "OPEN_NOT_ACCEPTED"
                    or "- [ ] **M32-029**" not in checklist):
                raise ValueError("STOP M32-029 response scope drift")
        if ram or response or shutdown or receipt:
            expected_blob = ("32b18df4787fdfdd283e1b62fa78a53bd40646af" if response
                             else "89b159031e857010da5540ec19d20b9cc26db792")
            if shutdown:
                expected_blob = "b1a4b75c42ed993cde951e68ae6e0d8dbcc0d3ad"
            if receipt:
                expected_blob = "d61d83af50212992233816a51c085887c27f9ad7"
            if (candidate.get("case") != "p2b_actor_shutdown_and_drop_revoke_cloned_clients"
                    or candidate.get("blob") != expected_blob
                    or candidate.get("local_rust") != "NOT_RUN"
                    or any(entry.get(f"m32_{n}_status") != "OPEN_NOT_ACCEPTED"
                           or f"- [ ] **M32-{n}**" not in checklist for n in ("023", "024"))):
                raise ValueError("STOP M32-023/024 RAM scope drift")
        elif (candidate.get("case") != "84-p3a-refused-incomplete-relation-rolls-back"
              or candidate.get("local_chromium") != "PASS_ISOLATED_FIXTURE"):
            raise ValueError("STOP M32-077 browser scope drift")
        if (matrix_proof is None
                or entry.get("m32_078_matrix_qualification") != matrix_proof
                or entry.get("m32_078_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_007_qualified_postmain") != {
                    "sha": "17e3278fe57f690836cdccfae279a79171fa9727", "run": 47646285946,
                    "job": 146071876843, "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": 7457248051,
                }
                or (entry.get("parent_pr"), sha, run) != parent
                or entry.get("parent_windows_job") != windows
                or entry.get("parent_postmain_job") != push
                or entry.get("issue38_comment") != journal
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or entry.get("m32_077_status") != "OPEN_NOT_ACCEPTED"
                or "- [ ] **M32-077**" not in checklist
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (44, 44, 60)
                or (entry.get("qualified_closed"), entry.get("qualified_open")) != (44, 60)
                or any(entry.get(k) is not False for k in (
                    "requirement_acceptance", "runtime_admitted", "historical_execution", "semantic_equivalence",
                    "old_pr35_admitted", "old_pr215_admitted", "m32_092_scanner_verified"))):
            raise ValueError("STOP M32-077 candidate phase promotion")
        if entry.get("source_ci_head") != head:
            raise ValueError("STOP source CI proof drift M32-077")
        if entry.get("source_ci_run") != source_run:
            raise ValueError("STOP source CI unlinked M32-077")
        if (candidate.get("scope") != scope
                or candidate.get("requirement_acceptance") is not False
                or candidate.get("runtime_admission") is not False):
            raise ValueError("STOP M32-077 candidate scope drift")
        for path, lead in leads.items():
            if not all(token in lead for token in (
                    f"postmain #{run} PASS", f"#{push}", f"#{journal}", "M32-077 reste ouverte",
                    candidate["scope"], candidate["case"], "FUTURE_POSTMAIN_REQUIRED")):
                raise ValueError("STOP M32-077 candidate lead drift " + path)
    elif phase == "SOURCE_ONLY_AFTER_QUALIFIED_M32_078":
        matrix_proof = qualification_078(checklist)
        prior_offline = qualification_086(checklist)
        if matrix_proof is None or prior_offline is None:
            raise ValueError("STOP M32-078 or M32-086 qualification absent")
        parent = {
            "sha": matrix_proof["postmain_sha"], "run": matrix_proof["postmain_run"], "job": matrix_proof["postmain_job"],
            "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": matrix_proof["journal_comment"],
        }
        if (entry.get("m32_078_matrix_qualification") != matrix_proof
                or entry.get("m32_078_qualified_postmain") != parent
                or entry.get("m32_078_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_086_offline_qualification") != prior_offline
                or entry.get("m32_086_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_007_qualified_postmain") != {
                    "sha": "17e3278fe57f690836cdccfae279a79171fa9727", "run": 47646285946,
                    "job": 146071876843, "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": 7457248051,
                }
                or entry.get("parent_pr") != 506
                or entry.get("parent_windows_job") != 151732749082
                or entry.get("parent_main") != parent["sha"]
                or entry.get("parent_postmain_run") != parent["run"]
                or entry.get("parent_postmain_job") != parent["job"]
                or entry.get("issue38_comment") != parent["journal"]
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (44, 43, 61)
                or (entry.get("qualified_closed"), entry.get("qualified_open")) != (44, 60)
                or any(entry.get(k) is not False for k in (
                    "requirement_acceptance", "runtime_admitted", "historical_execution", "semantic_equivalence",
                    "old_pr35_admitted", "old_pr215_admitted", "m32_092_scanner_verified"))):
            raise ValueError("STOP M32-078 qualified phase promotion")
        if entry.get("source_ci_head") != "8bb02c7cb45715c62236fc08434d9798f387378d":
            raise ValueError("STOP source CI proof drift M32-078")
        if entry.get("source_ci_run") != 49312278756:
            raise ValueError("STOP source CI unlinked M32-078")
        for path, lead in leads.items():
            if not all(token in lead for token in (
                    f"postmain #{parent['run']} PASS", f"#{parent['job']}", f"#{parent['journal']}",
                    "M32-078 [x] scoped qualifiée", "M32-102 reste ouverte", matrix_proof["scope"],
                    "STEP=31 SUCCESS (24 contrôles)", "STEP=32 SUCCESS (42 contrôles)", "NO_RUNTIME_ADMISSION")):
                raise ValueError("STOP M32-078 qualification lead drift " + path)
    elif phase == "M32_078_MATRIX_AUDIT_HEAD_CI_REQUIRED":
        offline = qualification_086(checklist)
        manual_fields = qualification_054(checklist)
        if offline is None or manual_fields is None:
            raise ValueError("STOP M32-086 or M32-054 qualification absent")
        parent = {
            "sha": offline["postmain_sha"], "run": offline["postmain_run"], "job": offline["postmain_job"],
            "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": offline["journal_comment"],
        }
        if (entry.get("m32_086_offline_qualification") != offline
                or entry.get("m32_086_qualified_postmain") != parent
                or entry.get("m32_086_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_054_event_qualification") != manual_fields
                or entry.get("m32_054_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_007_qualified_postmain") != {
                    "sha": "17e3278fe57f690836cdccfae279a79171fa9727", "run": 47646285946,
                    "job": 146071876843, "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": 7457248051,
                }
                or entry.get("parent_pr") != 505
                or entry.get("parent_windows_job") != 151388252058
                or entry.get("parent_main") != parent["sha"]
                or entry.get("parent_postmain_run") != parent["run"]
                or entry.get("parent_postmain_job") != parent["job"]
                or entry.get("issue38_comment") != parent["journal"]
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (43, 42, 62)
                or (entry.get("qualified_closed"), entry.get("qualified_open")) != (43, 61)
                or any(entry.get(k) is not False for k in (
                    "requirement_acceptance", "runtime_admitted", "historical_execution", "semantic_equivalence",
                    "old_pr35_admitted", "old_pr215_admitted", "m32_092_scanner_verified"))):
            raise ValueError("STOP M32-086 qualified phase promotion")
        if entry.get("source_ci_head") != "ccc61dada5affa4ed1e4fe2f60443e6d653063f6":
            raise ValueError("STOP source CI proof drift M32-086")
        if entry.get("source_ci_run") != 49210311732:
            raise ValueError("STOP source CI unlinked M32-086")
        if (entry.get("m32_078_status") != "OPEN_NOT_ACCEPTED"
                or "- [ ] **M32-078**" not in checklist):
            raise ValueError("STOP M32-078 candidate phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in (
                    f"postmain #{parent['run']} PASS", f"#{parent['job']}", f"#{parent['journal']}",
                    "M32-086 [x] scoped qualifiée", "M32-078 reste ouverte", offline["scope"],
                    "STEP=44 SUCCESS (119/119 × 2)", "SOURCE_AND_FIXTURE_ONLY", "NO_RUNTIME_ADMISSION")):
                raise ValueError("STOP M32-078 candidate lead drift " + path)
    elif phase == "M32_086_OFFLINE_MANUAL_JOURNEY_HEAD_CI_REQUIRED":
        event = qualification_054(checklist)
        disclosure = qualification_083(checklist)
        if event is None or disclosure is None:
            raise ValueError("STOP M32-054 or M32-083 qualification absent")
        parent = {
            "sha": event["postmain_sha"], "run": event["postmain_run"], "job": event["postmain_job"],
            "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": event["journal_comment"],
        }
        if (entry.get("m32_054_event_qualification") != event
                or entry.get("m32_054_qualified_postmain") != parent
                or entry.get("m32_054_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_083_disclosure_qualification") != disclosure
                or entry.get("m32_083_status") != "QUALIFIED_SCOPED"
                or entry.get("m32_007_qualified_postmain") != {
                    "sha": "17e3278fe57f690836cdccfae279a79171fa9727", "run": 47646285946,
                    "job": 146071876843, "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": 7457248051,
                }
                or entry.get("parent_pr") != 504
                or entry.get("parent_windows_job") != 151308203528
                or entry.get("parent_main") != parent["sha"]
                or entry.get("parent_postmain_run") != parent["run"]
                or entry.get("parent_postmain_job") != parent["job"]
                or entry.get("issue38_comment") != parent["journal"]
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (42, 42, 62)
                or (entry.get("qualified_closed"), entry.get("qualified_open")) != (42, 62)
                or any(entry.get(k) is not False for k in (
                    "requirement_acceptance", "runtime_admitted", "historical_execution", "semantic_equivalence",
                    "old_pr35_admitted", "old_pr215_admitted", "m32_092_scanner_verified"))):
            raise ValueError("STOP M32-054 qualified phase promotion")
        if entry.get("source_ci_head") != "d339b50bfd511dc0d750f73d02c93636b6a643c9":
            raise ValueError("STOP source CI proof drift M32-054")
        if entry.get("source_ci_run") != 49185542497:
            raise ValueError("STOP source CI unlinked M32-054")
        expected = {'commit': '182efe00c33e412bd70ae5794a50bcf665346182',
         'driver_blob': '9281d7196d4f61d270dcecc09b213ba7dcfa5451',
         'case': '112-m32070-manual-calendar-dated-event-correction',
         'windows_ci_marker': 'M32_086_OFFLINE_MANUAL_JOURNEY_PASS',
         'requirement_acceptance': False}
        if (entry.get("m32_086_candidate") != expected
                or entry.get("m32_086_status") != "OPEN_NOT_ACCEPTED"
                or "- [ ] **M32-086**" not in checklist):
            raise ValueError("STOP M32-086 candidate drift")
        for path, lead in leads.items():
            if not all(token in lead for token in (
                    f"postmain #{parent['run']} PASS", f"#{parent['job']}", f"#{parent['journal']}",
                    "M32-054 [x] scoped qualifiée", "M32-086 reste ouverte", event["scope"],
                    "STEP=35 SUCCESS (96 + 67 cas)", "STEP=44 SUCCESS (119/119 × 2)",
                    expected["commit"], expected["driver_blob"], f"#{disclosure['journal_comment']}",
                    "SOURCE_AND_FIXTURE_ONLY", "NO_RUNTIME_ADMISSION")):
                raise ValueError("STOP M32-086 candidate lead drift " + path)
    elif phase == scoped_phase:
        proof = qualification(checklist)
        if (proof is None or entry.get("candidate_status") != scoped_phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or entry.get("requirement_acceptance") is not False
                or any(entry.get(k) is not False for k in (
                    "historical_execution", "semantic_equivalence", "runtime_admitted",
                    "old_pr35_admitted", "old_pr215_admitted"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (22, 21, 83)):
            raise ValueError("STOP candidate phase promotion")
        for key in ("registry_ci_status", "registry_ci_run", "registry_ci_head",
                    "registry_ci_job", "registry_ci_step", "registry_sha256"):
            if entry.get(key) != proof[key]:
                raise ValueError("STOP scoped candidate registry proof drift " + key)
        if entry.get("issue38_comment") != proof["journal_comment"]:
            raise ValueError("STOP scoped candidate journal proof drift")
        for path, lead in leads.items():
            if not all(token in lead for token in (
                    proof["registry_ci_head"], f"#{proof['registry_ci_run']}",
                    proof["registry_sha256"], f"#{proof['journal_comment']}")):
                raise ValueError("STOP scoped candidate lead proof drift " + path)
    elif phase == "M32_007_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_007(checklist)
        if (proof is None or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("postmain_required") is not True
                or entry.get("requirement_acceptance") is not False
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (23, 22, 82)
                or entry.get("m32_007_terminal_qualification") != proof):
            raise ValueError("STOP M32-007 candidate phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in (proof["registry_ci_head"], f"#{proof['registry_ci_run']}", proof["registry_blob"], f"#{proof['journal_comment']}")):
                raise ValueError("STOP M32-007 candidate lead drift " + path)
    elif phase == "M32_101_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_101(checklist)
        if (proof is None or qualification_007(checklist) is None or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("requirement_acceptance") is not False or entry.get("postmain_required") is not True
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (24,23,81)
                or entry.get("m32_101_postmain_qualification") != proof
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}):
            raise ValueError("STOP M32-101 candidate phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in (proof["audit_blob"], f"#{proof['journal_final']}", "FUTURE_POSTMAIN_REQUIRED")):
                raise ValueError("STOP M32-101 candidate lead drift " + path)
    elif phase in ("M32_061_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED",
                   "SOURCE_ONLY_CANDIDATE_AFTER_QUALIFIED_M32_061",
                   "M32_053_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED",
                   "M32_079_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED",
                   "M32_060_CALENDAR_MAP_FIXTURE_HEAD_CI_REQUIRED",
                   "M32_058_STRICT_WINDOW_FIXTURE_HEAD_CI_REQUIRED",
                   "M32_060_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED",
                   "M32_060_CANDIDATE_AFTER_PARENT_POSTMAIN_NEW_HEAD_CI_REQUIRED",
                   "SOURCE_ONLY_AFTER_QUALIFIED_M32_060",
                   "M32_058_ACTIVE_CONFLICT_WITNESS_HEAD_CI_REQUIRED",
                   "SOURCE_ONLY_AFTER_QUALIFIED_M32_058",
                   "M32_083_EXPLICIT_READER_DISCLOSURE_HEAD_CI_REQUIRED", "M32_054_FICTIONAL_EVENT_FIELDS_HEAD_CI_REQUIRED"):
        qualified = phase == "SOURCE_ONLY_CANDIDATE_AFTER_QUALIFIED_M32_061"
        calendar_candidate = phase == "M32_053_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED"
        temporal_candidate = phase == "M32_079_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED"
        mapping_candidate = phase == "M32_060_CALENDAR_MAP_FIXTURE_HEAD_CI_REQUIRED"
        mapping_closure = phase == "M32_060_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED"
        window_candidate = phase == "M32_058_STRICT_WINDOW_FIXTURE_HEAD_CI_REQUIRED" or mapping_closure
        mapping_ready = phase == "M32_060_CANDIDATE_AFTER_PARENT_POSTMAIN_NEW_HEAD_CI_REQUIRED"
        conflict_candidate = phase == "M32_058_ACTIVE_CONFLICT_WITNESS_HEAD_CI_REQUIRED"
        disclosure_candidate = phase == "M32_083_EXPLICIT_READER_DISCLOSURE_HEAD_CI_REQUIRED"
        event_candidate = phase == "M32_054_FICTIONAL_EVENT_FIELDS_HEAD_CI_REQUIRED"
        conflict_qualified = phase == "SOURCE_ONLY_AFTER_QUALIFIED_M32_058" or disclosure_candidate or event_candidate
        mapping_qualified = phase == "SOURCE_ONLY_AFTER_QUALIFIED_M32_060" or conflict_candidate or conflict_qualified
        if qualified or calendar_candidate or temporal_candidate or mapping_candidate or window_candidate or mapping_ready or mapping_qualified:
            terminal = {
                "sha": "80f500097bb7c7acd145fa0477901916d832b547",
                "run": 48866465845, "job": 150271011468,
                "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": 7634895217,
            }
            if entry.get("m32_061_qualified_postmain") != terminal:
                raise ValueError("STOP M32-061 qualified phase promotion")
            if qualified and (
                    entry.get("parent_main") != terminal["sha"]
                    or entry.get("parent_postmain_run") != terminal["run"]
                    or entry.get("parent_postmain_job") != terminal["job"]
                    or entry.get("issue38_comment") != terminal["journal"]
                    or entry.get("m32_053_status") != "OPEN_NOT_ACCEPTED"
                    or "- [ ] **M32-053**" not in checklist):
                raise ValueError("STOP M32-061 qualified phase promotion")
            if calendar_candidate:
                calendar = qualification_053(checklist)
                if (calendar is None or entry.get("m32_053_calendar_qualification") != calendar
                        or entry.get("m32_053_status") != "CLOSED_SCOPED_CANDIDATE"
                        or entry.get("m32_053_native_writer_proven") is not False
                        or entry.get("parent_main") != calendar["postmain_sha"]
                        or entry.get("parent_postmain_run") != calendar["postmain_run"]
                        or entry.get("parent_postmain_job") != calendar["postmain_job"]
                        or entry.get("issue38_comment") != calendar["journal_comment"]):
                    raise ValueError("STOP M32-053 candidate phase promotion")
            if temporal_candidate or mapping_candidate or window_candidate or mapping_ready or mapping_qualified:
                calendar = qualification_053(checklist)
                temporal = qualification_079(checklist)
                postmain = {
                    "sha": "4910cbd85d9fe4be1e1d0bf2bf0fd07e3ed68e3a", "run": 48926174988,
                    "job": 150477098430, "status": "COMPLETED_SUCCESS_EXACT_MAIN",
                    "journal": 7648870526,
                }
                parent = postmain
                if mapping_candidate:
                    parent = {
                        "sha": "be64a681125986a7491d73d6a06d2d34192140c7", "run": 48960001716,
                        "job": 150586760113, "journal": 7649467313,
                    }
                    if (entry.get("m32_060_status") != "OPEN_NOT_ACCEPTED"
                            or entry.get("m32_060_scope") != "RAM_ONLY_DIRECT_EXACT_DATE_PAIRS"
                            or "- [ ] **M32-060**" not in checklist
                            or entry.get("m32_079_status") != "MERGED_PENDING_POSTMAIN"
                            or "m32_079_qualified_postmain" in entry
                            or (entry.get("qualified_closed"), entry.get("qualified_open")) != (37, 67)):
                        raise ValueError("STOP M32-060 candidate phase promotion")
                elif mapping_ready:
                    parent = {"sha": "e5159bfecd9e7ac2b3947fdefd0bf3fcf02d8a8f", "run": 48970724969,
                              "job": 150620690264, "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": 7651402576}
                    qualified_079 = {
                        "sha": "be64a681125986a7491d73d6a06d2d34192140c7", "run": 48960001716,
                        "job": 150586760113, "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": 7650431272,
                    }
                    mapping = qualification_060(checklist)
                    if (mapping is None or entry.get("m32_060_mapping_qualification") != mapping
                            or entry.get("m32_060_status") != "CLOSED_SCOPED_CANDIDATE"
                            or entry.get("m32_060_native_writer_proven") is not False
                            or "m32_060_qualified_postmain" in entry
                            or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"):
                        raise ValueError("STOP M32-060 ready candidate drift")
                    if (entry.get("m32_079_qualified_postmain") != qualified_079
                            or entry.get("m32_079_status") != "QUALIFIED_SCOPED"
                            or entry.get("m32_058_status") != "OPEN_NOT_ACCEPTED"
                            or "- [ ] **M32-058**" not in checklist
                            or (entry.get("qualified_closed"), entry.get("qualified_open")) != (38, 66)):
                        raise ValueError("STOP M32-060 ready candidate count drift")
                elif mapping_qualified:
                    qualified_060 = {
                        "sha": "51936bfc624e563f7bf423793855ad749b6c161f", "run": 49020125795, "job": 150779494006,
                        "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": 7660096955,
                    }
                    parent = qualified_060
                    if conflict_candidate:
                        parent = {
                            "sha": "f2bb76e7d177618bb7ba353283aa4c8520a8b75a", "run": 49071553987, "job": 150946074530,
                            "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": 7668494060,
                        }
                        expected_conflict = {
                            "scope": "SYNTHETIC_ACTIVE_CONFLICT_WITNESS_ONLY",
                            "code_commit": "10ed36b16a90f78c3cc8949d006f8e8aed8194ef",
                            "source_blobs": {
                                "src/M32ChronologyPreview.tsx": "1a986d870a860d6358f000192a11f5ab8e1c4087",
                                "src/M32WorldOrderComparison.tsx": "96533437e116b764301fbc9cbb88c07d0a3451db",
                                "src/m32WorldOrderComparison.test.tsx": "4a22d56ab0fbb3d00eda8f6dfbac3d0b9a1ba196",
                            },
                            "comparison_cases": 44, "projection_cases": 21,
                            "requirement_acceptance": False,
                        }
                        if (entry.get("m32_058_candidate") != expected_conflict
                                or entry.get("m32_058_scope") != expected_conflict["scope"]):
                            raise ValueError("STOP M32-058 conflict witness candidate drift")
                    if conflict_qualified:
                        qualified_058 = {
                            "sha": "8b87803f8d1275ace58b6c38b22e7c835a4b185c", "run": 49089442414, "job": 151002369330,
                            "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": 7669746179,
                        }
                        parent = qualified_058
                        if disclosure_candidate:
                            parent = {
                                "sha": "98b4a6ce42f8a36620ec7e61b45c6ee72d80bba5", "run": 49109080589, "job": 151064425151,
                                "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": 7678324540,
                            }
                            expected_disclosure = {
                                "scope": "SYNTHETIC_EXPLICIT_READER_DISCLOSURE_ONLY",
                                "code_commit": "0afc0eac9fd7c94884e52b0f184534bd7ead52f9",
                                "source_blobs": {
                                    "src/M32ManualChronologyLab.tsx": "63c36addc8ee07569495060db40f7891fa9e631d",
                                    "src/m32FictionalManualChronology.ts": "32764503ef434539c09eeea67000cca3d85bbdff",
                                    "src/m32ManualChronologyLab.test.tsx": "64ffe0f0aff357eb5db52efe107cd5e71872cb77",
                                },
                                "lab_cases": 72, "requirement_acceptance": False,
                            }
                            if (entry.get("m32_083_candidate") != expected_disclosure
                                    or entry.get("m32_083_scope") != expected_disclosure["scope"]
                                    or entry.get("m32_083_status") != "OPEN_NOT_ACCEPTED"
                                    or "- [ ] **M32-083**" not in checklist):
                                raise ValueError("STOP M32-083 disclosure candidate drift")
                        if event_candidate:
                            disclosure = qualification_083(checklist)
                            if disclosure is None:
                                raise ValueError("STOP M32-083 qualification absent")
                            parent = {
                                "sha": disclosure["postmain_sha"], "run": disclosure["postmain_run"],
                                "job": disclosure["postmain_job"], "status": "COMPLETED_SUCCESS_EXACT_MAIN",
                                "journal": disclosure["journal_comment"],
                            }
                            if (entry.get("m32_083_disclosure_qualification") != disclosure
                                    or entry.get("m32_083_qualified_postmain") != parent
                                    or entry.get("m32_083_scope") != disclosure["scope"]
                                    or entry.get("m32_083_status") != "QUALIFIED_SCOPED"
                                    or entry.get("parent_pr") != 503
                                    or entry.get("parent_windows_job") != 151196156433
                                    or entry.get("parent_main") != parent["sha"]
                                    or entry.get("parent_postmain_run") != parent["run"]
                                    or entry.get("parent_postmain_job") != parent["job"]
                                    or entry.get("issue38_comment") != parent["journal"]):
                                raise ValueError("STOP M32-083 qualified phase drift")
                            if entry.get("source_ci_head") != "6b3798090fa1d8dfa8e44a35e03275721ab45498":
                                raise ValueError("STOP source CI proof drift M32-083")
                            if entry.get("source_ci_run") != 49150534425:
                                raise ValueError("STOP source CI unlinked M32-083")
                            expected_event = {
                                "scope": "SYNTHETIC_MANUAL_EVENT_FIELDS_AND_PAGINATION_ONLY",
                                "code_commit": "fa678282ab2b28d7fd4e97e26be8e8a033bb2c8b",
                                "source_blobs": {
                                    "src/M32FictionalEventManualWorkshop.tsx": "35038923e35225b1f11bbcc74ca7315dd9637679",
                                    "src/M32FictionalEventNotebookPreview.tsx": "2e0fb039236628b583d5ab42aa4b7a02ac74ab50",
                                    "src/m32FictionalEventManualWorkshop.test.tsx": "756925c5246e5c60a8511dbbb5f0850823e479e2",
                                    "src/m32FictionalEventNotebook.test.tsx": "f2bdb997886b9754e248a7fa727138721e575792",
                                    "src/m32FictionalEventNotebook.ts": "b9957fab8e107ccf868d0df1d784868b579c72cc",
                                    "tools/m32_browser_interaction.cjs": "35871dee3794e6bf833d29ceaf86573ff5ea873d"
                                },
                                "local_existing_cases": 163,
                                "current_page_size": 10,
                                "requirement_acceptance": False
                            }
                            if (entry.get("m32_054_candidate") != expected_event
                                    or entry.get("m32_054_status") != "OPEN_NOT_ACCEPTED"
                                    or "- [ ] **M32-054**" not in checklist):
                                raise ValueError("STOP M32-054 candidate drift")
                        conflict = qualification_058(checklist)
                        if (conflict is None or entry.get("m32_058_conflict_qualification") != conflict
                                or entry.get("m32_058_qualified_postmain") != qualified_058
                                or entry.get("m32_058_scope") != conflict["scope"]
                                or entry.get("m32_058_status") != "QUALIFIED_SCOPED"
                                or (entry.get("qualified_closed"), entry.get("qualified_open")) != (
                                    (41, 63) if event_candidate else (40, 64))):
                            raise ValueError("STOP M32-058 qualified phase promotion")
                    elif (entry.get("m32_058_status") != "OPEN_NOT_ACCEPTED"
                          or "- [ ] **M32-058**" not in checklist
                          or (entry.get("qualified_closed"), entry.get("qualified_open")) != (39, 65)):
                        raise ValueError("STOP M32-058 open phase promotion")
                    mapping = qualification_060(checklist)
                    if (mapping is None or entry.get("m32_060_mapping_qualification") != mapping
                            or entry.get("m32_060_qualified_postmain") != qualified_060
                            or entry.get("m32_060_status") != "QUALIFIED_SCOPED"
                            or entry.get("m32_060_native_writer_proven") is not False
                            or entry.get("m32_079_qualified_postmain") != {
                                "sha": "be64a681125986a7491d73d6a06d2d34192140c7",
                                "run": 48960001716, "job": 150586760113,
                                "status": "COMPLETED_SUCCESS_EXACT_MAIN", "journal": 7650431272,
                            }
                            or entry.get("m32_079_status") != "QUALIFIED_SCOPED"):
                        raise ValueError("STOP M32-060 qualified phase promotion")
                elif window_candidate:
                    parent = {
                        "sha": "1fa67afcf77d520a43541e901b83f316974786bd", "run": 48966665451,
                        "job": 150607879633, "journal": 7650442827,
                    }
                    qualified_079 = {
                        "sha": "be64a681125986a7491d73d6a06d2d34192140c7", "run": 48960001716,
                        "job": 150586760113, "status": "COMPLETED_SUCCESS_EXACT_MAIN",
                        "journal": 7650431272,
                    }
                    if mapping_closure:
                        parent = {
                            "sha": "e8a94850080886ed8c2b21ffba0e95868051cfd4", "run": 48968837468,
                            "job": 150614770410, "journal": 7650765638,
                        }
                        mapping = qualification_060(checklist)
                        if (mapping is None or entry.get("m32_060_mapping_qualification") != mapping
                                or entry.get("m32_060_status") != "CLOSED_SCOPED_CANDIDATE"
                                or entry.get("m32_060_fixture_case") != mapping["named_rust_case"]
                                or entry.get("m32_060_native_writer_proven") is not False
                                or "m32_060_qualified_postmain" in entry):
                            raise ValueError("STOP M32-060 closure candidate phase promotion")
                    elif (entry.get("m32_060_status") != "OPEN_NOT_ACCEPTED"
                          or "- [ ] **M32-060**" not in checklist):
                        raise ValueError("STOP M32-058 candidate phase promotion")
                    if (entry.get("m32_079_qualified_postmain") != qualified_079
                            or entry.get("m32_079_status") != "QUALIFIED_SCOPED"
                            or entry.get("m32_060_scope") != "RAM_ONLY_DIRECT_EXACT_DATE_PAIRS"
                            or entry.get("m32_058_status") != "OPEN_NOT_ACCEPTED"
                            or entry.get("m32_058_scope") != "SYNTHETIC_STRICT_ANCHOR_BOUNDS_ONLY"
                            or "- [ ] **M32-058**" not in checklist
                            or (entry.get("qualified_closed"), entry.get("qualified_open")) != (38, 66)):
                        raise ValueError("STOP M32-058 candidate phase promotion")
                if (calendar is None or temporal is None
                        or entry.get("m32_053_calendar_qualification") != calendar
                        or entry.get("m32_053_status") != "QUALIFIED_SCOPED"
                        or entry.get("m32_053_native_writer_proven") is not False
                        or entry.get("m32_053_qualified_postmain") != postmain
                        or entry.get("m32_079_temporal_qualification") != temporal
                        or entry.get("m32_079_native_writer_proven") is not False
                        or entry.get("parent_main") != parent["sha"]
                        or entry.get("parent_postmain_run") != parent["run"]
                        or entry.get("parent_postmain_job") != parent["job"]
                        or entry.get("issue38_comment") != parent["journal"]):
                    raise ValueError("STOP M32-079 candidate phase promotion")
            for path, lead in leads.items():
                if mapping_candidate and not all(token in lead for token in (
                        "M32-060 ouverte", "M32-079 en attente de qualification",
                        f"#{parent['journal']}", f"#{parent['job']}", "PENDING_UNQUALIFIED")):
                    raise ValueError("STOP M32-060 candidate lead drift " + path)
                if conflict_candidate and not all(token in lead for token in (
                        "SYNTHETIC_ACTIVE_CONFLICT_WITNESS_ONLY", "10ed36b16a90f78c3cc8949d006f8e8aed8194ef",
                        "#49020125795", "#150779494006", "#7660096955")):
                    raise ValueError("STOP M32-058 conflict witness lead drift " + path)
                if event_candidate and not all(token in lead for token in (
                        "M32-083 [x] scoped qualifiée", disclosure["scope"], "STEP=35 SUCCESS (72 cas)",
                        "M32-054 reste ouverte", expected_event["code_commit"], expected_event["scope"],
                        "#49089442414", "#151002369330", "#7669746179")):
                    raise ValueError("STOP M32-054 event candidate lead drift " + path)
                if disclosure_candidate and not all(token in lead for token in (
                        "SYNTHETIC_EXPLICIT_READER_DISCLOSURE_ONLY", "0afc0eac9fd7c94884e52b0f184534bd7ead52f9",
                        "M32-083 reste ouverte", "#49089442414", "#151002369330", "#7669746179")):
                    raise ValueError("STOP M32-083 disclosure candidate lead drift " + path)
                if mapping_qualified and not all(token in lead for token in (
                        "M32-060 [x] scoped qualifiée",
                        "M32-058 [x] scoped qualifiée" if conflict_qualified else "M32-058 reste ouverte",
                        f"postmain #{parent['run']} PASS", f"#{parent['job']}",
                        f"#{parent['journal']}", mapping["source_blob"], mapping["report_blob"],
                        "SOURCE_AND_FIXTURE_ONLY", "NO_RUNTIME_ADMISSION")):
                    raise ValueError("STOP M32-060 qualified lead drift " + path)
                if mapping_ready and not all(token in lead for token in (
                        "M32-060 [x] scoped candidate", "M32-060_DIRECT_CALENDAR_MAP_FIXTURE_SCOPED",
                        "64225c7ac227c10b4ab00c4ab4488bad3a570979", "839aa525573a99194103c077c60c7d87ac2b8dda",
                        "#48966665451", "#150607879633", "#48970724969", "#150620690264", "#7651402576",
                        "postmain #48970724969 PASS", "UNMAPPED_INDETERMINATE", "NO_IMPLICIT_CONVERSION")):
                    raise ValueError("STOP M32-060 ready candidate lead drift " + path)
                if mapping_closure and not all(token in lead for token in (
                        mapping["scope"], mapping["source_blob"], mapping["report_blob"],
                        mapping["postmain_sha"], f"#{mapping['postmain_run']}", f"#{mapping['postmain_job']}",
                        f"#{mapping['journal_comment']}", "UNMAPPED_INDETERMINATE")):
                    raise ValueError("STOP M32-060 closure candidate lead drift " + path)
                if window_candidate and not all(token in lead for token in (
                        "M32-058 ouverte", "M32-079 [x] scoped qualifiée",
                        "M32-060 [x] scoped candidate" if mapping_closure else "M32-060 ouverte",
                        qualified_079["sha"], f"#{qualified_079['run']}", f"#{qualified_079['job']}",
                        f"#{qualified_079['journal']}", f"#{parent['job']}", f"#{parent['journal']}",
                        "PENDING_UNQUALIFIED")):
                    raise ValueError("STOP M32-058 candidate lead drift " + path)
                if (temporal_candidate or mapping_candidate or window_candidate) and not all(token in lead for token in (
                        "M32-053 [x] scoped qualifiée", f"#{postmain['journal']}",
                        "M32-079 [x] scoped candidate", temporal["scope"], temporal["report_blob"],
                        f"#{temporal['journal_comment']}", "WORKSHOP_67_SUITE_ONLY")):
                    raise ValueError("STOP M32-079 candidate lead drift " + path)
                if calendar_candidate and not all(token in lead for token in (
                        calendar["scope"], calendar["report_blob"], f"#{calendar['journal_comment']}",
                        f"#{calendar['postmain_job']}", "M32-053 [x] scoped candidate")):
                    raise ValueError("STOP M32-053 candidate lead drift " + path)
                if not all(token in lead for token in ("M32-061 [x] scoped qualifiée",
                        "#7634895217", "#150271011468",
                        "M32-053 reste ouverte" if qualified else "NO_CALENDAR_MAPPING")):
                    raise ValueError("STOP M32-061 qualified lead drift " + path)
        elif "m32_061_qualified_postmain" in entry:
            raise ValueError("STOP M32-061 candidate phase promotion")
        proof = qualification_101(checklist)
        observed = entry.get("m32_101_qualified_postmain")
        if (proof is None or qualification_007(checklist) is None
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("requirement_acceptance") is not False
                or entry.get("postmain_required") is not True
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted", "m32_066_accepted", "m32_092_scanner_verified"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (
                    (41, 41, 63) if event_candidate else
                    (40, 40, 64) if conflict_qualified else
                    (39, 39, 65) if mapping_qualified else
                    (39, 38, 66) if (mapping_closure or mapping_ready) else
                    (38, 38, 66) if (mapping_candidate or window_candidate) else (38, 37, 67) if temporal_candidate
                    else (37, 36, 68) if calendar_candidate
                    else (36, 36, 68) if qualified else (36, 35, 69))
                or observed != {"sha":"d551c45e1962494ccc2c1a026fdd8fc0edd1e4d5", "run":47711088699, "job":146276664556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7466615665}
                or entry.get("m32_101_postmain_qualification") != proof
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_066(checklist) is None
                or entry.get("m32_066_definition_qualification") != qualification_066(checklist)
                or entry.get("m32_066_qualified_postmain") != {"sha":"c746edcf6d1f38904567217458e7fcfdad573b2e", "run":47897103067, "job":146902551215, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7497292537}
                or qualification_065(checklist) is None
                or entry.get("m32_065_guard_qualification") != qualification_065(checklist)
                or entry.get("m32_065_operator_reattested") is not False
                or entry.get("m32_065_qualified_postmain") != {"sha":"047d274524d49c72edee6732cc810640e468d3e6", "run":47971957612, "job":147159965833, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7505974077}
                or qualification_063(checklist) is None
                or entry.get("m32_063_atomic_qualification") != qualification_063(checklist)
                or entry.get("m32_063_qualified_postmain") != {"sha":"a833e2743d94cbce9e00b68b83dc1fc4440c7745", "run":48119051499, "job":147664336829, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7528871624}
                or qualification_055(checklist) is None
                or entry.get("m32_055_anchor_qualification") != qualification_055(checklist)
                or entry.get("m32_055_qualified_postmain") != {"sha":"6539c6b232c1f4aafb4b46dedd876de618662147", "run":48192515129, "job":147923737982, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7540258499}
                or qualification_057(checklist) is None
                or entry.get("m32_057_precedence_qualification") != qualification_057(checklist)
                or entry.get("m32_057_qualified_postmain") != {"sha":"e3534040b6a2bd6018ef9bd288d2ed20f0e9f0c9", "run":48335847699, "job":148416555430, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7557429634}
                or qualification_056(checklist) is None
                or entry.get("m32_056_precedence_qualification") != qualification_056(checklist)
                or entry.get("m32_056_qualified_postmain") != {"sha":"2b1d8ca6336350a19850d4823597683b69c3e5da", "run":48400769299, "job":148649535687, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7571568525}
                or qualification_062(checklist) is None
                or entry.get("m32_062_universe_qualification") != qualification_062(checklist)
                or entry.get("m32_062_qualified_postmain") != {"sha":"aac28e38cfef709e5b3b74c7d0b145df53597904", "run":48471695702, "job":148897245790, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7588487410}
                or qualification_080(checklist) is None
                or entry.get("m32_080_graph_qualification") != qualification_080(checklist)
                or entry.get("m32_080_qualified_postmain") != {"sha":"c177da478772da65415aff40ba2f57d4fc802e74", "run":48577406698, "job":149261539488, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7594300261}
                or qualification_082(checklist) is None
                or entry.get("m32_082_identity_qualification") != qualification_082(checklist)
                or entry.get("m32_082_qualified_postmain") != {"sha":"1046a77907dfc38895dbb83b8aa5cb6ddafe192c","run":48630703795,"job":149453546853,"status":"COMPLETED_SUCCESS_EXACT_MAIN","journal":7601039657}
                or qualification_081(checklist) is None
                or entry.get("m32_081_history_qualification") != qualification_081(checklist)
                or entry.get("m32_081_qualified_postmain") != {"sha":"1364531c793fcf9d0061308f37119405018e878a","run":48670685670,"job":149595594602,"status":"COMPLETED_SUCCESS_EXACT_MAIN","journal":7609764969}
                or qualification_059(checklist) is None
                or entry.get("m32_059_time_qualification") != qualification_059(checklist)
                or entry.get("m32_059_qualified_postmain") != {"sha":"599ff554071495b98d690eca315486c2b40309e0","run":48858300990,"job":150241989626,"status":"COMPLETED_SUCCESS_EXACT_MAIN","journal":7632776859}
                or qualification_061(checklist) is None
                or entry.get("m32_061_provenance_qualification") != qualification_061(checklist)
                or entry.get("m32_061_native_writer_proven") is not False
                or entry.get("m32_059_native_writer_proven") is not False
                or entry.get("m32_081_native_writer_proven") is not False
                or entry.get("m32_082_native_writer_proven") is not False
                or entry.get("m32_080_native_writer_proven") is not False
                or entry.get("m32_062_native_writer_proven") is not False
                or entry.get("m32_056_native_writer_proven") is not False
                or entry.get("m32_057_native_writer_proven") is not False
                or entry.get("m32_055_native_writer_proven") is not False
                or entry.get("m32_063_native_writer_proven") is not False or "- [ ] **M32-092**" not in checklist):
            raise ValueError("STOP M32-061 candidate phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in ("M32-101 [x] scoped qualifiée", observed["sha"], f"#{observed['run']}", f"#{observed['journal']}", "FUTURE_POSTMAIN_REQUIRED", "f829633eb1a995511dd7d55c740b24ba73d885e1", "#7490537053", "#47871398312", "456e051030162155ec7884ac04f312f34960f037", "#7497329437", "#47897103067", "#7497292537", "444c87f07997b322e2284380dacac8cf81e299ae", "#7506007360", "#47971957612", "#7505974077", "12e9e0e7d32b28cc9d2c9730c0b9fde70b28c0d3", "#7528909711", "#48119051499", "#7528871624", "5d7d0746200cb515334dc2a461e63ba7413d583a", "#7540279389", "#48192515129", "#7540258499", "161c9bbdfd889ffdae9cc5e22dd22fe91795390f", "#7557454936", "#48335847699", "#7557429634", "e1ab77c185ddbe84aed91a43bab93892e9bd08c5", "#7571602271", "#48400769299", "#7571568525", "cd21910fb478df7984f6ba8d88ff11a43436bfb8", "#7588523843", "#48471695702", "#7588487410", "4fe20261cdbe2e1a44e83e52ed854443ae973067", "#7594328880", "#48577406698", "#7594300261", "c3b42c4ed9af2d55d4b947bc447e3b008b1c1246", "#7601075706", "#48630703795", "#7601039657", "51fa120829c77b5ba2f0ad7cc731f148ed47b0b4", "#7609792360", "#48670685670", "#7609764969", "#48652793934", "#7603054732", "9fe8c8f95fad811c410e9922581a437420757734", "#7632801568", "#48858300990", "#7632776859")):
                raise ValueError("STOP M32-101 qualified lead drift " + path)
    elif phase == "M32_059_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_101(checklist)
        observed = entry.get("m32_101_qualified_postmain")
        if (proof is None or qualification_007(checklist) is None
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("requirement_acceptance") is not False
                or entry.get("postmain_required") is not True
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted", "m32_066_accepted", "m32_092_scanner_verified"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (35, 34, 70)
                or observed != {"sha":"d551c45e1962494ccc2c1a026fdd8fc0edd1e4d5", "run":47711088699, "job":146276664556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7466615665}
                or entry.get("m32_101_postmain_qualification") != proof
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_066(checklist) is None
                or entry.get("m32_066_definition_qualification") != qualification_066(checklist)
                or entry.get("m32_066_qualified_postmain") != {"sha":"c746edcf6d1f38904567217458e7fcfdad573b2e", "run":47897103067, "job":146902551215, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7497292537}
                or qualification_065(checklist) is None
                or entry.get("m32_065_guard_qualification") != qualification_065(checklist)
                or entry.get("m32_065_operator_reattested") is not False
                or entry.get("m32_065_qualified_postmain") != {"sha":"047d274524d49c72edee6732cc810640e468d3e6", "run":47971957612, "job":147159965833, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7505974077}
                or qualification_063(checklist) is None
                or entry.get("m32_063_atomic_qualification") != qualification_063(checklist)
                or entry.get("m32_063_qualified_postmain") != {"sha":"a833e2743d94cbce9e00b68b83dc1fc4440c7745", "run":48119051499, "job":147664336829, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7528871624}
                or qualification_055(checklist) is None
                or entry.get("m32_055_anchor_qualification") != qualification_055(checklist)
                or entry.get("m32_055_qualified_postmain") != {"sha":"6539c6b232c1f4aafb4b46dedd876de618662147", "run":48192515129, "job":147923737982, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7540258499}
                or qualification_057(checklist) is None
                or entry.get("m32_057_precedence_qualification") != qualification_057(checklist)
                or entry.get("m32_057_qualified_postmain") != {"sha":"e3534040b6a2bd6018ef9bd288d2ed20f0e9f0c9", "run":48335847699, "job":148416555430, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7557429634}
                or qualification_056(checklist) is None
                or entry.get("m32_056_precedence_qualification") != qualification_056(checklist)
                or entry.get("m32_056_qualified_postmain") != {"sha":"2b1d8ca6336350a19850d4823597683b69c3e5da", "run":48400769299, "job":148649535687, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7571568525}
                or qualification_062(checklist) is None
                or entry.get("m32_062_universe_qualification") != qualification_062(checklist)
                or entry.get("m32_062_qualified_postmain") != {"sha":"aac28e38cfef709e5b3b74c7d0b145df53597904", "run":48471695702, "job":148897245790, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7588487410}
                or qualification_080(checklist) is None
                or entry.get("m32_080_graph_qualification") != qualification_080(checklist)
                or entry.get("m32_080_qualified_postmain") != {"sha":"c177da478772da65415aff40ba2f57d4fc802e74", "run":48577406698, "job":149261539488, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7594300261}
                or qualification_082(checklist) is None
                or entry.get("m32_082_identity_qualification") != qualification_082(checklist)
                or entry.get("m32_082_qualified_postmain") != {"sha":"1046a77907dfc38895dbb83b8aa5cb6ddafe192c","run":48630703795,"job":149453546853,"status":"COMPLETED_SUCCESS_EXACT_MAIN","journal":7601039657}
                or qualification_081(checklist) is None
                or entry.get("m32_081_history_qualification") != qualification_081(checklist)
                or entry.get("m32_081_qualified_postmain") != {"sha":"1364531c793fcf9d0061308f37119405018e878a","run":48670685670,"job":149595594602,"status":"COMPLETED_SUCCESS_EXACT_MAIN","journal":7609764969}
                or qualification_059(checklist) is None
                or entry.get("m32_059_time_qualification") != qualification_059(checklist)
                or entry.get("m32_059_native_writer_proven") is not False
                or entry.get("m32_081_native_writer_proven") is not False
                or entry.get("m32_082_native_writer_proven") is not False
                or entry.get("m32_080_native_writer_proven") is not False
                or entry.get("m32_062_native_writer_proven") is not False
                or entry.get("m32_056_native_writer_proven") is not False
                or entry.get("m32_057_native_writer_proven") is not False
                or entry.get("m32_055_native_writer_proven") is not False
                or entry.get("m32_063_native_writer_proven") is not False or "- [ ] **M32-092**" not in checklist):
            raise ValueError("STOP M32-059 candidate phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in ("M32-101 [x] scoped qualifiée", observed["sha"], f"#{observed['run']}", f"#{observed['journal']}", "FUTURE_POSTMAIN_REQUIRED", "f829633eb1a995511dd7d55c740b24ba73d885e1", "#7490537053", "#47871398312", "456e051030162155ec7884ac04f312f34960f037", "#7497329437", "#47897103067", "#7497292537", "444c87f07997b322e2284380dacac8cf81e299ae", "#7506007360", "#47971957612", "#7505974077", "12e9e0e7d32b28cc9d2c9730c0b9fde70b28c0d3", "#7528909711", "#48119051499", "#7528871624", "5d7d0746200cb515334dc2a461e63ba7413d583a", "#7540279389", "#48192515129", "#7540258499", "161c9bbdfd889ffdae9cc5e22dd22fe91795390f", "#7557454936", "#48335847699", "#7557429634", "e1ab77c185ddbe84aed91a43bab93892e9bd08c5", "#7571602271", "#48400769299", "#7571568525", "cd21910fb478df7984f6ba8d88ff11a43436bfb8", "#7588523843", "#48471695702", "#7588487410", "4fe20261cdbe2e1a44e83e52ed854443ae973067", "#7594328880", "#48577406698", "#7594300261", "c3b42c4ed9af2d55d4b947bc447e3b008b1c1246", "#7601075706", "#48630703795", "#7601039657", "51fa120829c77b5ba2f0ad7cc731f148ed47b0b4", "#7609792360", "#48670685670", "#7609764969", "#48652793934", "#7603054732")):
                raise ValueError("STOP M32-101 qualified lead drift " + path)
    elif phase == "M32_081_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_101(checklist)
        observed = entry.get("m32_101_qualified_postmain")
        if (proof is None or qualification_007(checklist) is None
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("requirement_acceptance") is not False
                or entry.get("postmain_required") is not True
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted", "m32_066_accepted", "m32_092_scanner_verified"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (34, 33, 71)
                or observed != {"sha":"d551c45e1962494ccc2c1a026fdd8fc0edd1e4d5", "run":47711088699, "job":146276664556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7466615665}
                or entry.get("m32_101_postmain_qualification") != proof
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_066(checklist) is None
                or entry.get("m32_066_definition_qualification") != qualification_066(checklist)
                or entry.get("m32_066_qualified_postmain") != {"sha":"c746edcf6d1f38904567217458e7fcfdad573b2e", "run":47897103067, "job":146902551215, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7497292537}
                or qualification_065(checklist) is None
                or entry.get("m32_065_guard_qualification") != qualification_065(checklist)
                or entry.get("m32_065_operator_reattested") is not False
                or entry.get("m32_065_qualified_postmain") != {"sha":"047d274524d49c72edee6732cc810640e468d3e6", "run":47971957612, "job":147159965833, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7505974077}
                or qualification_063(checklist) is None
                or entry.get("m32_063_atomic_qualification") != qualification_063(checklist)
                or entry.get("m32_063_qualified_postmain") != {"sha":"a833e2743d94cbce9e00b68b83dc1fc4440c7745", "run":48119051499, "job":147664336829, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7528871624}
                or qualification_055(checklist) is None
                or entry.get("m32_055_anchor_qualification") != qualification_055(checklist)
                or entry.get("m32_055_qualified_postmain") != {"sha":"6539c6b232c1f4aafb4b46dedd876de618662147", "run":48192515129, "job":147923737982, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7540258499}
                or qualification_057(checklist) is None
                or entry.get("m32_057_precedence_qualification") != qualification_057(checklist)
                or entry.get("m32_057_qualified_postmain") != {"sha":"e3534040b6a2bd6018ef9bd288d2ed20f0e9f0c9", "run":48335847699, "job":148416555430, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7557429634}
                or qualification_056(checklist) is None
                or entry.get("m32_056_precedence_qualification") != qualification_056(checklist)
                or entry.get("m32_056_qualified_postmain") != {"sha":"2b1d8ca6336350a19850d4823597683b69c3e5da", "run":48400769299, "job":148649535687, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7571568525}
                or qualification_062(checklist) is None
                or entry.get("m32_062_universe_qualification") != qualification_062(checklist)
                or entry.get("m32_062_qualified_postmain") != {"sha":"aac28e38cfef709e5b3b74c7d0b145df53597904", "run":48471695702, "job":148897245790, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7588487410}
                or qualification_080(checklist) is None
                or entry.get("m32_080_graph_qualification") != qualification_080(checklist)
                or entry.get("m32_080_qualified_postmain") != {"sha":"c177da478772da65415aff40ba2f57d4fc802e74", "run":48577406698, "job":149261539488, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7594300261}
                or qualification_082(checklist) is None
                or entry.get("m32_082_identity_qualification") != qualification_082(checklist)
                or entry.get("m32_082_qualified_postmain") != {"sha":"1046a77907dfc38895dbb83b8aa5cb6ddafe192c","run":48630703795,"job":149453546853,"status":"COMPLETED_SUCCESS_EXACT_MAIN","journal":7601039657}
                or qualification_081(checklist) is None
                or entry.get("m32_081_history_qualification") != qualification_081(checklist)
                or entry.get("m32_081_native_writer_proven") is not False
                or entry.get("m32_082_native_writer_proven") is not False
                or entry.get("m32_080_native_writer_proven") is not False
                or entry.get("m32_062_native_writer_proven") is not False
                or entry.get("m32_056_native_writer_proven") is not False
                or entry.get("m32_057_native_writer_proven") is not False
                or entry.get("m32_055_native_writer_proven") is not False
                or entry.get("m32_063_native_writer_proven") is not False or "- [ ] **M32-092**" not in checklist):
            raise ValueError("STOP M32-081 candidate phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in ("M32-101 [x] scoped qualifiée", observed["sha"], f"#{observed['run']}", f"#{observed['journal']}", "FUTURE_POSTMAIN_REQUIRED", "f829633eb1a995511dd7d55c740b24ba73d885e1", "#7490537053", "#47871398312", "456e051030162155ec7884ac04f312f34960f037", "#7497329437", "#47897103067", "#7497292537", "444c87f07997b322e2284380dacac8cf81e299ae", "#7506007360", "#47971957612", "#7505974077", "12e9e0e7d32b28cc9d2c9730c0b9fde70b28c0d3", "#7528909711", "#48119051499", "#7528871624", "5d7d0746200cb515334dc2a461e63ba7413d583a", "#7540279389", "#48192515129", "#7540258499", "161c9bbdfd889ffdae9cc5e22dd22fe91795390f", "#7557454936", "#48335847699", "#7557429634", "e1ab77c185ddbe84aed91a43bab93892e9bd08c5", "#7571602271", "#48400769299", "#7571568525", "cd21910fb478df7984f6ba8d88ff11a43436bfb8", "#7588523843", "#48471695702", "#7588487410", "4fe20261cdbe2e1a44e83e52ed854443ae973067", "#7594328880", "#48577406698", "#7594300261", "c3b42c4ed9af2d55d4b947bc447e3b008b1c1246", "#7601075706", "#48630703795", "#7601039657")):
                raise ValueError("STOP M32-101 qualified lead drift " + path)
    elif phase == "M32_082_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_101(checklist)
        observed = entry.get("m32_101_qualified_postmain")
        if (proof is None or qualification_007(checklist) is None
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("requirement_acceptance") is not False
                or entry.get("postmain_required") is not True
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted", "m32_066_accepted", "m32_092_scanner_verified"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (33, 32, 72)
                or observed != {"sha":"d551c45e1962494ccc2c1a026fdd8fc0edd1e4d5", "run":47711088699, "job":146276664556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7466615665}
                or entry.get("m32_101_postmain_qualification") != proof
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_066(checklist) is None
                or entry.get("m32_066_definition_qualification") != qualification_066(checklist)
                or entry.get("m32_066_qualified_postmain") != {"sha":"c746edcf6d1f38904567217458e7fcfdad573b2e", "run":47897103067, "job":146902551215, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7497292537}
                or qualification_065(checklist) is None
                or entry.get("m32_065_guard_qualification") != qualification_065(checklist)
                or entry.get("m32_065_operator_reattested") is not False
                or entry.get("m32_065_qualified_postmain") != {"sha":"047d274524d49c72edee6732cc810640e468d3e6", "run":47971957612, "job":147159965833, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7505974077}
                or qualification_063(checklist) is None
                or entry.get("m32_063_atomic_qualification") != qualification_063(checklist)
                or entry.get("m32_063_qualified_postmain") != {"sha":"a833e2743d94cbce9e00b68b83dc1fc4440c7745", "run":48119051499, "job":147664336829, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7528871624}
                or qualification_055(checklist) is None
                or entry.get("m32_055_anchor_qualification") != qualification_055(checklist)
                or entry.get("m32_055_qualified_postmain") != {"sha":"6539c6b232c1f4aafb4b46dedd876de618662147", "run":48192515129, "job":147923737982, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7540258499}
                or qualification_057(checklist) is None
                or entry.get("m32_057_precedence_qualification") != qualification_057(checklist)
                or entry.get("m32_057_qualified_postmain") != {"sha":"e3534040b6a2bd6018ef9bd288d2ed20f0e9f0c9", "run":48335847699, "job":148416555430, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7557429634}
                or qualification_056(checklist) is None
                or entry.get("m32_056_precedence_qualification") != qualification_056(checklist)
                or entry.get("m32_056_qualified_postmain") != {"sha":"2b1d8ca6336350a19850d4823597683b69c3e5da", "run":48400769299, "job":148649535687, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7571568525}
                or qualification_062(checklist) is None
                or entry.get("m32_062_universe_qualification") != qualification_062(checklist)
                or entry.get("m32_062_qualified_postmain") != {"sha":"aac28e38cfef709e5b3b74c7d0b145df53597904", "run":48471695702, "job":148897245790, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7588487410}
                or qualification_080(checklist) is None
                or entry.get("m32_080_graph_qualification") != qualification_080(checklist)
                or entry.get("m32_080_qualified_postmain") != {"sha":"c177da478772da65415aff40ba2f57d4fc802e74", "run":48577406698, "job":149261539488, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7594300261}
                or qualification_082(checklist) is None
                or entry.get("m32_082_identity_qualification") != qualification_082(checklist)
                or entry.get("m32_082_native_writer_proven") is not False
                or entry.get("m32_080_native_writer_proven") is not False
                or entry.get("m32_062_native_writer_proven") is not False
                or entry.get("m32_056_native_writer_proven") is not False
                or entry.get("m32_057_native_writer_proven") is not False
                or entry.get("m32_055_native_writer_proven") is not False
                or entry.get("m32_063_native_writer_proven") is not False or "- [ ] **M32-092**" not in checklist):
            raise ValueError("STOP M32-082 candidate phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in ("M32-101 [x] scoped qualifiée", observed["sha"], f"#{observed['run']}", f"#{observed['journal']}", "FUTURE_POSTMAIN_REQUIRED", "f829633eb1a995511dd7d55c740b24ba73d885e1", "#7490537053", "#47871398312", "456e051030162155ec7884ac04f312f34960f037", "#7497329437", "#47897103067", "#7497292537", "444c87f07997b322e2284380dacac8cf81e299ae", "#7506007360", "#47971957612", "#7505974077", "12e9e0e7d32b28cc9d2c9730c0b9fde70b28c0d3", "#7528909711", "#48119051499", "#7528871624", "5d7d0746200cb515334dc2a461e63ba7413d583a", "#7540279389", "#48192515129", "#7540258499", "161c9bbdfd889ffdae9cc5e22dd22fe91795390f", "#7557454936", "#48335847699", "#7557429634", "e1ab77c185ddbe84aed91a43bab93892e9bd08c5", "#7571602271", "#48400769299", "#7571568525", "cd21910fb478df7984f6ba8d88ff11a43436bfb8", "#7588523843", "#48471695702", "#7588487410", "4fe20261cdbe2e1a44e83e52ed854443ae973067", "#7594328880", "#48577406698", "#7594300261")):
                raise ValueError("STOP M32-101 qualified lead drift " + path)
    elif phase == "M32_080_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_101(checklist)
        observed = entry.get("m32_101_qualified_postmain")
        if (proof is None or qualification_007(checklist) is None
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("requirement_acceptance") is not False
                or entry.get("postmain_required") is not True
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted", "m32_066_accepted", "m32_092_scanner_verified"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (32, 31, 73)
                or observed != {"sha":"d551c45e1962494ccc2c1a026fdd8fc0edd1e4d5", "run":47711088699, "job":146276664556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7466615665}
                or entry.get("m32_101_postmain_qualification") != proof
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_066(checklist) is None
                or entry.get("m32_066_definition_qualification") != qualification_066(checklist)
                or entry.get("m32_066_qualified_postmain") != {"sha":"c746edcf6d1f38904567217458e7fcfdad573b2e", "run":47897103067, "job":146902551215, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7497292537}
                or qualification_065(checklist) is None
                or entry.get("m32_065_guard_qualification") != qualification_065(checklist)
                or entry.get("m32_065_operator_reattested") is not False
                or entry.get("m32_065_qualified_postmain") != {"sha":"047d274524d49c72edee6732cc810640e468d3e6", "run":47971957612, "job":147159965833, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7505974077}
                or qualification_063(checklist) is None
                or entry.get("m32_063_atomic_qualification") != qualification_063(checklist)
                or entry.get("m32_063_qualified_postmain") != {"sha":"a833e2743d94cbce9e00b68b83dc1fc4440c7745", "run":48119051499, "job":147664336829, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7528871624}
                or qualification_055(checklist) is None
                or entry.get("m32_055_anchor_qualification") != qualification_055(checklist)
                or entry.get("m32_055_qualified_postmain") != {"sha":"6539c6b232c1f4aafb4b46dedd876de618662147", "run":48192515129, "job":147923737982, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7540258499}
                or qualification_057(checklist) is None
                or entry.get("m32_057_precedence_qualification") != qualification_057(checklist)
                or entry.get("m32_057_qualified_postmain") != {"sha":"e3534040b6a2bd6018ef9bd288d2ed20f0e9f0c9", "run":48335847699, "job":148416555430, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7557429634}
                or qualification_056(checklist) is None
                or entry.get("m32_056_precedence_qualification") != qualification_056(checklist)
                or entry.get("m32_056_qualified_postmain") != {"sha":"2b1d8ca6336350a19850d4823597683b69c3e5da", "run":48400769299, "job":148649535687, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7571568525}
                or qualification_062(checklist) is None
                or entry.get("m32_062_universe_qualification") != qualification_062(checklist)
                or entry.get("m32_062_qualified_postmain") != {"sha":"aac28e38cfef709e5b3b74c7d0b145df53597904", "run":48471695702, "job":148897245790, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7588487410}
                or qualification_080(checklist) is None
                or entry.get("m32_080_graph_qualification") != qualification_080(checklist)
                or entry.get("m32_080_native_writer_proven") is not False
                or entry.get("m32_062_native_writer_proven") is not False
                or entry.get("m32_056_native_writer_proven") is not False
                or entry.get("m32_057_native_writer_proven") is not False
                or entry.get("m32_055_native_writer_proven") is not False
                or entry.get("m32_063_native_writer_proven") is not False or "- [ ] **M32-092**" not in checklist):
            raise ValueError("STOP M32-080 candidate phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in ("M32-101 [x] scoped qualifiée", observed["sha"], f"#{observed['run']}", f"#{observed['journal']}", "FUTURE_POSTMAIN_REQUIRED", "f829633eb1a995511dd7d55c740b24ba73d885e1", "#7490537053", "#47871398312", "456e051030162155ec7884ac04f312f34960f037", "#7497329437", "#47897103067", "#7497292537", "444c87f07997b322e2284380dacac8cf81e299ae", "#7506007360", "#47971957612", "#7505974077", "12e9e0e7d32b28cc9d2c9730c0b9fde70b28c0d3", "#7528909711", "#48119051499", "#7528871624", "5d7d0746200cb515334dc2a461e63ba7413d583a", "#7540279389", "#48192515129", "#7540258499", "161c9bbdfd889ffdae9cc5e22dd22fe91795390f", "#7557454936", "#48335847699", "#7557429634", "e1ab77c185ddbe84aed91a43bab93892e9bd08c5", "#7571602271", "#48400769299", "#7571568525", "cd21910fb478df7984f6ba8d88ff11a43436bfb8", "#7588523843", "#48471695702", "#7588487410")):
                raise ValueError("STOP M32-101 qualified lead drift " + path)
    elif phase == "M32_062_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_101(checklist)
        observed = entry.get("m32_101_qualified_postmain")
        if (proof is None or qualification_007(checklist) is None
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("requirement_acceptance") is not False
                or entry.get("postmain_required") is not True
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted", "m32_066_accepted", "m32_092_scanner_verified"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (31, 30, 74)
                or observed != {"sha":"d551c45e1962494ccc2c1a026fdd8fc0edd1e4d5", "run":47711088699, "job":146276664556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7466615665}
                or entry.get("m32_101_postmain_qualification") != proof
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_066(checklist) is None
                or entry.get("m32_066_definition_qualification") != qualification_066(checklist)
                or entry.get("m32_066_qualified_postmain") != {"sha":"c746edcf6d1f38904567217458e7fcfdad573b2e", "run":47897103067, "job":146902551215, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7497292537}
                or qualification_065(checklist) is None
                or entry.get("m32_065_guard_qualification") != qualification_065(checklist)
                or entry.get("m32_065_operator_reattested") is not False
                or entry.get("m32_065_qualified_postmain") != {"sha":"047d274524d49c72edee6732cc810640e468d3e6", "run":47971957612, "job":147159965833, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7505974077}
                or qualification_063(checklist) is None
                or entry.get("m32_063_atomic_qualification") != qualification_063(checklist)
                or entry.get("m32_063_qualified_postmain") != {"sha":"a833e2743d94cbce9e00b68b83dc1fc4440c7745", "run":48119051499, "job":147664336829, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7528871624}
                or qualification_055(checklist) is None
                or entry.get("m32_055_anchor_qualification") != qualification_055(checklist)
                or entry.get("m32_055_qualified_postmain") != {"sha":"6539c6b232c1f4aafb4b46dedd876de618662147", "run":48192515129, "job":147923737982, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7540258499}
                or qualification_057(checklist) is None
                or entry.get("m32_057_precedence_qualification") != qualification_057(checklist)
                or entry.get("m32_057_qualified_postmain") != {"sha":"e3534040b6a2bd6018ef9bd288d2ed20f0e9f0c9", "run":48335847699, "job":148416555430, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7557429634}
                or qualification_056(checklist) is None
                or entry.get("m32_056_precedence_qualification") != qualification_056(checklist)
                or entry.get("m32_056_qualified_postmain") != {"sha":"2b1d8ca6336350a19850d4823597683b69c3e5da", "run":48400769299, "job":148649535687, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7571568525}
                or qualification_062(checklist) is None
                or entry.get("m32_062_universe_qualification") != qualification_062(checklist)
                or entry.get("m32_062_native_writer_proven") is not False
                or entry.get("m32_056_native_writer_proven") is not False
                or entry.get("m32_057_native_writer_proven") is not False
                or entry.get("m32_055_native_writer_proven") is not False
                or entry.get("m32_063_native_writer_proven") is not False or "- [ ] **M32-092**" not in checklist):
            raise ValueError("STOP M32-062 candidate phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in ("M32-101 [x] scoped qualifiée", observed["sha"], f"#{observed['run']}", f"#{observed['journal']}", "FUTURE_POSTMAIN_REQUIRED", "f829633eb1a995511dd7d55c740b24ba73d885e1", "#7490537053", "#47871398312", "456e051030162155ec7884ac04f312f34960f037", "#7497329437", "#47897103067", "#7497292537", "444c87f07997b322e2284380dacac8cf81e299ae", "#7506007360", "#47971957612", "#7505974077", "12e9e0e7d32b28cc9d2c9730c0b9fde70b28c0d3", "#7528909711", "#48119051499", "#7528871624", "5d7d0746200cb515334dc2a461e63ba7413d583a", "#7540279389", "#48192515129", "#7540258499", "161c9bbdfd889ffdae9cc5e22dd22fe91795390f", "#7557454936", "#48335847699", "#7557429634", "e1ab77c185ddbe84aed91a43bab93892e9bd08c5", "#7571602271", "#48400769299", "#7571568525")):
                raise ValueError("STOP M32-101 qualified lead drift " + path)
    elif phase == "M32_056_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_101(checklist)
        observed = entry.get("m32_101_qualified_postmain")
        if (proof is None or qualification_007(checklist) is None
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("requirement_acceptance") is not False
                or entry.get("postmain_required") is not True
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted", "m32_066_accepted", "m32_092_scanner_verified"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (30, 29, 75)
                or observed != {"sha":"d551c45e1962494ccc2c1a026fdd8fc0edd1e4d5", "run":47711088699, "job":146276664556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7466615665}
                or entry.get("m32_101_postmain_qualification") != proof
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_066(checklist) is None
                or entry.get("m32_066_definition_qualification") != qualification_066(checklist)
                or entry.get("m32_066_qualified_postmain") != {"sha":"c746edcf6d1f38904567217458e7fcfdad573b2e", "run":47897103067, "job":146902551215, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7497292537}
                or qualification_065(checklist) is None
                or entry.get("m32_065_guard_qualification") != qualification_065(checklist)
                or entry.get("m32_065_operator_reattested") is not False
                or entry.get("m32_065_qualified_postmain") != {"sha":"047d274524d49c72edee6732cc810640e468d3e6", "run":47971957612, "job":147159965833, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7505974077}
                or qualification_063(checklist) is None
                or entry.get("m32_063_atomic_qualification") != qualification_063(checklist)
                or entry.get("m32_063_qualified_postmain") != {"sha":"a833e2743d94cbce9e00b68b83dc1fc4440c7745", "run":48119051499, "job":147664336829, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7528871624}
                or qualification_055(checklist) is None
                or entry.get("m32_055_anchor_qualification") != qualification_055(checklist)
                or entry.get("m32_055_qualified_postmain") != {"sha":"6539c6b232c1f4aafb4b46dedd876de618662147", "run":48192515129, "job":147923737982, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7540258499}
                or qualification_057(checklist) is None
                or entry.get("m32_057_precedence_qualification") != qualification_057(checklist)
                or entry.get("m32_057_qualified_postmain") != {"sha":"e3534040b6a2bd6018ef9bd288d2ed20f0e9f0c9", "run":48335847699, "job":148416555430, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7557429634}
                or qualification_056(checklist) is None
                or entry.get("m32_056_precedence_qualification") != qualification_056(checklist)
                or entry.get("m32_056_native_writer_proven") is not False
                or entry.get("m32_057_native_writer_proven") is not False
                or entry.get("m32_055_native_writer_proven") is not False
                or entry.get("m32_063_native_writer_proven") is not False or "- [ ] **M32-092**" not in checklist):
            raise ValueError("STOP M32-056 candidate phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in ("M32-101 [x] scoped qualifiée", observed["sha"], f"#{observed['run']}", f"#{observed['journal']}", "FUTURE_POSTMAIN_REQUIRED", "f829633eb1a995511dd7d55c740b24ba73d885e1", "#7490537053", "#47871398312", "456e051030162155ec7884ac04f312f34960f037", "#7497329437", "#47897103067", "#7497292537", "444c87f07997b322e2284380dacac8cf81e299ae", "#7506007360", "#47971957612", "#7505974077", "12e9e0e7d32b28cc9d2c9730c0b9fde70b28c0d3", "#7528909711", "#48119051499", "#7528871624", "5d7d0746200cb515334dc2a461e63ba7413d583a", "#7540279389", "#48192515129", "#7540258499", "161c9bbdfd889ffdae9cc5e22dd22fe91795390f", "#7557454936", "#48335847699", "#7557429634")):
                raise ValueError("STOP M32-101 qualified lead drift " + path)
    elif phase == "M32_057_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_101(checklist)
        observed = entry.get("m32_101_qualified_postmain")
        if (proof is None or qualification_007(checklist) is None
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("requirement_acceptance") is not False
                or entry.get("postmain_required") is not True
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted", "m32_066_accepted", "m32_092_scanner_verified"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (29, 28, 76)
                or observed != {"sha":"d551c45e1962494ccc2c1a026fdd8fc0edd1e4d5", "run":47711088699, "job":146276664556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7466615665}
                or entry.get("m32_101_postmain_qualification") != proof
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_066(checklist) is None
                or entry.get("m32_066_definition_qualification") != qualification_066(checklist)
                or entry.get("m32_066_qualified_postmain") != {"sha":"c746edcf6d1f38904567217458e7fcfdad573b2e", "run":47897103067, "job":146902551215, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7497292537}
                or qualification_065(checklist) is None
                or entry.get("m32_065_guard_qualification") != qualification_065(checklist)
                or entry.get("m32_065_operator_reattested") is not False
                or entry.get("m32_065_qualified_postmain") != {"sha":"047d274524d49c72edee6732cc810640e468d3e6", "run":47971957612, "job":147159965833, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7505974077}
                or qualification_063(checklist) is None
                or entry.get("m32_063_atomic_qualification") != qualification_063(checklist)
                or entry.get("m32_063_qualified_postmain") != {"sha":"a833e2743d94cbce9e00b68b83dc1fc4440c7745", "run":48119051499, "job":147664336829, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7528871624}
                or qualification_055(checklist) is None
                or entry.get("m32_055_anchor_qualification") != qualification_055(checklist)
                or entry.get("m32_055_qualified_postmain") != {"sha":"6539c6b232c1f4aafb4b46dedd876de618662147", "run":48192515129, "job":147923737982, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7540258499}
                or qualification_057(checklist) is None
                or entry.get("m32_057_precedence_qualification") != qualification_057(checklist)
                or entry.get("m32_057_native_writer_proven") is not False
                or entry.get("m32_055_native_writer_proven") is not False
                or entry.get("m32_063_native_writer_proven") is not False or "- [ ] **M32-092**" not in checklist):
            raise ValueError("STOP M32-057 candidate phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in ("M32-101 [x] scoped qualifiée", observed["sha"], f"#{observed['run']}", f"#{observed['journal']}", "FUTURE_POSTMAIN_REQUIRED", "f829633eb1a995511dd7d55c740b24ba73d885e1", "#7490537053", "#47871398312", "456e051030162155ec7884ac04f312f34960f037", "#7497329437", "#47897103067", "#7497292537", "444c87f07997b322e2284380dacac8cf81e299ae", "#7506007360", "#47971957612", "#7505974077", "12e9e0e7d32b28cc9d2c9730c0b9fde70b28c0d3", "#7528909711", "#48119051499", "#7528871624", "5d7d0746200cb515334dc2a461e63ba7413d583a", "#7540279389", "#48192515129", "#7540258499")):
                raise ValueError("STOP M32-101 qualified lead drift " + path)
    elif phase == "M32_055_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_101(checklist)
        observed = entry.get("m32_101_qualified_postmain")
        if (proof is None or qualification_007(checklist) is None
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("requirement_acceptance") is not False
                or entry.get("postmain_required") is not True
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted", "m32_066_accepted", "m32_092_scanner_verified"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (28, 27, 77)
                or observed != {"sha":"d551c45e1962494ccc2c1a026fdd8fc0edd1e4d5", "run":47711088699, "job":146276664556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7466615665}
                or entry.get("m32_101_postmain_qualification") != proof
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_066(checklist) is None
                or entry.get("m32_066_definition_qualification") != qualification_066(checklist)
                or entry.get("m32_066_qualified_postmain") != {"sha":"c746edcf6d1f38904567217458e7fcfdad573b2e", "run":47897103067, "job":146902551215, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7497292537}
                or qualification_065(checklist) is None
                or entry.get("m32_065_guard_qualification") != qualification_065(checklist)
                or entry.get("m32_065_operator_reattested") is not False
                or entry.get("m32_065_qualified_postmain") != {"sha":"047d274524d49c72edee6732cc810640e468d3e6", "run":47971957612, "job":147159965833, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7505974077}
                or qualification_063(checklist) is None
                or entry.get("m32_063_atomic_qualification") != qualification_063(checklist)
                or entry.get("m32_063_qualified_postmain") != {"sha":"a833e2743d94cbce9e00b68b83dc1fc4440c7745", "run":48119051499, "job":147664336829, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7528871624}
                or qualification_055(checklist) is None
                or entry.get("m32_055_anchor_qualification") != qualification_055(checklist)
                or entry.get("m32_055_native_writer_proven") is not False
                or entry.get("m32_063_native_writer_proven") is not False or "- [ ] **M32-092**" not in checklist):
            raise ValueError("STOP M32-055 candidate phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in ("M32-101 [x] scoped qualifiée", observed["sha"], f"#{observed['run']}", f"#{observed['journal']}", "FUTURE_POSTMAIN_REQUIRED", "f829633eb1a995511dd7d55c740b24ba73d885e1", "#7490537053", "#47871398312", "456e051030162155ec7884ac04f312f34960f037", "#7497329437", "#47897103067", "#7497292537", "444c87f07997b322e2284380dacac8cf81e299ae", "#7506007360", "#47971957612", "#7505974077", "12e9e0e7d32b28cc9d2c9730c0b9fde70b28c0d3", "#7528909711", "#48119051499", "#7528871624")):
                raise ValueError("STOP M32-101 qualified lead drift " + path)
    elif phase == "M32_063_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_101(checklist)
        observed = entry.get("m32_101_qualified_postmain")
        if (proof is None or qualification_007(checklist) is None
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("requirement_acceptance") is not False
                or entry.get("postmain_required") is not True
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted", "m32_066_accepted", "m32_092_scanner_verified"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (27, 26, 78)
                or observed != {"sha":"d551c45e1962494ccc2c1a026fdd8fc0edd1e4d5", "run":47711088699, "job":146276664556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7466615665}
                or entry.get("m32_101_postmain_qualification") != proof
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_066(checklist) is None
                or entry.get("m32_066_definition_qualification") != qualification_066(checklist)
                or entry.get("m32_066_qualified_postmain") != {"sha":"c746edcf6d1f38904567217458e7fcfdad573b2e", "run":47897103067, "job":146902551215, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7497292537}
                or qualification_065(checklist) is None
                or entry.get("m32_065_guard_qualification") != qualification_065(checklist)
                or entry.get("m32_065_operator_reattested") is not False
                or entry.get("m32_065_qualified_postmain") != {"sha":"047d274524d49c72edee6732cc810640e468d3e6", "run":47971957612, "job":147159965833, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7505974077}
                or qualification_063(checklist) is None
                or entry.get("m32_063_atomic_qualification") != qualification_063(checklist)
                or entry.get("m32_063_native_writer_proven") is not False or "- [ ] **M32-092**" not in checklist):
            raise ValueError("STOP M32-063 candidate phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in ("M32-101 [x] scoped qualifiée", observed["sha"], f"#{observed['run']}", f"#{observed['journal']}", "FUTURE_POSTMAIN_REQUIRED", "f829633eb1a995511dd7d55c740b24ba73d885e1", "#7490537053", "#47871398312", "456e051030162155ec7884ac04f312f34960f037", "#7497329437", "#47897103067", "#7497292537", "444c87f07997b322e2284380dacac8cf81e299ae", "#7506007360", "#47971957612", "#7505974077")):
                raise ValueError("STOP M32-101 qualified lead drift " + path)
    elif phase == "M32_065_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_101(checklist)
        observed = entry.get("m32_101_qualified_postmain")
        if (proof is None or qualification_007(checklist) is None
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("requirement_acceptance") is not False
                or entry.get("postmain_required") is not True
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted", "m32_066_accepted", "m32_092_scanner_verified"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (26, 25, 79)
                or observed != {"sha":"d551c45e1962494ccc2c1a026fdd8fc0edd1e4d5", "run":47711088699, "job":146276664556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7466615665}
                or entry.get("m32_101_postmain_qualification") != proof
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_066(checklist) is None
                or entry.get("m32_066_definition_qualification") != qualification_066(checklist)
                or entry.get("m32_066_qualified_postmain") != {"sha":"c746edcf6d1f38904567217458e7fcfdad573b2e", "run":47897103067, "job":146902551215, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7497292537}
                or qualification_065(checklist) is None
                or entry.get("m32_065_guard_qualification") != qualification_065(checklist)
                or entry.get("m32_065_operator_reattested") is not False or "- [ ] **M32-092**" not in checklist):
            raise ValueError("STOP M32-065 candidate phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in ("M32-101 [x] scoped qualifiée", observed["sha"], f"#{observed['run']}", f"#{observed['journal']}", "FUTURE_POSTMAIN_REQUIRED", "f829633eb1a995511dd7d55c740b24ba73d885e1", "#7490537053", "#47871398312", "456e051030162155ec7884ac04f312f34960f037", "#7497329437", "#47897103067", "#7497292537")):
                raise ValueError("STOP M32-101 qualified lead drift " + path)
    elif phase == "M32_066_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED":
        proof = qualification_101(checklist)
        observed = entry.get("m32_101_qualified_postmain")
        if (proof is None or qualification_007(checklist) is None
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("requirement_acceptance") is not False
                or entry.get("postmain_required") is not True
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted", "m32_066_accepted", "m32_092_scanner_verified"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (25, 24, 80)
                or observed != {"sha":"d551c45e1962494ccc2c1a026fdd8fc0edd1e4d5", "run":47711088699, "job":146276664556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7466615665}
                or entry.get("m32_101_postmain_qualification") != proof
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or qualification_066(checklist) is None
                or entry.get("m32_066_definition_qualification") != qualification_066(checklist) or "- [ ] **M32-092**" not in checklist):
            raise ValueError("STOP M32-066 candidate phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in ("M32-101 [x] scoped qualifiée", observed["sha"], f"#{observed['run']}", f"#{observed['journal']}", "FUTURE_POSTMAIN_REQUIRED", "f829633eb1a995511dd7d55c740b24ba73d885e1", "#7490537053", "#47871398312")):
                raise ValueError("STOP M32-101 qualified lead drift " + path)
    elif phase == "SOURCE_ONLY_CANDIDATE_AFTER_QUALIFIED_M32_101":
        proof = qualification_101(checklist)
        observed = entry.get("m32_101_qualified_postmain")
        if (proof is None or qualification_007(checklist) is None
                or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("requirement_acceptance") is not False
                or entry.get("postmain_required") is not True
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted", "m32_066_accepted", "m32_092_scanner_verified"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (24, 24, 80)
                or observed != {"sha":"d551c45e1962494ccc2c1a026fdd8fc0edd1e4d5", "run":47711088699, "job":146276664556, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7466615665}
                or entry.get("m32_101_postmain_qualification") != proof
                or entry.get("m32_007_qualified_postmain") != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}
                or "- [ ] **M32-066**" not in checklist or "- [ ] **M32-092**" not in checklist):
            raise ValueError("STOP M32-101 qualified phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in ("M32-101 [x] scoped qualifiée", observed["sha"], f"#{observed['run']}", f"#{observed['journal']}", "FUTURE_POSTMAIN_REQUIRED")):
                raise ValueError("STOP M32-101 qualified lead drift " + path)
    elif phase == "SOURCE_ONLY_CANDIDATE_AFTER_QUALIFIED_M32_007":
        proof = qualification_007(checklist)
        observed = entry.get("m32_007_qualified_postmain")
        if (proof is None or entry.get("candidate_status") != phase
                or entry.get("candidate_ci_status") != "NOT_RUN_UNQUALIFIED"
                or entry.get("requirement_acceptance") is not False
                or any(entry.get(k) is not False for k in ("historical_execution", "semantic_equivalence", "runtime_admitted", "old_pr35_admitted", "old_pr215_admitted"))
                or (closed, entry.get("main_closed"), entry.get("main_open")) != (23, 23, 81)
                or observed != {"sha":"17e3278fe57f690836cdccfae279a79171fa9727", "run":47646285946, "job":146071876843, "status":"COMPLETED_SUCCESS_EXACT_MAIN", "journal":7457248051}):
            raise ValueError("STOP M32-007 qualified phase promotion")
        for path, lead in leads.items():
            if not all(token in lead for token in ("M32-007 [x] scoped qualifiée", observed["sha"], f"#{observed['run']}", f"#{observed['journal']}")):
                raise ValueError("STOP M32-007 qualified lead drift " + path)
    elif phase != "SOURCE_ONLY_CANDIDATE_UNQUALIFIED" or entry.get("candidate_status") == scoped_phase or qualification_007(checklist) is not None:
        raise ValueError("STOP candidate phase promotion")
    if entry.get("writer_admitted") is not False or entry.get("operator_accepted") is not False:
        raise ValueError("STOP false operator or writer admission")
    if entry.get("source_ci_status") != "COMPLETED_SUCCESS_EXACT_HEAD":
        raise ValueError("STOP source CI claim")
    source_head = entry.get("source_ci_head")
    source_run = entry.get("source_ci_run")
    if not isinstance(source_head, str) or not re.fullmatch(r"[0-9a-f]{40}", source_head):
        raise ValueError("STOP source SHA malformed")
    if type(source_run) is not int or source_run <= 0:
        raise ValueError("STOP source CI run malformed")
    if f"CI #{source_run} PASS" not in line:
        raise ValueError("STOP source CI unlinked")
    for path, lead in leads.items():
        if source_head not in lead or f"#{source_run}" not in lead:
            raise ValueError("STOP source CI proof drift " + path)
    post_state = entry.get("parent_postmain_status")
    if post_state == "PENDING_UNQUALIFIED":
        if f"postmain #{run} PENDING" not in line:
            raise ValueError("STOP pending CI portrayed as success")
    elif post_state == "COMPLETED_SUCCESS_EXACT_MAIN":
        if entry.get("attested_postmain_sha") != sha or f"postmain #{run} PASS" not in line:
            raise ValueError("STOP postmain success without same SHA attestation")
    else:
        raise ValueError("STOP postmain status unrecognized")
    if phase in (HOSTED_PHASE, SAMPLE_PHASE, R7_REVIEW_PHASE, RENDERER_PHASE, CONNECT_AUDIT_PHASE, *G2D_REVIEW_PHASES):
        if post_state != "COMPLETED_SUCCESS_EXACT_MAIN":
            raise ValueError("STOP exact parent postmain proof required")
    elif phase in (*REPLY_PHASES, SERVICE_PHASE, READER_PHASE, COMMAND_PHASE, LIFETIME_PHASE, "M32_024_029_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED", "M32_010_084_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED",
                 "M32_010_R1_FIXTURE_CLAIM_REFUSAL_HEAD_CI_REQUIRED",
                 "M32_022_R5_REFUSAL_WITHOUT_REPAIR_HEAD_CI_REQUIRED",
                 "M32_021_FICTIONAL_RAM_PROVENANCE_HEAD_CI_REQUIRED",
                 "M32_011_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED",
                 "M32_012_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED",
                 "M32_011_HELD_CHAIN_FINAL_PATH_HEAD_CI_REQUIRED",
                 "M32_012_OBSERVED_ANCESTOR_ABA_HEAD_CI_REQUIRED",
                 "M32_013_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED",
                 "M32_018_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED",
                 "M32_016_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED",
                 "M32_018_CONTROLLED_TRIAD_SUBSTITUTION_HEAD_CI_REQUIRED",
                 "M32_060_CALENDAR_MAP_FIXTURE_HEAD_CI_REQUIRED",
                 "M32_058_STRICT_WINDOW_FIXTURE_HEAD_CI_REQUIRED",
                 "M32_060_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED") and (
            post_state != "PENDING_UNQUALIFIED" or entry.get("attested_postmain_sha") is not None):
        raise ValueError("STOP fixture parent postmain status drift")
    if phase in ("M32_054_FICTIONAL_EVENT_FIELDS_HEAD_CI_REQUIRED", "M32_086_OFFLINE_MANUAL_JOURNEY_HEAD_CI_REQUIRED", "M32_078_MATRIX_AUDIT_HEAD_CI_REQUIRED", "SOURCE_ONLY_AFTER_QUALIFIED_M32_078", "M32_077_FICTIONAL_REFUSAL_AND_RESET_HEAD_CI_REQUIRED", "M32_077_FICTIONAL_SESSION_HEAD_CI_REQUIRED", "M32_023_024_RAM_SESSION_HEAD_CI_REQUIRED", "M32_029_RAM_RESPONSE_HEAD_CI_REQUIRED", "M32_025_029_RAM_SHUTDOWN_HEAD_CI_REQUIRED", "M32_028_029_RAM_RECEIPT_HEAD_CI_REQUIRED", "M32_093_GLIB_LOCK_HEAD_CI_REQUIRED", "M32_029_RAM_PROGRESS_HEAD_CI_REQUIRED", "M32_092_093_SCOPED_CLOSURE_HEAD_CI_REQUIRED", "M32_064_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_015_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_019_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_017_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_014_INTERPROCESS_NATIVE_LOCKS_HEAD_CI_REQUIRED", "M32_014_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_020_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_016_DISTINCT_SIDECARS_HEAD_CI_REQUIRED") and post_state != "COMPLETED_SUCCESS_EXACT_MAIN":
        raise ValueError("STOP M32-083 postmain proof required")
    return sha, run, closed

class M32DatedStatusTruth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.short=SHORT.read_text(encoding="utf-8")
        cls.checklist=MASTER.read_text(encoding="utf-8")
        data=json.loads((ROOT/"docs/continuity/HANDOFF_CURRENT.json").read_text(encoding="utf-8"))
        cls.entry=next(iter(data.values()))
        cls.leads={p:(ROOT/p).read_text(encoding="utf-8").split("\n\n",1)[0]
                   for p in CHECKPOINT_LEADS}

    def test_12_current_date_and_evidence_status_consistent(self):
        sha,run,closed=guard_dated_status(self.short,self.entry,self.leads,self.checklist)
        self.assertRegex(sha,r"^[0-9a-f]{40}$")
        self.assertGreater(run,0)
        self.assertEqual(closed,21 + int(qualification_041(self.checklist) is not None) + int(qualification_038(self.checklist) is not None) + int(qualification(self.checklist) is not None) + int(qualification_007(self.checklist) is not None) + int(qualification_101(self.checklist) is not None) + int(qualification_066(self.checklist) is not None) + int(qualification_065(self.checklist) is not None) + int(qualification_063(self.checklist) is not None) + int(qualification_055(self.checklist) is not None) + int(qualification_057(self.checklist) is not None) + int(qualification_056(self.checklist) is not None) + int(qualification_062(self.checklist) is not None) + int(qualification_080(self.checklist) is not None) + int(qualification_082(self.checklist) is not None) + int(qualification_081(self.checklist) is not None) + int(qualification_059(self.checklist) is not None) + int(qualification_061(self.checklist) is not None) + int(qualification_053(self.checklist) is not None) + int(qualification_052(self.checklist) is not None) + int(qualification_079(self.checklist) is not None) + int(qualification_060(self.checklist) is not None) + int(qualification_058(self.checklist) is not None) + int(qualification_083(self.checklist) is not None) + int(qualification_054(self.checklist) is not None) + int(qualification_086(self.checklist) is not None) + int(qualification_078(self.checklist) is not None) + sum(qualification_security(self.checklist, task) is not None for task in ("M32-092", "M32-093")) + int(qualification_064(self.checklist) is not None) + int(qualification_015(self.checklist) is not None) + int(qualification_019(self.checklist) is not None) + int(qualification_017(self.checklist) is not None) + int(qualification_014(self.checklist) is not None) + int(qualification_020(self.checklist) is not None) + int(qualification_016(self.checklist) is not None) + int(qualification_018(self.checklist) is not None) + int(qualification_013(self.checklist) is not None) + int(qualification_012(self.checklist) is not None) + int(qualification_011(self.checklist) is not None)
                         + sum(qualification_windows(self.checklist, task) is not None for task in ("M32-009", "M32-010", "M32-021", "M32-022", "M32-084"))
                         + sum(qualification_refusals(self.checklist, task) is not None for task in ("M32-024", "M32-029"))
                         + sum(qualification_lifetime(self.checklist, task) is not None for task in ("M32-023", "M32-028")))

    def test_23_scoped_candidate_phase_requires_exact_proof_and_pending_final_ci(self):
        scoped = "SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED"
        if self.entry.get("current_phase") != scoped:
            fake = dict(self.entry, current_phase=scoped)
            with self.assertRaisesRegex(ValueError, "candidate phase promotion"):
                guard_dated_status(self.short, fake, self.leads, self.checklist)
            return
        guard_dated_status(self.short, self.entry, self.leads, self.checklist)
        for patch in (
                {"current_phase": "SOURCE_ONLY_CANDIDATE_UNQUALIFIED"},
                {"candidate_ci_status": "COMPLETED_SUCCESS_EXACT_HEAD"},
                {"postmain_required": False}, {"requirement_acceptance": True},
                {"runtime_admitted": True}, {"main_closed": 22},
                {"registry_ci_head": "0"*40}, {"registry_sha256": "0"*64},
                {"issue38_comment": 99999999999}):
            with self.subTest(patch=patch), self.assertRaisesRegex(
                    ValueError, "candidate phase promotion|scoped candidate"):
                guard_dated_status(self.short, {**self.entry, **patch},
                                   self.leads, self.checklist)
        heads = dict(self.leads)
        p = "docs/continuity/NEXT.md"
        heads[p] = heads[p].replace(self.entry["registry_sha256"], "0"*64)
        with self.assertRaisesRegex(ValueError, "scoped candidate lead proof drift"):
            guard_dated_status(self.short, self.entry, heads, self.checklist)

    def test_24_m32_007_candidate_requires_proof_and_final_ci(self):
        phase = "M32_007_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED"
        if self.entry.get("current_phase") != phase:
            self.assertIn(self.entry.get("current_phase"), ("SOURCE_ONLY_CANDIDATE_AFTER_QUALIFIED_M32_007", "M32_101_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "SOURCE_ONLY_CANDIDATE_AFTER_QUALIFIED_M32_101", "M32_066_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_065_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_063_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_055_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_057_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_056_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_062_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_080_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_082_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_081_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_059_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_061_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "SOURCE_ONLY_CANDIDATE_AFTER_QUALIFIED_M32_061", "M32_053_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_079_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_060_CALENDAR_MAP_FIXTURE_HEAD_CI_REQUIRED", "M32_058_STRICT_WINDOW_FIXTURE_HEAD_CI_REQUIRED", "M32_060_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_060_CANDIDATE_AFTER_PARENT_POSTMAIN_NEW_HEAD_CI_REQUIRED", "SOURCE_ONLY_AFTER_QUALIFIED_M32_060", "M32_058_ACTIVE_CONFLICT_WITNESS_HEAD_CI_REQUIRED", "SOURCE_ONLY_AFTER_QUALIFIED_M32_058", "M32_083_EXPLICIT_READER_DISCLOSURE_HEAD_CI_REQUIRED", "M32_054_FICTIONAL_EVENT_FIELDS_HEAD_CI_REQUIRED", "M32_086_OFFLINE_MANUAL_JOURNEY_HEAD_CI_REQUIRED", "M32_078_MATRIX_AUDIT_HEAD_CI_REQUIRED", "SOURCE_ONLY_AFTER_QUALIFIED_M32_078", "M32_077_FICTIONAL_REFUSAL_AND_RESET_HEAD_CI_REQUIRED", "M32_077_FICTIONAL_SESSION_HEAD_CI_REQUIRED", "M32_023_024_RAM_SESSION_HEAD_CI_REQUIRED", "M32_029_RAM_RESPONSE_HEAD_CI_REQUIRED", "M32_025_029_RAM_SHUTDOWN_HEAD_CI_REQUIRED", "M32_028_029_RAM_RECEIPT_HEAD_CI_REQUIRED", "M32_093_GLIB_LOCK_HEAD_CI_REQUIRED", "M32_029_RAM_PROGRESS_HEAD_CI_REQUIRED", "M32_092_093_SCOPED_CLOSURE_HEAD_CI_REQUIRED", "M32_064_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_015_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_019_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_017_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_014_INTERPROCESS_NATIVE_LOCKS_HEAD_CI_REQUIRED", "M32_014_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_020_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_016_DISTINCT_SIDECARS_HEAD_CI_REQUIRED", "M32_018_CONTROLLED_TRIAD_SUBSTITUTION_HEAD_CI_REQUIRED", "M32_016_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_018_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_013_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_012_OBSERVED_ANCESTOR_ABA_HEAD_CI_REQUIRED", "M32_011_HELD_CHAIN_FINAL_PATH_HEAD_CI_REQUIRED", "M32_012_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_011_SCOPED_CLOSURE_CANDIDATE_NEW_HEAD_CI_REQUIRED", "M32_021_FICTIONAL_RAM_PROVENANCE_HEAD_CI_REQUIRED", "M32_022_R5_REFUSAL_WITHOUT_REPAIR_HEAD_CI_REQUIRED", "M32_010_R1_FIXTURE_CLAIM_REFUSAL_HEAD_CI_REQUIRED", *REPLY_PHASES, SERVICE_PHASE, READER_PHASE, COMMAND_PHASE, LIFETIME_PHASE, "M32_024_029_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED", "M32_010_084_SCOPED_CLOSURE_CANDIDATES_NEW_HEAD_CI_REQUIRED"))
            guard_dated_status(self.short, self.entry, self.leads, self.checklist)
            for patch in ({"m32_007_qualified_postmain": None}, {"main_closed": 22}, {"runtime_admitted": True},
                          {"current_phase": phase}, {"requirement_acceptance": True}):
                with self.subTest(patch=patch), self.assertRaisesRegex(ValueError, "phase promotion"):
                    guard_dated_status(self.short, {**self.entry, **patch}, self.leads, self.checklist)
            return
        guard_dated_status(self.short, self.entry, self.leads, self.checklist)
        for patch in ({"current_phase": "SOURCE_ONLY_CANDIDATE_UNQUALIFIED"},
                      {"candidate_ci_status": "COMPLETED_SUCCESS_EXACT_HEAD"},
                      {"postmain_required": False}, {"requirement_acceptance": True},
                      {"old_pr215_admitted": True}, {"main_closed": 23},
                      {"m32_007_terminal_qualification": None}):
            with self.subTest(patch=patch), self.assertRaisesRegex(ValueError, "candidate phase promotion"):
                guard_dated_status(self.short, {**self.entry, **patch}, self.leads, self.checklist)
        heads = dict(self.leads)
        path = "docs/continuity/NEXT.md"
        heads[path] = heads[path].replace(self.entry["m32_007_terminal_qualification"]["registry_blob"], "0"*40)
        with self.assertRaisesRegex(ValueError, "candidate lead drift"):
            guard_dated_status(self.short, self.entry, heads, self.checklist)

    def test_13_falsified_or_stale_date_refused(self):
        bad=dict(self.entry,date="2026-11-12")
        with self.assertRaisesRegex(ValueError,"date drift"):
            guard_dated_status(self.short,bad,self.leads,self.checklist)
        with self.assertRaisesRegex(ValueError,"short date drift"):
            guard_dated_status(self.short.replace(f"date={self.entry['date']}","date=2026-11-12"),
                               self.entry,self.leads,self.checklist)

    def test_14_unattested_success_refused(self):
        forged=dict(self.entry,parent_postmain_status="COMPLETED_SUCCESS_EXACT_MAIN",
                    attested_postmain_sha="0"*40)
        with self.assertRaisesRegex(ValueError,"postmain success without"):
            guard_dated_status(self.short,forged,self.leads,self.checklist)

    def test_15_false_writer_operator_or_gate_promotion_refused(self):
        for patch in ({"writer_admitted":True},{"operator_accepted":True},
                      {"current_phase":"ACCEPTED"},{"gate":"ACCEPTED"}):
            with self.subTest(patch=patch),self.assertRaisesRegex(ValueError,
                    "admission|promotion"):
                guard_dated_status(self.short,{**self.entry,**patch},
                                   self.leads,self.checklist)

    def test_16_forged_source_ci_proof_refused(self):
        with self.assertRaisesRegex(ValueError,"source CI proof drift"):
            guard_dated_status(self.short,{**self.entry,"source_ci_head":"a"*40},
                               self.leads,self.checklist)
        with self.assertRaisesRegex(ValueError,"source CI unlinked"):
            guard_dated_status(self.short,{**self.entry,"source_ci_run":99999999999},
                               self.leads,self.checklist)

    def test_17_false_short_counter_or_source_outcome_refused(self):
        with self.assertRaisesRegex(ValueError,"short count drift"):
            guard_dated_status(self.short.replace(f"{self.entry['closed']}/{self.entry['open']}","12/92",1),
                               self.entry,self.leads,self.checklist)
        with self.assertRaisesRegex(ValueError,"source CI claim"):
            guard_dated_status(self.short,{**self.entry,
                               "source_ci_status":"PENDING_UNQUALIFIED"},
                               self.leads,self.checklist)

    def test_18_missing_safety_boundary_in_resume_or_lead_refused(self):
        bad_short = self.short.replace("R3 partiel", "R3 absent", 1)
        with self.assertRaisesRegex(ValueError, "safety boundary drift"):
            guard_dated_status(bad_short, self.entry, self.leads, self.checklist)
        bad_leads = dict(self.leads)
        p = "docs/continuity/NEXT.md"
        bad_leads[p] = bad_leads[p].replace("D3c conception", "D3c absent", 1)
        with self.assertRaisesRegex(ValueError, "safety boundary drift"):
            guard_dated_status(self.short, self.entry, bad_leads, self.checklist)
        bad_leads = dict(self.leads)
        p = "docs/continuity/RESUME_PROMPT.md"
        bad_leads[p] = bad_leads[p].replace("live SQLite WAL-index", "WAL sans garde", 1)
        with self.assertRaisesRegex(ValueError, "safety boundary drift"):
            guard_dated_status(self.short, self.entry, bad_leads, self.checklist)


    def test_19_old_dated_handoff_checkpoint_preserved(self):
        """Previous dated record stays in document history, never retroactively updated."""
        marker = ("**20/11/2026 — PR #399 P3bd FUSIONNÉE CI/POSTMAIN PASS ; "
                  "P3be FILTRE SCÈNE SOURCE HISTORIQUE FICTIVE CANDIDAT.**")
        for path in CHECKPOINT_LEADS:
            with self.subTest(path=path):
                doc=(ROOT/path).read_text(encoding="utf-8")
                self.assertEqual(doc.count(marker),1)
                old_header=doc.split(marker,1)[1].split("\n\n",1)[0]
                self.assertIn("c1c3f5489cd69bcd86c6022ce7a559d2c5c7ac83",old_header)
                self.assertIn("#44769664255",old_header)
                self.assertGreater(doc.index(marker),doc.index("\n\n"))

    def test_20_pending_postmain_not_pass_and_writer_still_refused(self):
        """Invert the actual dated status; never treat pending as success or vice versa."""
        state=self.entry["parent_postmain_status"]
        if state=="PENDING_UNQUALIFIED":
            fake={**self.entry,"parent_postmain_status":"COMPLETED_SUCCESS_EXACT_MAIN",
                  "attested_postmain_sha":self.entry["parent_main"]}
            expected="postmain success without same SHA attestation"
        elif state=="COMPLETED_SUCCESS_EXACT_MAIN":
            fake={**self.entry,"parent_postmain_status":"PENDING_UNQUALIFIED",
                  "attested_postmain_sha":None}
            expected="pending CI portrayed as success"
        else:
            self.fail("STOP unknown postmain state in negative test")
        with self.assertRaisesRegex(ValueError,expected):
            guard_dated_status(self.short,fake,self.leads,self.checklist)
        self.assertEqual(self.entry["gate"],"IN_PROGRESS_NOT_ACCEPTED")
        self.assertIs(self.entry["writer_admitted"],False)
        self.assertIs(self.entry["operator_accepted"],False)


    @staticmethod
    def issue38_scoped_audit_entry():
        """M32-006 belongs to its original dated evidence, not latest handoff."""
        data=json.loads((ROOT/"docs/continuity/HANDOFF_CURRENT.json").read_text(encoding="utf-8"))
        return data["m32_20261120_p3bg_m32_006_candidate_after_pr401"]

    def test_21_issue38_scoped_metadata_audit(self):
        audit=self.issue38_scoped_audit_entry()
        doc=(ROOT/"docs/qualification/M3_2_M32_006_ISSUE38_APPEND_ONLY_SCOPED_AUDIT_20261120.md").read_text(encoding="utf-8")
        for marker in ("737 commentaires accessibles","737 IDs uniques",
                       "#6194801978","#7050753731","#44800008968",
                       "#44800413136","#44818205234","NOT_PROVEN"):
            self.assertIn(marker,doc)
        self.assertIn("- [x] **M32-006**",self.checklist)
        self.assertTrue(legacy_gate_valid(self.checklist, "M32-007"))
        self.assertEqual(audit["m32_006_comment_count"],737)
        self.assertEqual(audit["m32_006_unique_comments"],737)
        self.assertIs(audit["m32_006_historical_deletions_proven_absent"],False)

    def test_22_false_issue38_historical_assertion_refused(self):
        audit=self.issue38_scoped_audit_entry()
        doc=(ROOT/"docs/qualification/M3_2_M32_006_ISSUE38_APPEND_ONLY_SCOPED_AUDIT_20261120.md").read_text(encoding="utf-8")
        def guard(text, entry):
            if "737 commentaires accessibles" not in text or "#7050753731" not in text:
                raise ValueError("STOP journal baseline drift")
            if "#44800008968" not in text or "FAILURE" not in text:
                raise ValueError("STOP failure erased")
            if entry.get("m32_006_historical_deletions_proven_absent") is not False:
                raise ValueError("STOP deletion absence invented")
        guard(doc,audit)
        with self.assertRaisesRegex(ValueError,"baseline drift"):
            guard(doc.replace("737 commentaires accessibles","738 commentaires accessibles"),audit)
        with self.assertRaisesRegex(ValueError,"failure erased"):
            guard(doc.replace("FAILURE","PASS"),audit)
        with self.assertRaisesRegex(ValueError,"deletion absence"):
            guard(doc,{**audit,"m32_006_historical_deletions_proven_absent":True})

if __name__ == "__main__":
    unittest.main()

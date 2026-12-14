"""Source-only M32-050 closure evidence contract; never authenticates GitHub or grants runtime authority."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "docs/qualification/M3_2_M32_050_TERMINAL_DISPOSITIONS_CANDIDATE_20261206.json"
MATRIX_PATH = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
MARK = "M32-050_TERMINAL_REGISTRY_CI_SCOPED"
BASE_PARENT = "53090348315f256cbe85853566ee158e5a6befb5"
BASE_POSTMAIN = 47600609688

def qualification(checklist, matrix=None):
    """Return a recorded scoped qualification or None; a bare checkbox is invalid.
    The actual remote run must be verified by the integrator before recording it.
    This checker verifies the immutable registry digest and cross-file record.
    """
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-050 closure " + reason)
    matrix = json.loads(MATRIX_PATH.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-050")
    rec = row.get("m32_050_terminal_qualification")
    checked = "- [x] **M32-050**" in checklist
    opened = "- [ ] **M32-050**" in checklist
    need(checked != opened, "checkbox uniqueness")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED"
             and rec is None, "premature proof")
        return None
    need(row["status"] == "CLOSED_SCOPED" and isinstance(rec, dict), "missing scoped record")
    need(rec.get("scope") == MARK and rec.get("parent_main") == BASE_PARENT
         and rec.get("parent_postmain_run") == BASE_POSTMAIN
         and rec.get("parent_postmain_status") == "COMPLETED_SUCCESS_EXACT_MAIN", "parent proof")
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    need(registry["parent_main"] == BASE_PARENT
         and registry["parent_postmain"]["run"] == BASE_POSTMAIN
         and registry["parent_postmain"]["status_at_observation"] == "COMPLETED_SUCCESS_EXACT_MAIN",
         "registry parent")
    need(rec.get("registry_sha256") == hashlib.sha256(REGISTRY.read_text(encoding="utf-8").encode("utf-8")).hexdigest(),
         "registry digest")
    need(rec.get("registry_ci_status") == "COMPLETED_SUCCESS_EXACT_HEAD"
         and rec.get("registry_ci_event") == "pull_request"
         and rec.get("registry_ci_step") == 33
         and rec.get("registry_ci_step_conclusion") == "success", "registry CI")
    need(isinstance(rec.get("registry_ci_head"), str)
         and bool(re.fullmatch(r"[a-f0-9]{40}", rec["registry_ci_head"]))
         and rec["registry_ci_head"] != BASE_PARENT, "registry HEAD")
    for key in ("registry_ci_run", "registry_ci_job", "journal_comment"):
        need(type(rec.get(key)) is int and rec[key] >= 1000000, "missing " + key)
    need(rec["registry_ci_run"] not in (47587943140, BASE_POSTMAIN), "reused parent CI")
    need(rec.get("date") == "2026-12-06" or bool(re.fullmatch(r"2026-12-\d{2}", str(rec.get("date")))),
         "date")
    need(all(rec.get(key) is False for key in
             ("semantic_equivalence", "runtime_admission", "old_merge", "old_execution")),
         "false authority")
    need(rec.get("paths") == 84 and rec.get("pairs") == 20
         and rec.get("candidate_ci_and_postmain_required") is True, "scope")
    tokens = (MARK, rec["registry_ci_head"], f"#{rec['registry_ci_run']}",
              str(rec["registry_sha256"]), f"#{rec['journal_comment']}")
    entry = re.search(r"(?ms)^- \[x\] \*\*M32-050\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    need(entry is not None and all(t in entry.group(0) for t in tokens), "checklist evidence")
    need(all(t in row["evidence"] for t in tokens), "matrix evidence")
    proof = row["proof_audit"]
    step = row["workflow_step_audit"]
    need(proof["workflow_head_sha"] == rec["registry_ci_head"]
         and proof["workflow_run_id"] == rec["registry_ci_run"]
         and proof["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY"
         and proof["operator_runtime_acceptance"] is False
         and proof["individual_test_step_result"] is None
         and step["job_id"] == rec["registry_ci_job"] and step["step_number"] == 33
         and step["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB"
         and step["Windows_operator_workflow_admission"] is False, "CI provenance")
    return rec

def legacy_gate_valid(checklist, task, matrix=None):
    if task == "M32-060":
        from m32_060_closure_contract import qualification_060
        try:
            qualification_060(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-079":
        from m32_079_closure_contract import qualification_079
        try:
            qualification_079(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-053":
        from m32_053_closure_contract import qualification_053
        try:
            qualification_053(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-061":
        from m32_061_closure_contract import qualification_061
        try:
            qualification_061(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-059":
        from m32_059_closure_contract import qualification_059
        try:
            qualification_059(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-081":
        from m32_081_closure_contract import qualification_081
        try:
            qualification_081(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-082":
        from m32_082_closure_contract import qualification_082
        try:
            qualification_082(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-080":
        from m32_080_closure_contract import qualification_080
        try:
            qualification_080(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-062":
        from m32_062_closure_contract import qualification_062
        try:
            qualification_062(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-056":
        from m32_056_closure_contract import qualification_056
        try:
            qualification_056(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-057":
        from m32_057_closure_contract import qualification_057
        try:
            qualification_057(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-055":
        from m32_055_closure_contract import qualification_055
        try:
            qualification_055(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-063":
        from m32_063_closure_contract import qualification_063
        try:
            qualification_063(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-065":
        from m32_065_closure_contract import qualification_065
        try:
            qualification_065(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-066":
        from m32_066_closure_contract import qualification_066
        try:
            qualification_066(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-078":
        from m32_078_closure_contract import qualification_078
        try:
            qualification_078(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task == "M32-007":
        from m32_007_closure_contract import qualification_007
        try:
            qualification_007(checklist, matrix)
            return True
        except (ValueError, KeyError, TypeError, StopIteration):
            return False
    if task != "M32-050":
        return f"- [ ] **{task}**" in checklist and f"- [x] **{task}**" not in checklist
    try:
        qualification(checklist, matrix)
        return True
    except (ValueError, KeyError, TypeError, StopIteration):
        return False

def forged_checked(checklist, task):
    """Always make a negative fixture, even after a genuine scoped closure."""
    marker = MARK if task == "M32-050" else "M32-007_TERMINAL_RECONCILIATION_CI_SCOPED" if task == "M32-007" else None
    if task == "M32-078":
        marker = "DOCUMENTARY_MATRIX_SNAPSHOT_ONLY"
    forged = checklist.replace(f"- [ ] **{task}**", f"- [x] **{task}**")
    return forged.replace(marker, "MISSING_TERMINAL_PROOF") if marker else forged

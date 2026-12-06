"""Dated source-only M32-007 reconciliation; no runtime or historical admission."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "docs/qualification/M3_2_M32_007_PR215_TERMINAL_DISPOSITIONS_CANDIDATE_20261206.json"
MATRIX_PATH = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
MARK = "M32-007_TERMINAL_RECONCILIATION_CI_SCOPED"

def qualification_007(checklist, matrix=None):
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-007 closure " + reason)
    matrix = json.loads(MATRIX_PATH.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-007")
    rec = row.get("m32_007_terminal_qualification")
    checked = "- [x] **M32-007**" in checklist
    opened = "- [ ] **M32-007**" in checklist
    need(checked != opened, "checkbox uniqueness")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and rec is None, "premature proof")
        return None
    need(row["status"] == "CLOSED_SCOPED" and isinstance(rec, dict), "missing scoped record")
    expected = json.loads("{\"scope\":\"M32-007_TERMINAL_RECONCILIATION_CI_SCOPED\",\"date\":\"2026-12-06\",\"parent_main\":\"f1453396de925cd0c2c132dade5a2e5467357c0e\",\"parent_postmain\":47612791117,\"registry_blob\":\"e1a8e11ce717abdb51a6bbeb6fe1b35c91933d1f\",\"registry_ci_head\":\"d8278ae98d891920540b6068a85234625e123df0\",\"registry_ci_run\":47636654560,\"registry_ci_job\":146041294837,\"registry_ci_step\":33,\"registry_ci_status\":\"COMPLETED_SUCCESS_EXACT_HEAD\",\"journal_comment\":7455843432,\"paths\":23,\"domains\":7,\"technical_paths\":4,\"residual_requirements\":36,\"semantic_equivalence\":false,\"runtime_admission\":false,\"old_merge\":false,\"old_execution\":false,\"candidate_ci_and_postmain_required\":true}")
    need(rec == expected, "exact observed evidence or scope")
    raw = REGISTRY.read_text(encoding="utf-8").encode("utf-8")
    # Git blob identity of the unchanged registry tested at the recorded HEAD.
    digest = hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest()
    need(digest == rec["registry_blob"], "registry blob")
    data = json.loads(raw)
    need(data["parent_main"] == rec["parent_main"] and data["parent_postmain"] == rec["parent_postmain"]
         and data["legacy_pr"] == 215 and len(data["paths"]) == 23 and len(data["handoff_domains"]) == 7
         and all(data[k] is False for k in ("old_merge", "old_execution", "semantic_equivalence", "runtime_admission", "requirement_acceptance")), "registry scope")
    residual = {i for r in data["paths"] + data["handoff_domains"] for i in r["open_requirements"]}
    need(len(residual) == 36 and not residual.intersection({"M32-007", "M32-050"}), "residual scope")
    prior = next(r for r in matrix["rows"] if r["id"] == "M32-050")
    need(prior["status"] == "CLOSED_SCOPED" and prior["m32_050_terminal_qualification"]["registry_sha256"]
         == data["pr35_qualified_registry"]["sha256"], "PR35 independent qualification")
    tokens = (MARK, rec["registry_ci_head"], f"#{rec['registry_ci_run']}", rec["registry_blob"], f"#{rec['journal_comment']}")
    entry = re.search(r"(?ms)^- \[x\] \*\*M32-007\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    need(entry is not None and all(t in entry.group(0) for t in tokens), "checklist evidence")
    need(all(t in row["evidence"] for t in tokens), "matrix evidence")
    p, step = row["proof_audit"], row["workflow_step_audit"]
    need(p["workflow_head_sha"] == rec["registry_ci_head"] and p["workflow_run_id"] == rec["registry_ci_run"]
         and p["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY" and p["operator_runtime_acceptance"] is False
         and p["individual_test_step_result"] is None and step["job_id"] == rec["registry_ci_job"]
         and step["step_number"] == 33 and step["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB"
         and step["Windows_operator_workflow_admission"] is False, "CI provenance")
    return rec

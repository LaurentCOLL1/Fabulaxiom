"""Source-only check of the dated GitHub audit; no network or operator admission."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "docs/qualification/M3_2_M32_101_POSTMAIN_COVERAGE_AUDIT_20261206.json"
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
MARK = "M32-101_POSTMAIN_COVERAGE_SCOPED"

def qualification_101(checklist, matrix=None):
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-101 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-101")
    record = row.get("m32_101_postmain_qualification")
    checked = "- [x] **M32-101**" in checklist
    opened = "- [ ] **M32-101**" in checklist
    need(checked != opened, "checkbox")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None, "premature proof")
        return None
    expected = json.loads("{\"scope\":\"M32-101_POSTMAIN_COVERAGE_SCOPED\",\"date\":\"2026-12-06\",\"audit_blob\":\"2c6c4bf754910b20f9b4e9c2e77341c88043f2ea\",\"first_pr\":37,\"last_pr\":479,\"merges\":438,\"success\":438,\"initial_failures\":3,\"journal_reconciliation\":7458421451,\"journal_final\":7458643924,\"postmain_sha\":\"905ea78af7b2003365741af7438646ac3cc1935c\",\"postmain_run\":47656471081,\"postmain_job\":146103931762,\"future_postmain_required\":true,\"runtime_admission\":false,\"contemporaneous_attestation_proven\":false,\"candidate_ci_and_postmain_required\":true}")
    need(row["status"] == "CLOSED_SCOPED" and record == expected, "exact observed evidence")
    raw = AUDIT.read_text(encoding="utf-8").encode("utf-8")
    need(hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest() == record["audit_blob"], "audit blob")
    audit = json.loads(raw)
    rows = audit["rows"]
    need(len(rows) == len({r["pr"] for r in rows}) == len({r["sha"] for r in rows}) == 438
         and rows[0]["pr"] == 37 and rows[-1]["pr"] == 479 and audit["source_main"] == record["postmain_sha"]
         and audit["counts"] == {"SUCCESS_OBSERVED":438} and audit["future_postmain_required"] is True
         and audit["requirement_acceptance"] is False, "population and scope")
    reconciled = set(audit["journal"]["reconciled_success_rows"])
    need(len(reconciled) == 64 and audit["journal"]["reconciliation_comment"] == record["journal_reconciliation"]
         and audit["journal"]["final_postmain_comment"] == record["journal_final"], "journal")
    for item in rows:
        need(item["status"] == "SUCCESS_OBSERVED" and any(r["event"] == "push" and r["status"] == "completed" and r["conclusion"] == "success" for r in item["runs"]), "missing terminal push")
        need(bool(item["journal_exact_sha_run_comments"]) or item["pr"] in reconciled, "missing journal reference")
    need(len(audit["retried_runs"]) == 3 and all(r["prior_attempts"][0]["conclusion"] == "failure" for r in audit["retried_runs"]), "failed attempts")
    tokens = (MARK, record["postmain_sha"], f"#{record['postmain_run']}", record["audit_blob"], f"#{record['journal_reconciliation']}", f"#{record['journal_final']}")
    entry = re.search(r"(?ms)^- \[x\] \*\*M32-101\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    need(entry is not None and all(t in entry.group(0) for t in tokens) and all(t in row["evidence"] for t in tokens), "cross-file proof")
    return record

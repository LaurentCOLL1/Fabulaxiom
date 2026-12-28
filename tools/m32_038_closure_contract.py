"""M32-038 — documentary choice only, without prospective execution."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def qualification_038(checklist, matrix=None):
    """Check the recorded policy decision only. No live authorization follows."""
    if matrix is None:
        path = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
        matrix = json.loads(path.read_text(encoding="utf-8"))
    item, = (r for r in matrix["rows"] if r["id"] == "M32-038")
    row = checklist.partition("- [x] **M32-038**")[2].partition("\n- [")[0]
    if not row:
        if (item["status"] != "OPEN_NOT_ACCEPTED" or item["evidence"] != "NONE_ACCEPTED"
                or "policy_decision_qualification" in item):
            raise ValueError("STOP M32-038 decision without checked criterion")
        return None
    proof = {'scope': 'PROSPECTIVE_POLICY_DECISION_ONLY',
     'report': 'docs/qualification/M3_2_M32_038_PROSPECTIVE_POLICY_DECISION_20261228.md',
     'sha256': '6b192960c287c41edc2ee68d0a896f89bff2db4574806f186b7143b89fe3f5e3',
     'decision': 'APPROVED_POLICY_ONLY',
     'status': 'QUALIFIED_SCOPED',
     'prospective': 'NOT_STARTED',
     'historical': 'PENDING_EXTERNAL_ATTESTATION(21/3/2)',
     'policy_prs': [39, 37, 41],
     'runs': [38799012304, 38806464803, 38806963562, 38807800706, 38818174164, 38818932508],
     'owner_record': 6202167296,
     'coordination': 6202332112,
     'windows_authorized': False,
     'independent_review': False,
     'risk_signed': False,
     'writer_admission': False,
     'runtime_admission': False,
     'date': '2026-12-28',
     'workflow_date': '2026-10-15',
     'workflow_event': 'push',
     'sha': 'bf9a423639ed35231928c3ec7631d348ee151fea',
     'run': 38818932508,
     'job': 116710453494,
     'step': 2,
     'step_name': 'Checkout'}
    proof["qualification"] = {
        "head": "f84d517cb054299b26e01061bfef36063c6b2e84",
        "run": 52361873749,
        "job": 161955631419,
        "postmain": {
            "sha": "7ea6ccb643357d99f43a1691e40a7d066c267bae",
            "run": 52366917453,
            "job": 161972841021,
            "status": "COMPLETED_SUCCESS_EXACT_MAIN",
            "journal": 8162114658,
        },
        "steps": [31, 32, 33, 35, 41, 44, 55, 70, 75, 85],
        "tree": "8408557a6e368773341a083fdd028d680d9a4c76",
    }
    source = proof["qualification"]
    post = source["postmain"]
    terminal = (proof["status"], source["head"], f"#{source['run']}",
                post["sha"], f"#{post['run']}", f"#{post['journal']}")
    report = ROOT / proof["report"]
    raw = report.read_text(encoding="utf-8").encode("utf-8")
    fields = terminal + (proof["scope"], report.name, str(proof["owner_record"]), str(proof["coordination"]),
              proof["decision"], proof["historical"], "Prospective NOT_STARTED", "aucune signature G5",
              "7470731669189d4b29cbcceb83bc646dac70e58b", "tentative 1 completed/SUCCESS",
              *(f"#{run}" for run in proof["runs"]))
    if hashlib.sha256(raw).hexdigest() != proof["sha256"] or not all(t in row for t in fields):
        raise ValueError("STOP M32-038 documentary proof drift")
    for filename, expected in (
        ("M3_2_PROSPECTIVE_TRUST_BASELINE_DECISION.md", "e0db478e50384e17caf25ff4106315868dfb45c1"),
        ("M3_2_SOLO_OPERATOR_COMPENSATING_CONTROLS.md", "b97045bf9b144b1dd1946ad373ded5350bfb2ca0"),
    ):
        data = (report.parent / filename).read_text(encoding="utf-8").encode("utf-8")
        if hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() != expected:
            raise ValueError("STOP M32-038 governance document changed")
    # The checkout identifies the policy revision. Only the recorded decision is in scope.
    audit = item["proof_audit"]
    stage = item["workflow_step_audit"]
    markers = terminal + (proof["scope"], proof["decision"], proof["historical"], "Prospective NOT_STARTED",
               "#36/6194062563", "#39/6202167296", "#38/6202332112", proof["sha"],
               f"RUN=#{proof['run']}", f"JOB=#{proof['job']}", "STEP=2 Checkout")
    if (item.get("policy_decision_qualification") != proof
            or item["status"] != "CLOSED_SCOPED"
            or item["gate"] != "REQUIRES_INDEPENDENT_R1_G2_PROOFS"
            or item["track"] != "HISTORICAL_ATTESTATION"
            or item["verification_target"] != proof["report"]
            or not all(token in item["evidence"] for token in markers)
            or audit["execution_scope"] != proof["scope"]
            or audit["individual_test_step_result"] is not None
            or audit["operator_runtime_acceptance"] is not False
            or stage["Windows_operator_workflow_admission"] is not False
            or (stage["job_id"], stage["step_number"], stage["step_name"])
            != (proof["job"], proof["step"], proof["step_name"])):
        raise ValueError("STOP M32-038 policy decision scope or provenance drift")
    return proof

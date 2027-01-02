"""M32-041 covers a documented refusal only. No local permissions follow."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def qualification_041(checklist, matrix=None):
    if matrix is None:
        path = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
        matrix = json.loads(path.read_text(encoding="utf-8"))
    item, = (r for r in matrix["rows"] if r["id"] == "M32-041")
    row = checklist.partition("- [x] **M32-041**")[2].partition("\n- [")[0]
    if not row:
        if (item["status"] != "OPEN_NOT_ACCEPTED" or item["evidence"] != "NONE_ACCEPTED"
                or "g2d_review" in item):
            raise ValueError("STOP G2-D review without checklist decision")
        return None
    proof = {'date': '2027-01-02',
     'workflow_date': '2027-01-02',
     'workflow_event': 'push',
     'sha': '7d34a5cc04611d47f73f4389ff56161c43cda4f3',
     'run': 53287512218,
     'job': 165024223297,
     'step': 80,
     'step_name': 'M3.2 G3 source strategy refusal-only policy tests',
     'attempt': 1,
     'scope': 'G2D_DOCUMENTARY_REFUSAL_ONLY',
     'decision': 'BLOCKED_BEFORE_OPEN',
     'g2b': 'NOT_ACCEPTED',
     'g2c': 'NOT_AUTHORIZED',
     'g2d': 'NOT_AUTHORIZED',
     'g3': 'STOP_UNAVAILABLE',
     'writer_absence': 'NOT_PROVEN',
     'live_acl': 'NOT_ASSESSED',
     'live_sidecars': 'NOT_ASSESSED',
     'destination': 'NOT_RESERVED',
     'windows_authorized': False,
     'source_opened': False,
     'backup_created': False,
     'independent_review': False,
     'runtime_admission': False,
     'writer_admission': False,
     'operator_acceptance': False,
     'reviewed_sources': {'docs/qualification/M3_2_G2_WINDOWS_SOURCE_IDENTITY_PREFLIGHT_PLAN.md': 'b03f0c6871b1e2a889b6d24f1d455fc8dc4d39c7',
                          'tools/m3_2_g3_source_strategy_policy.py': '73af3fcfb9891b47bb2e6482fcfc2435febb9a9c',
                          'tools/test_m3_2_g3_source_strategy_policy.py': '045e8c82355956b184958f04e8240ee1fb7c168b',
                          'src-tauri/src/database.rs': 'c4f93f15fd10b2d95431bda2e80037ebc8ced063',
                          'src-tauri/src/backup.rs': '9206b5fa574875ad6d5684d2783e237ff02bcba3',
                          'tools/m3_1_v6_audit.py': '65b13ba194efcc5fafaedaa1e035fef4ba2cb9f0',
                          'tools/m3_1_v6_backup.py': 'd0037c045f169ba50ba0a6b2882836eac5f50411'},
     'cases': {'test_cold_requires_quiescence': '2027-01-02T11:08:11.4770306Z',
               'test_unresolved_journal_is_veto': '2027-01-02T11:08:11.4791293Z',
               'test_private_destination_plan_required': '2027-01-02T11:08:11.4787787Z',
               'test_destination_collision_plan_veto': '2027-01-02T11:08:11.4775208Z',
               'test_auto_migration_is_veto': '2027-01-02T11:08:11.4762478Z',
               'test_mode_ro_not_safe_proof_even_all_true': '2027-01-02T11:08:11.4781294Z',
               'test_raw_live_copy_always_veto_even_all_true': '2027-01-02T11:08:11.4788760Z',
               'test_missing_app_owner_never_offers_review': '2027-01-02T11:08:11.4780322Z',
               'test_all_true_is_only_design_review_never_real_g3': '2027-01-02T11:08:11.4760967Z'},
     'issue38': 8309257675,
     'report': 'docs/qualification/M3_2_M32_041_G2D_REFUSAL_20270102.md',
     'sha256': '2295545648a077ca2a90f6802026504d1a8981a3c611b70b240010f77d5056f3'}
    proof["qualification"] = {'head': {'sha': 'ddaad2b7888f7a84f40a49ce5b5443e9052958fa',
              'run': 53312711769,
              'job': 165103284137,
              'event': 'pull_request',
              'attempt': 1,
              'conclusion': 'success',
              'tree': '6116affceea1b119da8cab37e3cac6a53142e68c',
              'scope_checks': True,
              'step_80_utc': {'test_cold_requires_quiescence': '2027-01-02T14:58:39.4364016Z',
                              'test_unresolved_journal_is_veto': '2027-01-02T14:58:39.4400191Z',
                              'test_private_destination_plan_required': '2027-01-02T14:58:39.4392547Z',
                              'test_destination_collision_plan_veto': '2027-01-02T14:58:39.4369890Z',
                              'test_auto_migration_is_veto': '2027-01-02T14:58:39.4352157Z',
                              'test_mode_ro_not_safe_proof_even_all_true': '2027-01-02T14:58:39.4380592Z',
                              'test_raw_live_copy_always_veto_even_all_true': '2027-01-02T14:58:39.4394691Z',
                              'test_missing_app_owner_never_offers_review': '2027-01-02T14:58:39.4378492Z',
                              'test_all_true_is_only_design_review_never_real_g3': '2027-01-02T14:58:39.4350135Z'}},
     'postmain': {'sha': '8f39097b4326cb3827adacee7ea8ac0ce2317aac',
                  'run': 53314614101,
                  'job': 165109233119,
                  'event': 'push',
                  'attempt': 1,
                  'conclusion': 'success',
                  'tree': '6116affceea1b119da8cab37e3cac6a53142e68c',
                  'scope_checks': True,
                  'step_80_utc': {'test_cold_requires_quiescence': '2027-01-02T15:17:11.7527262Z',
                                  'test_unresolved_journal_is_veto': '2027-01-02T15:17:11.7557671Z',
                                  'test_private_destination_plan_required': '2027-01-02T15:17:11.7551913Z',
                                  'test_destination_collision_plan_veto': '2027-01-02T15:17:11.7532434Z',
                                  'test_auto_migration_is_veto': '2027-01-02T15:17:11.7511860Z',
                                  'test_mode_ro_not_safe_proof_even_all_true': '2027-01-02T15:17:11.7540160Z',
                                  'test_raw_live_copy_always_veto_even_all_true': '2027-01-02T15:17:11.7553732Z',
                                  'test_missing_app_owner_never_offers_review': '2027-01-02T15:17:11.7538812Z',
                                  'test_all_true_is_only_design_review_never_real_g3': '2027-01-02T15:17:11.7508435Z'}},
     'journal': 8310016346}
    post = proof["qualification"]["postmain"]
    head = proof["qualification"]["head"]
    terminal = ("QUALIFIED_SCOPED", "#600", head["sha"], post["sha"],
                str(head["run"]), str(post["run"]), str(proof["qualification"]["journal"]))
    if not all(token in item["evidence"] and token in row for token in terminal):
        raise ValueError("STOP M32-041 missing terminal proof")
    report = ROOT / proof["report"]
    raw = report.read_text(encoding="utf-8")
    fields = (proof["scope"], proof["decision"], proof["date"], proof["sha"], report.name,
              str(proof["issue38"]), str(proof["run"]), str(proof["job"]), "étape 80",
              "G2B NOT_ACCEPTED", "G2C NOT_AUTHORIZED", "G2D NOT_AUTHORIZED",
              "G3 STOP_UNAVAILABLE", "NOT_ASSESSED", "NOT_RESERVED", "NOT_PROVEN")
    if (hashlib.sha256(raw.encode()).hexdigest() != proof["sha256"]
            or not all(token in row for token in fields)
            or not all(case in raw for case in proof["cases"])):
        raise ValueError("STOP M32-041 decision or evidence drift")
    audit = item["proof_audit"]
    stage = item["workflow_step_audit"]
    if (item.get("g2d_review") != proof
            or item["status"] != "CLOSED_SCOPED"
            or item["gate"] != "REQUIRES_INDEPENDENT_R1_G2_PROOFS"
            or item["track"] != "G2_TO_G6"
            or item["verification_target"] != proof["report"]
            or item["next_proof"] != "Absence d'écrivain, WAL/SHM/hot journal et opérations pouvant écrire examinés ; refuser si source non stable."
            or not all(token in item["evidence"] for token in
                       (proof["scope"], proof["decision"], proof["sha"], "G2D NOT_AUTHORIZED",
                        f"RUN=#{proof['run']}", f"JOB=#{proof['job']}", "STEP=80"))
            or audit["execution_scope"] != proof["scope"]
            or audit["individual_test_step_result"] is not None
            or audit["operator_runtime_acceptance"] is not False
            or stage["Windows_operator_workflow_admission"] is not False
            or (stage["job_id"], stage["step_number"], stage["step_name"])
            != (proof["job"], proof["step"], proof["step_name"])):
        raise ValueError("STOP M32-041 review expanded beyond refusal")
    return proof

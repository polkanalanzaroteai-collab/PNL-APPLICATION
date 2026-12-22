import hashlib
import json
import os
import tempfile
import unittest
from unittest.mock import patch
import pnl_grok_audit as a

SHA = "a" * 40
TASK = "PNL-APP-003"
PROOF_PATH = "logs/PNL-APP-003-proof.json"
ENV = {"TASK_ID": TASK, "TARGET_SHA": SHA, "PR_NUMBER": "3", "PROOF_PATH": PROOF_PATH}
BINDING = {"TASK_ID": TASK, "STEP_ID": "E0.1", "revision": 2, "source_commit": "b"*40,
           "decision": "PASS", "proof_sha256": "c"*64}
EVIDENCE = {"TASK_ID": TASK, "SHA": SHA, "PR": 3, "canonical_sha": SHA,
            "proof_path": PROOF_PATH, "proof_binding": BINDING,
            "required_evidence": ["proof:0", "artifacts:0"],
            "items": {"file:0": {"patch": "+test"}, "proof:0": {}, "artifacts:0": {}}, "omitted": []}

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = os.getcwd()
        os.chdir(self.tmp.name)

    def tearDown(self):
        os.chdir(self.old)
        self.tmp.cleanup()

    def response(self, **overrides):
        report = {"TASK_ID": TASK, "SHA": SHA, "FINDINGS": [], "EVIDENCE": ["file:0", "proof:0", "artifacts:0"],
                  "STATUS": "NO_ISSUE_FOUND", "NEXT": "Independent QA"}
        report.update(overrides)
        return {"status": "completed", "usage": {"cost_in_usd_ticks": 120000,
                "input_tokens": 50, "output_tokens": 20},
                "output": [{"type": "message", "content": [{"type": "output_text",
                           "text": json.dumps(report)}]}]}

    def test_bind_proof_exact_sha_and_artifact(self):
        main = "d"*40
        source = "b"*40
        artifact = b"reviewed result"
        assignment = {TASK: {"rev": 2, "STEP_ID": "E0.1", "owner": "Work", "source_commit": source}}
        proof = {"TASK_ID": TASK, "STEP_ID": "E0.1", "revision": 2, "author": "Work",
                 "source_commit": source, "status": "PASS", "actual": "candidate result",
                 "artifacts": {"QUALITY.md": hashlib.sha256(artifact).hexdigest()}}
        raw = json.dumps(proof).encode()
        files = {(main, "tasks.json"): json.dumps(assignment).encode(),
                 (SHA, PROOF_PATH): raw, (SHA, "QUALITY.md"): artifact}
        with patch.object(a, "proof_bytes", side_effect=lambda sha,path: files[(sha,path)]), \
             patch.object(a, "gh", return_value={"status": "ahead"}):
            binding, manifest, verified = a.bind_proof(TASK,SHA,main,{"STEP_ID":"E0.1"},PROOF_PATH)
            self.assertEqual(binding["proof_sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(binding["source_commit"], source)
            self.assertEqual(verified["QUALITY.md"]["content"], artifact.decode())
            files[(SHA,"QUALITY.md")] = b"changed"
            with self.assertRaises(a.Blocked):
                a.bind_proof(TASK,SHA,main,{"STEP_ID":"E0.1"},PROOF_PATH)

    def test_plan_covers_bound_logs_not_unrelated_or_deleted_files(self):
        main = "d"*40
        artifact_path = "logs/PNL-APP-003-result.txt"
        artifact = b"reviewed result"
        assignment = {TASK: {"rev": 2, "STEP_ID": "E0.1", "owner": "Work", "source_commit": "b"*40}}
        proof = {"TASK_ID": TASK, "STEP_ID": "E0.1", "revision": 2, "author": "Work",
                 "source_commit": "b"*40, "status": "PASS", "actual": "candidate result",
                 "artifacts": {artifact_path: hashlib.sha256(artifact).hexdigest()}}
        raw = json.dumps(proof).encode()
        contents = {(main, "tasks.json"): json.dumps(assignment).encode(),
                    (SHA, PROOF_PATH): raw, (SHA, artifact_path): artifact}
        state = f"TASK_ID: {TASK}\nSTEP_ID: E0.1\nPHASE: E0\nSTATUS: BLOCKED\nNEXT: review"
        files = [{"filename": name, "status": "added", "additions": 1, "deletions": 0}
                 for name in (PROOF_PATH, artifact_path)]
        files.append({"filename": "QUALITY.md", "status": "modified",
                      "patch": "+test", "additions": 1, "deletions": 0})
        pr = {"head": {"sha": SHA, "repo": {"full_name": a.REPO}}, "base": {"ref": "main"},
              "state": "open", "user": {"login": "Work"}, "changed_files": len(files)}
        def github(path):
            if path == "/commits/main": return {"sha": main}
            if path == "/pulls/3": return pr
            if path == "/pulls/3/files?per_page=100": return files
            if path == "/pulls/3/reviews?per_page=100": return []
            if path == f"/commits/{SHA}/check-runs?per_page=100": return {"check_runs": [], "total_count": 0}
            if path == f"/compare/{'b'*40}...{SHA}": return {"status": "ahead"}
            self.fail(path)
        env = {**ENV, "MODE": "audit", "CONFIRM_PAID": "true", "PAID_ENABLED": "true",
               "PREPAID_ONLY_VERIFIED": "true", "GITHUB_RUN_ID": "42", "GITHUB_OUTPUT": "output"}
        with patch.object(a, "proof_bytes", side_effect=lambda sha,path: contents[(sha,path)]), \
             patch.object(a, "raw_file", return_value=state), patch.object(a, "gh", side_effect=github), \
             patch.object(a, "ensure_unused"), patch.object(a, "request") as req:
            a.plan(env)
            planned = json.loads(a.PLAN.read_text())
            self.assertEqual(planned["omitted"], [])
            self.assertEqual(planned["items"]["artifacts:0"][artifact_path]["content"], artifact.decode())
            files[1]["status"] = "modified"
            files[1]["deletions"] = 1
            with self.assertRaises(a.Blocked):
                a.plan(env)
            files[1].update(status="added", deletions=0)
            files.append({"filename": "logs/unrelated.txt", "status": "added", "additions": 1, "deletions": 0})
            pr["changed_files"] = len(files)
            with self.assertRaises(a.Blocked):
                a.plan(env)
            req.assert_not_called()

    def test_immutable_slice_dry_run_and_digest(self):
        main = "d"*40
        raw = b"first\nreview me\nlast\n"
        blob = hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        sid = "B3-SOLO-TRUST"
        env = {**ENV,"MODE":"dry_run","TASK_ID":"PNL-APP-003","TARGET_SHA":a.SLICE_TARGET,
               "SLICE_ID":sid,"PROOF_PATH":""}
        pr = {"merged":True,"merge_commit_sha":a.SLICE_TARGET,
              "head":{"sha":a.SLICE_HEAD,"repo":{"full_name":a.REPO}},
              "base":{"ref":"main","repo":{"full_name":a.REPO}}}
        ci = {"id":a.SLICE_CI,"workflow_id":461180132,"path":a.SLICE_CI_PATH,"head_sha":a.SLICE_HEAD,
              "head_repository":{"full_name":a.REPO},"event":"pull_request",
              "run_attempt":1,"status":"completed","conclusion":"success"}
        meta = {"type":"file","encoding":"base64","sha":blob,"size":len(raw),
                "content":a.base64.b64encode(raw).decode()}
        def github(path):
            if path=="/commits/main": return {"sha":main}
            if path=="/pulls/3": return pr
            if path.startswith("/compare/"): return {"status":"ahead"}
            if path=="/actions/runs/"+str(a.SLICE_CI): return ci
            if path.startswith("/contents/"): return meta
            self.fail(path)
        with patch.object(a,"SLICES",{sid:(("state.py",2,2,blob),)}), \
             patch.object(a,"SLICE_CI_BLOB",blob), patch.object(a,"gh",side_effect=github), \
             patch.object(a,"request") as req:
            a.plan(env)
            report=json.loads(a.REPORT.read_text())
            self.assertEqual(report["mode"],"slice_dry_run")
            self.assertEqual(report["ranges"]["slice:0"]["sha256"],hashlib.sha256(b"review me\n").hexdigest())
            self.assertEqual(report["inference_calls"],0)
            meta["content"]=a.base64.b64encode(b"x"*len(raw)).decode()
            with self.assertRaises(a.Blocked): a.plan(env)
            req.assert_not_called()

    def test_slice_paid_gate_and_distinct_daily_slots(self):
        first,second="B3-SOLO-TRUST","B3-SOLO-ARTIFACT"
        flags={"CONFIRM_PAID":"true","PREPAID_ONLY_VERIFIED":"false","PAID_ENABLED":"false"}
        with self.assertRaises(a.Blocked): a.paid_gate_slice(flags,first,a.B3_BUDGET_DAY)
        flags.update(B3_SLICE_PAID_ENABLED="true",B3_OWNER_BALANCE_OBSERVATION=a.B3_OWNER_OBSERVATION)
        a.paid_gate_slice(flags,first,a.B3_BUDGET_DAY)
        with self.assertRaises(a.Blocked): a.paid_gate_slice(flags,first,"2026-12-23")
        with self.assertRaises(a.Blocked): a.paid_gate_slice({**flags,"PAID_ENABLED":"true"},first,a.B3_BUDGET_DAY)
        with self.assertRaises(a.Blocked): a.paid_gate(flags)
        args=("PNL-APP-003",a.SLICE_TARGET,3,a.B3_BUDGET_DAY)
        generic,_=a.reservation_names(*args)
        daily_a,dedup_a=a.reservation_names(*args,first)
        daily_b,dedup_b=a.reservation_names(*args,second)
        self.assertEqual(len({generic,daily_a,daily_b}),3)
        self.assertNotEqual(dedup_a,dedup_b)
        with patch.object(a,"ensure_unused") as unused, patch.object(a,"gh",return_value={"total_count":0}):
            a.reserve_daily(*args,"")
            self.assertIn(daily_a,[x.args[0] for x in unused.call_args_list])
            self.assertIn(daily_b,[x.args[0] for x in unused.call_args_list])
            with self.assertRaises(a.Blocked): a.reserve_daily(*args,second)
        # Unrelated or old workflow success is not a first paid cost check.
        workflow_sha="9"*40
        previous={"name":dedup_a,"workflow_run":{"id":21}}
        run={"id":21,"workflow_id":461170778,"path":".github/workflows/pnl-grok-auditor.yml",
             "event":"workflow_dispatch","head_branch":"main","head_repository":{"full_name":a.REPO},
             "head_sha":"8"*40,"run_attempt":1,"status":"completed","conclusion":"success"}
        report={"name":"pnl-grok-report-21-1","expired":False,"digest":"sha256:"+"a"*64,
                "workflow_run":{"id":21,"head_sha":workflow_sha}}
        def gh(path):
            if path.startswith("/actions/artifacts?"): return {"total_count":1,"artifacts":[previous]}
            if path=="/actions/runs/21": return run
            if path=="/actions/runs/21/artifacts?per_page=100": return {"artifacts":[report]}
            self.fail(path)
        with patch.object(a,"ensure_unused"), patch.object(a,"gh",side_effect=gh), \
             patch.dict(os.environ,{"GITHUB_SHA":workflow_sha}):
            with self.assertRaises(a.Blocked): a.reserve_daily(*args,second)
            run["head_sha"]=workflow_sha
            report["workflow_run"]["id"]=22
            with self.assertRaises(a.Blocked): a.reserve_daily(*args,second)
            report["workflow_run"]["id"]=21
            self.assertEqual(a.reserve_daily(*args,second),(daily_b,dedup_b))

    def test_paid_default_closed(self):
        with patch.object(a, "request") as req:
            with self.assertRaises(a.Blocked):
                a.audit(ENV)
            req.assert_not_called()

    def test_requires_all_three_flags(self):
        flags = {"CONFIRM_PAID": "true", "PAID_ENABLED": "true", "PREPAID_ONLY_VERIFIED": "true"}
        a.paid_gate(flags)
        for k in flags:
            with self.assertRaises(a.Blocked):
                a.paid_gate({**flags, k: "false"})

    def test_auth_metadata_only(self):
        with patch.dict(os.environ, {"XAI_API_KEY": "fake-secret"}), \
             patch.object(a, "request", return_value={"data": [{"id": a.MODEL}]}) as req:
            a.auth()
            req.assert_called_once_with("https://api.x.ai/v1/models", "fake-secret")
            self.assertEqual(json.loads(a.REPORT.read_text())["inference_calls"], 0)
            self.assertNotIn("fake-secret", a.REPORT.read_text())

    def test_auth_wrong_model(self):
        with patch.dict(os.environ, {"XAI_API_KEY": "fake"}), \
             patch.object(a, "request", return_value={"data": []}):
            with self.assertRaises(a.Blocked):
                a.auth()

    def test_identity(self):
        self.assertEqual(a.identity(ENV), (TASK, SHA, 3))
        for k, v in [("TARGET_SHA", "main"), ("PR_NUMBER", "3;curl"), ("TASK_ID", "bad")]:
            with self.assertRaises(a.Blocked):
                a.identity({**ENV, k: v})

    def test_moving_pr(self):
        pr = {"head": {"sha": "b"*40, "repo": {"full_name": a.REPO}},
              "base": {"ref": "main"}, "state": "open"}
        with self.assertRaises(a.Blocked):
            a.check_pr(pr, SHA)

    def test_dedup(self):
        names = a.reservation_names(TASK, SHA, 3, "2026-12-20")
        self.assertEqual(names[0], a.reservation_names(TASK, "b"*40, 4, "2026-12-20")[0])
        self.assertEqual(names[1], a.reservation_names(TASK, SHA, 3, "2026-12-21")[1])
        with patch.object(a, "gh", return_value={"total_count": 1}):
            with self.assertRaises(a.Blocked):
                a.ensure_unused(names[1])

    def test_payload(self):
        p = a.payload_for(EVIDENCE)
        self.assertEqual(p["max_output_tokens"], 1200)
        self.assertEqual(p["tools"], [])
        self.assertFalse(p["store"])
        self.assertEqual(p["reasoning"]["effort"], "low")
        self.assertLess(a.size(EVIDENCE), a.MAX_BODY)

    def test_response_valid(self):
        result, usage = a.parse_response(self.response(), EVIDENCE)
        self.assertEqual(result["STATUS"], "NO_ISSUE_FOUND")
        self.assertEqual(usage["cost_usd"], 0.000012)

    def test_response_identity_evidence_and_pass_rejected(self):
        for overrides in [{"SHA": "b"*40}, {"EVIDENCE": ["invented"]}, {"STATUS": "PASS"}]:
            with self.assertRaises(a.Blocked):
                a.parse_response(self.response(**overrides), EVIDENCE)

    def test_partial_scope_blocks_clear_report(self):
        result, _ = a.parse_response(self.response(), {**EVIDENCE, "omitted": ["file:1"]})
        self.assertEqual(result["STATUS"], "BLOCKED")

    def test_over_budget_preserves_cost(self):
        response = self.response()
        response["usage"]["cost_in_usd_ticks"] = a.COST_ALERT_TICKS + 1
        with self.assertRaises(a.Blocked):
            a.parse_response(response, EVIDENCE)
        self.assertGreater(json.loads(a.REPORT.read_text())["cost_usd"], 0.03)

    def test_dry_run_never_calls_model(self):
        with patch.object(a, "collect", return_value=EVIDENCE), patch.object(a, "request") as req:
            a.plan({**ENV, "MODE": "dry_run"})
            req.assert_not_called()
            self.assertEqual(json.loads(a.REPORT.read_text())["STATUS"], "EVIDENCE_COLLECTED")

    def test_full_mock_request_response(self):
        flags = {"CONFIRM_PAID": "true", "PAID_ENABLED": "true", "PREPAID_ONLY_VERIFIED": "true",
                 "XAI_API_KEY": "fake", "GITHUB_RUN_ID": "42", "GITHUB_RUN_ATTEMPT": "1"}
        a.PLAN.write_text(json.dumps(EVIDENCE))
        a.Path("grok-reservation.json").write_text(json.dumps({"run_id": "42", "SHA": SHA}))
        pr = {"head": {"sha": SHA, "repo": {"full_name": a.REPO}},
              "base": {"ref": "main"}, "state": "open"}
        with patch.object(a, "gh", side_effect=lambda path: {"sha": SHA} if path == "/commits/main" else pr), \
             patch.object(a, "request", return_value=self.response()) as req:
            a.audit({**ENV, **flags})
            req.assert_called_once()
            self.assertEqual(req.call_args.args[0], "https://api.x.ai/v1/responses")
            self.assertEqual(json.loads(a.REPORT.read_text())["SHA"], SHA)
            self.assertEqual(json.loads(a.REPORT.read_text())["proof_binding"], BINDING)
            with self.assertRaises(a.Blocked):
                a.audit({**ENV, **flags, "GITHUB_RUN_ATTEMPT": "2"})
            req.assert_called_once()

if __name__ == "__main__":
    unittest.main()

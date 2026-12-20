"""Read-only trial verifier. Run from an independently trusted checkout."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

REPO = "polkanalanzaroteai-collab/PNL-APPLICATION"
REPO_ID = 1500592046
OWNER_ID = 338784376
WORKFLOW = ".github/workflows/b3-owner.yml"
HEAD = "040426dec633e1c469b71ca36d0e3939d94e9015"
B3_CI_RUN = 50670580034


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      allow_nan=False, separators=(",", ":")).encode()


def binding_digest(proof, review):
    # The caller authenticates the proof and model review before supplying them.
    # This digest links those bytes to a trial. It cannot grant an approval.
    if review["TASK_ID"] != "PNL-APP-003" or review["STEP_ID"] != "E0.1":
        raise ValueError("review task or step mismatch")
    if type(review["pr"]) is not int or review["pr"] != 6 or review["head_sha"] != HEAD:
        raise ValueError("review candidate mismatch")
    if type(review["run_id"]) is not int or review["run_id"] != B3_CI_RUN:
        raise ValueError("review must cover this candidate's B3 verification run")
    if (review["decision"] != "ACCEPT" or
            any(not isinstance(review[k], str) or not review[k].strip()
                for k in ("model", "findings"))):
        raise ValueError("missing model review decision or findings")
    proof_hash = hashlib.sha256(proof).hexdigest()
    if review["proof_sha256"] != proof_hash:
        raise ValueError("review refers to a different proof")
    record = dict(decision="DRY_RUN_ONLY", TASK_ID="PNL-APP-003", STEP_ID="E0.1/B3",
                  repo=REPO, pr=6, head_sha=HEAD, proof_sha256=proof_hash,
                  review_sha256=hashlib.sha256(canonical(review)).hexdigest())
    return hashlib.sha256(canonical(record)).hexdigest()


def read_github(path):
    raw = subprocess.check_output(["gh", "api", "--hostname", "github.com",
                                   "--method", "GET", f"repos/{REPO}/{path}"])
    return json.loads(raw)


def verify_run(run_id, workflow_sha, digest):
    if not re.fullmatch(r"[1-9][0-9]*", run_id) or not re.fullmatch(r"[0-9a-f]{40}", workflow_sha):
        raise ValueError("invalid run ID or workflow revision")
    workflow = read_github("actions/workflows/b3-owner.yml")
    run = read_github(f"actions/runs/{run_id}")
    expected = dict(id=int(run_id), workflow_id=workflow["id"], path=WORKFLOW,
                    event="workflow_dispatch", head_branch="main", head_sha=workflow_sha,
                    status="completed", conclusion="success", run_attempt=1,
                    display_title=f"B3 DRY_RUN_ONLY {digest}")
    if workflow["path"] != WORKFLOW or any(run[key] != v for key, v in expected.items()):
        raise ValueError("workflow run mismatch")
    if any(run[key]["id"] != REPO_ID for key in ("repository", "head_repository")):
        raise ValueError("repository mismatch")
    if any(run[key]["id"] != OWNER_ID for key in ("actor", "triggering_actor")):
        raise ValueError("owner mismatch")
    pr = read_github("pulls/6")
    if (pr["number"] != 6 or pr["state"] != "open" or pr["head"]["sha"] != HEAD
            or pr["base"]["ref"] != "main"
            or any(pr[key]["repo"]["id"] != REPO_ID for key in ("base", "head"))):
        raise ValueError("current PR mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proof", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("--run-id")
    parser.add_argument("--workflow-sha", help="independently reviewed main revision")
    args = parser.parse_args()
    if (args.run_id is None) != (args.workflow_sha is None):
        parser.error("--run-id and --workflow-sha must be supplied together")
    digest = binding_digest(args.proof.read_bytes(), json.loads(args.review.read_bytes()))
    if args.run_id is None:
        print(digest)
    else:
        verify_run(args.run_id, args.workflow_sha, digest)
        print(f"Matched DRY_RUN_ONLY owner dispatch {args.run_id}")


if __name__ == "__main__":
    main()

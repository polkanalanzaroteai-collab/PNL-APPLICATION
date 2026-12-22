import base64, copy, hashlib, json, os, re, subprocess, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import state

REPO="polkanalanzaroteai-collab/PNL-APPLICATION"
TASK="PNL-APP-003"
PROOF="logs/PNL-APP-003-terminal-proof-rev4.json"
PROOF_SHA="04ab5f0e236d9e5312c361f02fa27f59f467e05c135b8be3941c9c92ac872ef7"
REVIEW="logs/PNL-APP-003-terminal-review-rev4.json"
PR=19
HEAD="284f2b47d258d3c9ae266cf5852f430beba08427"
CI=51070514250
CI_BLOB="0022f72ab6f81dc8ae2d11fe40504f9a0b1c35f5"
REPORT_SHA="f4a952c99272ee22ba8877e45ab64dff1b6439d41ea3d34591d11d816d1745f8"
NEXT="E1: selektywne wznowienie w odrębnej sesji po potwierdzonym kanonicznym odbiorze E0; bez budowy przed bramkami."
def need(ok,reason):
    if not ok: raise SystemExit("BLOCKED: "+reason)
def digest(raw): return hashlib.sha256(raw).hexdigest()
def save(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
source=os.environ["PINNED_SOURCE"]
mode=os.environ["MODE"]
event=os.environ.get("GITHUB_EVENT_NAME")
need(os.environ.get("GITHUB_REPOSITORY")==REPO and os.environ.get("GITHUB_RUN_ATTEMPT")=="1",
     "exact repository first attempt required")
need(re.fullmatch(r"[a-f0-9]{40}",source) and
     source==subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
     "exact trusted source checkout required")
if event=="workflow_dispatch":
    need(os.environ.get("GITHUB_REF")=="refs/heads/main" and source==os.environ["GITHUB_SHA"]
         and mode in ("stage","validate_candidate"),"manual main dispatch required")
elif event=="pull_request":
    ev=json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())["pull_request"]
    need(mode in ("preflight","validate_candidate") and ev["base"]["ref"]=="main" and ev["base"]["sha"]==source
         and ev["head"]["repo"]["full_name"]==REPO and ev["base"]["repo"]["full_name"]==REPO
         and ev["head"]["sha"]==os.environ.get("CANDIDATE_SHA")
         and str(ev["number"])==os.environ.get("CANDIDATE_PR"),"terminal CI event mismatch")
else:
    raise SystemExit("BLOCKED: unsupported event")
current=state.github_get("branches/main")
need(current.get("protected") is True and current.get("commit",{}).get("sha")==source,
     "protected main moved or unavailable")

def read_candidate(path,head):
    item=state.github_get("contents/"+path+"?ref="+head)
    need(item.get("type")=="file" and item.get("encoding")=="base64" and
         type(item.get("size")) is int and 0<item["size"]<=131072,"candidate file unavailable")
    raw=base64.b64decode(item["content"].replace("\n",""),validate=True)
    need(len(raw)==item["size"] and item.get("sha")==hashlib.sha1(
         b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),"candidate file digest mismatch")
    return raw

def candidate_data():
    number=os.environ.get("CANDIDATE_PR","")
    head=os.environ.get("CANDIDATE_SHA","")
    need(re.fullmatch(r"[1-9][0-9]{0,8}",number) and re.fullmatch(r"[a-f0-9]{40}",head),
         "exact data-only candidate required")
    info=state.github_get("pulls/"+number)
    need(info.get("state")=="open" and info["head"]["sha"]==head
         and info["head"]["repo"]["full_name"]==REPO and info["base"]["repo"]["full_name"]==REPO
         and info["base"]["ref"]=="main" and info["base"]["sha"]==source,"candidate PR mismatch")
    files=state.github_get("pulls/"+number+"/files?per_page=100")
    allowed={"tasks.json",REVIEW,"PROJECT_STATE.md","NEXT_TASK.md","SESSION_CHECKPOINT.md"}
    need(isinstance(files,list) and len(files)==info["changed_files"] and len(files)<=len(allowed)
         and {"tasks.json",REVIEW} <= {x["filename"] for x in files}
         and all(x["filename"] in allowed and x.get("status") in ("added","modified")
                 and not x.get("previous_filename") for x in files),"candidate changes not data-only")
    for path in ("state.py","test_state.py","scripts/pnl_b3_terminal.py",
                 ".github/workflows/pnl-b3-verification.yml",".github/workflows/pnl-e0-nopaid-terminal.yml"):
        need(read_candidate(path,head)==Path(path).read_bytes(),"candidate code or workflow differs from trusted main")
    task_data=read_candidate("tasks.json",head)
    review_data=read_candidate(REVIEW,head)
    record=json.loads(task_data).get(TASK,{})
    candidate_review=json.loads(review_data)
    need((record.get("rev"),record.get("status"),record.get("proof"),record.get("review"))==
         (5,"PASS",PROOF,REVIEW) and type(candidate_review.get("report_comment_id")) is int
         and candidate_review["report_comment_id"]>0,"not exact B3 terminal data candidate")
    return task_data,review_data,candidate_review["report_comment_id"]

if mode=="preflight":
    # No owner pins supplied to this step; output an identifier, not a pin.
    _,_,comment=candidate_data()
    with open(os.environ["GITHUB_OUTPUT"],"a") as out:
        out.write("report_comment_id="+str(comment)+"\n")
    raise SystemExit(0)
# These are independently owner-controlled NONSECRET evidence pins.
# Presence is not proof of custody: owner authorization and custody
# must be verified outside the writer before dispatch.
trusted=os.environ.get("PNL_SOLO_NOPAID_TRUSTED_SHA","")
consent=os.environ.get("PNL_SOLO_OWNER_ATTESTATION_SHA256","")
need(re.fullmatch(r"[a-f0-9]{40}",trusted) and re.fullmatch(r"[a-f0-9]{64}",consent)
     and os.environ.get("PNL_SOLO_CI_WORKFLOW_BLOB")==CI_BLOB
     and os.environ.get("PNL_SOLO_NOPAID_REPORT_SHA256")==REPORT_SHA
     and os.environ.get("PNL_SOLO_NOPAID_OWNER_ID")=="338784376",
     "trusted owner pins absent or incorrect")
comment_id=os.environ["REPORT_COMMENT_ID"]
need(re.fullmatch(r"[1-9][0-9]{0,15}",comment_id),"missing exact owner report comment")
comment_id=int(comment_id)
comment=state.github_get("issues/comments/"+str(comment_id))
body=comment.get("body")
need(comment.get("id")==comment_id and comment.get("author_association")=="OWNER"
     and comment.get("user",{}).get("id")==338784376
     and comment.get("issue_url")=="https://api.github.com/repos/"+REPO+"/issues/19"
     and isinstance(body,str) and digest(body.encode())==REPORT_SHA,
     "owner-authenticated report mismatch")
report=json.loads(body)
before=Path("tasks.json").read_bytes()
original=json.loads(before)
t=original[TASK]
need((t["rev"],t["status"],t["source_commit"])==(4,"BLOCKED","ae8c20e6122f48708f1cf72c18f3af0753f26805"),
     "canonical task changed")
need(digest(Path(PROOF).read_bytes())==PROOF_SHA,"exact terminal proof changed")
proof=state.read_json(PROOF)
need(report.get("reviewer") in ("Security Audit","Gemini") and report.get("FINDINGS")==[]
     and report.get("STATUS")=="NO_ISSUE_FOUND" and report.get("advisory_only") is True,
     "independent advisory report not acceptable")
review={k:proof[k] for k in ("TASK_ID","STEP_ID","revision","source_commit")}
review.update(decision=proof["status"],proof_sha256=PROOF_SHA,reviewer=report["reviewer"],
              findings="Owner-attested independent advisory report, no unresolved findings.",
              pr=PR,reviewed_head=HEAD,ci_run_id=CI,report_comment_id=comment_id,mode="solo-nopaid-v1")
need(not Path(REVIEW).exists(),"review file already exists on main")
save(Path(REVIEW),review)
# Full validator also checks exact report/owner attestation, CI/PR,
# trusted code, merge ancestry, proof bytes and branch protections.
expected=copy.deepcopy(original)
expected[TASK].update(rev=5,status="PASS",actual=proof["actual"],next=NEXT,proof=PROOF,review=REVIEW,
        evidence={PROOF:PROOF_SHA,**proof["artifacts"],REVIEW:digest(Path(REVIEW).read_bytes())})
def run(*args):
    result=subprocess.run(["python3","state.py",*args],capture_output=True,text=True)
    need(result.returncode==0,"trusted state.py "+args[0]+" rejected evidence")
    return result.stdout
if mode=="stage":
    need(not os.environ.get("CANDIDATE_PR") and not os.environ.get("CANDIDATE_SHA"),
         "candidate inputs not permitted in stage")
    run("write",TASK,"Work","4","PASS",proof["actual"],PROOF,NEXT,REVIEW)
else:
    candidate,candidate_review,candidate_comment=candidate_data()
    need(candidate_review==Path(REVIEW).read_bytes() and candidate_comment==comment_id,
         "candidate review mismatch")
    need(json.loads(candidate)==expected,"terminal candidate record differs")
    Path("tasks.json").write_bytes(candidate)
after=Path("tasks.json").read_bytes()
need(json.loads(after)==expected,"actual terminal record differs")
checked=json.loads(run("read",TASK,"Work"))
need(checked["status"]=="PASS" and checked["rev"]==5 and checked["proof"]==PROOF,
     "terminal readback not accepted")
watch=run("watch")
need(not any(line.startswith(TASK+" ") for line in watch.splitlines()),"terminal reminder still active")
need(state.github_get("branches/main").get("commit",{}).get("sha")==source,
     "canonical main moved during validation")
out=Path("terminal-result")
out.mkdir()
(out/"before-tasks.json").write_bytes(before)
(out/"after-tasks.json").write_bytes(after)
(out/"review.json").write_bytes(Path(REVIEW).read_bytes())
(out/"watch.txt").write_text(watch)
save(out/"result.json",{"TASK_ID":TASK,"STEP_ID":"E0.1/B3","mode":mode,
     "run_id":os.environ["GITHUB_RUN_ID"],"source_sha":source,"proof_sha256":PROOF_SHA,
     "report_comment_id":comment_id,"PR":PR,"reviewed_head":HEAD,"ci_run_id":CI,
     "candidate_pr":os.environ.get("CANDIDATE_PR",""),"candidate_sha":os.environ.get("CANDIDATE_SHA",""),
     "status":"REVIEW","local_terminal_status":"PASS","canonical_status":"BLOCKED",
     "remote_write":False,"member_sha256":{p.name:digest(p.read_bytes()) for p in sorted(out.iterdir())}})
print("PNL_B3_TRUSTED_RUNTIME_LOCAL_PASS; canonical record unchanged")

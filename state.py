"""Local project-state controller. Git authorization and trusted reviewer keys are external."""
import base64
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path.cwd().resolve()
DB = ROOT / 'tasks.json'
CLOSED = {'PASS', 'CANCELLED', 'SUPERSEDED'}
STATUSES = CLOSED | {'ACTIVE', 'FAIL', 'BLOCKED', 'DEFERRED', 'NOT_RUN'}
class Invalid(Exception):
    pass

def check(ok, reason):
    if not ok:
        raise Invalid(reason)

def file_path(name):
    p = Path(name)
    check(not p.is_absolute() and ROOT in p.resolve().parents and p.is_file()
          and p.stat().st_size > 0, 'invalid evidence or source path')
    return p

def digest(name):
    return hashlib.sha256(file_path(name).read_bytes()).hexdigest()

def read_json(name):
    try:
        return json.loads(file_path(name).read_text())
    except (ValueError, OSError) as exc:
        raise Invalid('invalid JSON: ' + str(name)) from exc

def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()

def verify_signature(review):
    # The owner provisions this registry OUTSIDE the checkout, never via an agent's proof.
    config = os.environ.get('PNL_QA_TRUST')
    check(config, 'trusted QA registry not configured')
    registry = Path(config).resolve()
    check(registry.is_file() and ROOT not in registry.parents, 'QA trust registry must be external')
    try:
        keys = json.loads(registry.read_text())
        key = Path(keys[review['reviewer']]).resolve()
        check(key.is_file() and ROOT not in key.parents, 'untrusted QA key location')
        signature = base64.b64decode(review['signature'], validate=True)
        payload = {k:v for k,v in review.items() if k != 'signature'}
        with tempfile.TemporaryDirectory() as d:
            data, sig = Path(d)/'data', Path(d)/'sig'
            data.write_bytes(canonical(payload))
            sig.write_bytes(signature)
            result = subprocess.run(['openssl','dgst','-sha256','-verify',str(key),
                                     '-signature',str(sig),str(data)], capture_output=True)
            check(result.returncode == 0, 'QA signature invalid')
    except (KeyError, ValueError, OSError, TypeError) as exc:
        raise Invalid('QA identity or signature not trusted') from exc

def validate_proof(k, t, revision, status, actual, name):
    proof = read_json(name)
    check(isinstance(proof, dict), 'proof must be an object')
    expected = {'TASK_ID':k,'STEP_ID':t['STEP_ID'],'revision':revision,
                'status':status,'actual':actual,'source_commit':t.get('source_commit'),
                'author':t['owner']}
    check(bool(re.fullmatch(r'[0-9a-f]{40}', str(t.get('source_commit','')))),
          'missing pinned source commit')
    check(all(proof.get(field)==value for field,value in expected.items()), 'proof not bound to assignment')
    artifacts = proof.get('artifacts')
    check(isinstance(artifacts,dict) and bool(artifacts) and name not in artifacts,
          'missing distinct result artifacts')
    for path, sha in artifacts.items():
        check(digest(path)==sha, 'result artifact hash mismatch')
    return {name:digest(name), **artifacts}

def validate_review(k, t, revision, status, proof_name, review_name):
    review = read_json(review_name)
    check(isinstance(review,dict) and isinstance(review.get('reviewer'),str), 'invalid QA review')
    expected = {'TASK_ID':k,'STEP_ID':t['STEP_ID'],'revision':revision,'decision':status,
                'proof_sha256':digest(proof_name),'source_commit':t['source_commit']}
    check(all(review.get(field)==value for field,value in expected.items()), 'QA not bound to proof')
    reviewer = review['reviewer'].strip()
    check(reviewer and reviewer.casefold() not in {t['owner'].casefold(),'work','codex','chatgpt','chatgpt / codex'},
          'self-review forbidden')
    check(isinstance(review.get('findings'),str) and bool(review['findings'].strip()), 'review findings required')
    verify_signature(review)
    return {review_name:digest(review_name)}

def validate_record(k,t):
    check(isinstance(t,dict) and isinstance(t.get('next'),str) and t['next'].strip() and isinstance(t.get('deps',[]),list),'malformed record')
    check(t['status'] in STATUSES and isinstance(t.get('rev'),int), 'invalid task record')
    evidence=t.get('evidence')
    check(isinstance(evidence,dict) and bool(evidence), 'missing evidence')
    for path, sha in evidence.items():
        check(digest(path)==sha, 'record evidence hash mismatch')
    if t.get('proof') and t['status'] not in CLOSED:
        manifest=validate_proof(k,t,t['rev']-1,t['status'],t['actual'],t['proof'])
        check(evidence==manifest,'incomplete evidence manifest')
    if t['status']=='DEFERRED':
        check(isinstance(t.get('proof'),str) and read_json(t['proof']).get('until')==t.get('until'),'unbound deferral')
    if t['status'] in CLOSED:
        proof, review = t.get('proof'),t.get('review')
        check(isinstance(proof,str) and isinstance(review,str) and proof!=review, 'missing bound QA proof')
        manifest=validate_proof(k,t,t['rev']-1,t['status'],t['actual'],proof)
        approval=validate_review(k,t,t['rev']-1,t['status'],proof,review)
        check(evidence=={**manifest,**approval}, 'incomplete terminal evidence manifest')

def prerequisites(tasks,k,ancestors=()):
    check(k not in ancestors,'dependency cycle')
    t=tasks[k]
    for dep in t.get('deps',[]):
        check(dep in tasks,'missing dependency')
        validate_record(dep,tasks[dep])
        check(tasks[dep]['status']=='PASS','blocked dependency: '+dep)
        prerequisites(tasks,dep,ancestors+(k,))

MODULES={'STATE':['BLOCKERS.md','INTEGRATION_STATUS.md'],
         'DATA':['DATA.md'],'GEO':['GEOFENCING.md','MAPS.md'],
         'MAPS':['MAPS.md','DATA.md'],'QA':['QUALITY.md'],
         'CONTENT':['CONTENT_AUDIO.md','DATA.md'],'AUDIO':['CONTENT_AUDIO.md','DATA.md']}
PHASES={
'E0':['AGENTS.md','PROJECT_STATE.md','NEXT_TASK.md','CONTEXT_INDEX.md',
      'SESSION_CHECKPOINT.md','MEMORY.md','ROADMAP.md','QUALITY.md','SUPERVISOR.md'],
'E1':['MEMORY.md','QUALITY.md','ROADMAP.md','CONTEXT_INDEX.md','SESSION_CHECKPOINT.md'],
'E2':['AGENT_WORKFLOW.md','TOOLS.md','QUALITY.md','ROADMAP.md'],
'E3':['QUALITY.md','AGENT_WORKFLOW.md'], 'E4':['ARCHITECTURE.md','QUALITY.md'],
'E5':['QUALITY.md','ROADMAP.md'],'E6':['DATA.md','AGENT_WORKFLOW.md','QUALITY.md'],
'E7':['ARCHITECTURE.md','QUALITY.md'],'E8':['QUALITY.md','ROADMAP.md'],
'E9':['ARCHITECTURE.md','QUALITY.md','ROADMAP.md'],
'E10':['ARCHITECTURE.md','ROADMAP.md','QUALITY.md','TOOLS.md']}
def context(t):
    check(t['stage'] in PHASES and t['module'] in MODULES,'unmapped stage/module')
    names=list(dict.fromkeys(PHASES[t['stage']]+MODULES[t['module']]+t.get('extra',{}).get(t['stage'],[])))
    result={}
    for name in names:
        content=file_path(name).read_text()
        if name=='ROADMAP.md':
            sections=re.split(r'(?m)(?=^## E\d+\b)',content)
            matches=[p for p in sections if re.match(r'^## '+re.escape(t['stage'])+r'\b',p)]
            check(len(matches)==1,'missing or ambiguous roadmap stage')
            content=matches[0]
        result[name]=content
    return result

def watch(tasks):
    today=dt.datetime.now(dt.timezone.utc).date()
    for k,t in tasks.items():
        try:
            validate_record(k,t)
            prerequisites(tasks,k)
            if t['status'] in CLOSED:
                continue
            if t['status']=='DEFERRED':
                until=dt.date.fromisoformat(t['until'])
                if until>today:
                    continue
            label='BLOCKER' if t['status']=='BLOCKED' else 'REMINDER'
        except (Invalid, KeyError, ValueError, TypeError, OSError) as exc:
            print(k,t.get('rev','?') if isinstance(t,dict) else '?','BLOCKER','INVALID_OR_BLOCKED',str(exc))
            continue
        print(k,t['rev'],label,t['status'],t['next'])

def main(argv):
    check(len(argv)>=1,'missing command')
    cmd,*args=argv
    with open('.state.lock','a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        tasks=json.loads(DB.read_text())
        if cmd=='watch':
            check(not args,'unexpected watch arguments')
            watch(tasks);return
        check(len(args)>=2,'missing task or actor')
        k,actor,*rest=args
        check(k in tasks,'unknown task')
        t=tasks[k]
        validate_record(k,t)
        prerequisites(tasks,k)
        if cmd=='read':
            check(not rest and actor==t['owner'],'wrong owner or arguments')
            print(json.dumps(dict(t,TASK_ID=k,docs=context(t)),ensure_ascii=False))
            return
        check(cmd=='write' and actor=='Work' and len(rest)>=5,'writer or arguments invalid')
        rev,status,actual,proof,nxt,*review=rest
        rev=int(rev)
        check(rev==t['rev'] and t['status'] not in CLOSED,'stale revision or closed task')
        check(status in STATUSES-{'NOT_RUN'} and actual.strip() and nxt.strip(),'invalid result')
        evidence=validate_proof(k,t,rev,status,actual,proof)
        if status=='DEFERRED':
            until=read_json(proof).get('until')
            check(isinstance(until,str) and dt.date.fromisoformat(until)>dt.datetime.now(dt.timezone.utc).date(),'invalid deferral date')
            t['until']=until
        else: t.pop('until',None)
        if status in CLOSED:
            check(len(review)==1 and review[0] not in evidence,'distinct QA required')
            evidence.update(validate_review(k,t,rev,status,proof,review[0]))
        else:
            check(not review,'unexpected review')
        t.update(rev=rev+1,status=status,actual=actual,next=nxt,evidence=evidence,proof=proof)
        if review: t['review']=review[0]
        else: t.pop('review',None)
        fd,tmp=tempfile.mkstemp(prefix='.state-',dir=ROOT)
        try:
            with os.fdopen(fd,'w') as f:
                json.dump(tasks,f,ensure_ascii=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
            os.replace(tmp,DB)
            dirfd=os.open(ROOT,os.O_RDONLY)
            try:os.fsync(dirfd)
            finally:os.close(dirfd)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)

if __name__=='__main__':
    try: main(sys.argv[1:])
    except (Invalid, KeyError, ValueError, TypeError, OSError) as exc:
        sys.exit('BLOCKED: '+str(exc))

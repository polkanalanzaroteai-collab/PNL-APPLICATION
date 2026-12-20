"""Local state controller; closed records require live GitHub QA evidence."""
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import urllib.request
import urllib.parse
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

REPO = 'polkanalanzaroteai-collab/PNL-APPLICATION'
# No reviewer credentials or custom RSA keys. The trusted runtime supplies GitHub
# account IDs approved by the owner; never take this list from a candidate PR.
class RejectRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def github_get(path):
    url = 'https://api.github.com/repos/' + REPO + '/' + path
    headers={'Accept':'application/vnd.github+json',
             'User-Agent':'PNL-state-QA','X-GitHub-Api-Version':'2022-11-28'}
    # Optional existing authorized runtime token, never supplied by candidate proof.
    token=os.environ.get('GH_TOKEN','')
    if token:
        headers['Authorization']='Bearer '+token
    req=urllib.request.Request(url,headers=headers)
    try:
        with urllib.request.build_opener(RejectRedirect()).open(req,timeout=15) as response:
            check(response.geturl().startswith('https://api.github.com/repos/'+REPO+'/'),
                  'unexpected API redirect')
            check(not response.headers.get('Link'), 'paginated evidence requires manual review')
            raw=response.read(4_000_001)
            check(len(raw)<=4_000_000,'oversized GitHub evidence')
            return json.loads(raw)
    except (OSError,ValueError) as exc:
        raise Invalid('GitHub QA unavailable') from exc

def verify_github_review(review, proof_name, artifacts):
    ids=os.environ.get('PNL_GITHUB_QA_IDS','')
    check(bool(re.fullmatch(r'[1-9][0-9]*(?:,[1-9][0-9]*)*',ids)),
          'trusted GitHub QA accounts not configured')
    trusted={int(x) for x in ids.split(',')}
    # Known single writer identity; never authorize this account as QA.
    check(338784376 not in trusted, 'writer cannot be QA')
    pr, rid, head = review.get('pr'),review.get('review_id'),review.get('reviewed_head')
    check(type(pr) is int and pr>0 and type(rid) is int and rid>0 and
          isinstance(head,str) and bool(re.fullmatch(r'[0-9a-f]{40}',head)),
          'invalid GitHub review reference')
    info=github_get(f'pulls/{pr}')
    check(info.get('merged') is True and info['base']['ref']=='main' and
          info['base']['repo']['full_name']==REPO and info['head']['repo']['full_name']==REPO and
          info['head']['sha']==head,'review not for merged canonical result')
    merge_sha=info.get('merge_commit_sha')
    check(isinstance(merge_sha,str) and bool(re.fullmatch(r'[0-9a-f]{40}',merge_sha)),
          'missing merged result SHA')
    # Pin canonical main once; a formerly merged PR is not proof of the current
    # state after a revert or a changed artifact in the canonical branch.
    main=github_get('branches/main')
    check(main.get('protected') is True,'main protection not confirmed')
    main_sha=main.get('commit',{}).get('sha')
    check(isinstance(main_sha,str) and bool(re.fullmatch(r'[0-9a-f]{40}',main_sha)),
          'missing canonical main SHA')
    merged_ancestry=github_get('compare/'+merge_sha+'...'+main_sha)
    check(merged_ancestry.get('status') in {'ahead','identical'},
          'merged result not ancestor of current main')
    author=info['user']['id']
    check(author not in trusted, 'result author cannot be QA')
    reviews=github_get(f'pulls/{pr}/reviews?per_page=100')
    check(isinstance(reviews,list) and len(reviews)<100,'incomplete GitHub review list')
    decisions={}
    for item in reviews:
        uid=item['user']['id']
        if uid in trusted and item['state'] in {'APPROVED','CHANGES_REQUESTED','DISMISSED'}:
            decisions[uid]=item
    check(not any(r['state']=='CHANGES_REQUESTED' for r in decisions.values()),
          'trusted QA requested changes')
    reviewer=review.get('reviewer_id')
    item=decisions.get(reviewer,{})
    check(reviewer in trusted and item.get('id')==rid and item.get('state')=='APPROVED' and
          item.get('commit_id')==head and item.get('user',{}).get('login')==review['reviewer'],
          'missing, stale, dismissed or untrusted GitHub approval')
    permission=github_get('collaborators/'+urllib.parse.quote(review['reviewer'],safe='')+'/permission')
    check(permission.get('user',{}).get('id')==reviewer and
          permission.get('permission') in {'write','maintain','admin'},
          'reviewer lacks verified repository write permission')
    # The independent reviewer explicitly binds the task, status and proof digest.
    expected={k:review[k] for k in ('TASK_ID','STEP_ID','revision','source_commit',
             'decision','proof_sha256')}
    try: body=json.loads(item.get('body') or '')
    except ValueError as exc: raise Invalid('review missing structured proof binding') from exc
    check(body==expected,'GitHub review not bound to this proof')
    verify_result_files([proof_name,*artifacts], (head,merge_sha,main_sha), review['source_commit'], head)
    # A merged PR is not proof of branch protection. The owner must verify
    # enforcement separately; refuse when main is not reported protected.
    rules=github_get('rules/branches/main')
    check(isinstance(rules,list) and any(
          r.get('type')=='pull_request' and
          r.get('parameters',{}).get('required_approving_review_count',0)>=1 and
          r.get('parameters',{}).get('dismiss_stale_reviews_on_push') is True and
          r.get('parameters',{}).get('require_last_push_approval') is True
          for r in rules),'required independent-review rules not confirmed')
    check(any(r.get('type')=='non_fast_forward' for r in rules),
          'force-push protection not confirmed')
    check(github_get('branches/main').get('commit',{}).get('sha')==main_sha,
          'main changed during verification')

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

def verify_result_files(names, refs, source, head):
    for name in names:
        local=file_path(name).read_bytes()
        blob=hashlib.sha1(b'blob '+str(len(local)).encode()+b'\0'+local).hexdigest()
        for ref in dict.fromkeys(refs):
            result=github_get('contents/'+urllib.parse.quote(name,safe='/')+'?ref='+ref)
            check(result.get('type')=='file' and result.get('sha')==blob,
                  'reviewed or canonical artifact differs from local evidence')
    # Confirm the reviewed source is in the reviewed result's ancestry.
    ancestry=github_get('compare/'+source+'...'+head)
    check(ancestry.get('status') in {'ahead','identical'},'reviewed source not ancestor')

def authenticated_b3_evidence(binding):
    """Reserved for a trusted, external verifier of provenance, review and chat.
    It must supply complete canonical author IDs and authenticate both decisions.
    No candidate file, comment, environment flag or CLI fallback is trusted.
    """
    raise Invalid('authenticated B3 evidence unavailable')

def preview_b3(k, t, head, actual, proof_name, run_id, pr):
    """Read-only experiment. Never called by write, validate_record or WATCH."""
    check(k=='PNL-APP-003' and t['STEP_ID']=='E0.1' and t['status'] not in CLOSED
          and type(pr) is int and pr>0 and type(run_id) is int and run_id>0 and isinstance(head,str)
          and re.fullmatch(r'[0-9a-f]{40}',head), 'invalid B3 candidate')
    snapshot=canonical(t)
    manifest=validate_proof(k,t,t['rev'],'PASS',actual,proof_name)
    def check_head():
        info=github_get(f'pulls/{pr}')
        check(info.get('number')==pr and info.get('state')=='open' and info.get('merged') is False
              and info['base']['ref']=='main' and info['base']['repo']['full_name']==REPO
              and info['head']['repo']['full_name']==REPO and info['head']['sha']==head,
              'B3 PR mismatch')
    check_head()
    run=github_get(f'actions/runs/{run_id}')
    attempt=run.get('run_attempt')
    check(run.get('id')==run_id and type(attempt) is int and attempt>0
          and run.get('head_sha')==head and run.get('event')=='pull_request'
          and run.get('head_repository',{}).get('full_name')==REPO
          and any(link.get('number')==pr and link['head']['sha']==head
                  and link['base']['ref']=='main' for link in run.get('pull_requests',[]))
          and run.get('path')=='.github/workflows/pnl-b3-verification.yml'
          and run.get('status')=='completed' and run.get('conclusion')=='success',
          'B3 run mismatch')
    verify_result_files(manifest, (head,), t['source_commit'], head)
    binding=dict(TASK_ID=k,STEP_ID=t['STEP_ID'],revision=t['rev'],head_sha=head,pr=pr,
                 source_commit=t['source_commit'],author=t['owner'],
                 proof_sha256=manifest[proof_name],run_id=run_id,run_attempt=attempt)
    authors,review,owner=authenticated_b3_evidence(binding.copy())
    check(isinstance(review,dict) and review.get('decision')=='ACCEPT'
          and set(review)==set(binding)|{'model','decision','findings'}
          and canonical({key:review[key] for key in binding})==canonical(binding)
          and isinstance(review.get('findings'),str) and review['findings'].strip(),
          'model review mismatch')
    model=review.get('model')
    check(isinstance(authors,set) and authors and all(
          isinstance(x,str) and re.fullmatch(r'[a-z0-9][a-z0-9._/-]*',x)
          for x in [model,*authors]) and model not in authors,
          'missing model provenance or self-review')
    expected=dict(binding,decision='ACCEPT_B3',
                  review_sha256=hashlib.sha256(canonical(review)).hexdigest())
    check(canonical(owner)==canonical(expected),'owner decision missing or mismatched')
    check(validate_proof(k,t,t['rev'],'PASS',actual,proof_name)==manifest,
          'candidate evidence changed')
    check_head()
    check(canonical(read_json('tasks.json').get(k))==snapshot, 'stale task snapshot')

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
    verify_github_review(review, proof_name, read_json(proof_name)['artifacts'])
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

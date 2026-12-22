import copy, hashlib, json, os, shutil, subprocess as sp, sys, tempfile
from pathlib import Path
src=Path(__file__).resolve().parent
k='PNL-APP-003'
def write_json(path,v):Path(path).write_text(json.dumps(v,ensure_ascii=False))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
def run(*a,fail=False):
 r=sp.run([sys.executable,'test_driver.py',*map(str,a)],capture_output=True,text=True)
 assert (r.returncode==0)!=fail,(a,r.stderr,r.stdout)
 return r.stdout
# Minimal server-rendered GitHub run-summary markup observed on PR19.
from state import summary_pr_link
run_fixture={'id':51070514250,'run_started_at':'2026-12-22T13:33:03Z'}
ref_fixture='proof/e0-b3-final-proof-001'
summary_fixture="""<div role="region" aria-label="Workflow run summary" data-url="/polkanalanzaroteai-collab/PNL-APPLICATION/actions/runs/51070514250/summary_partial">
<div class="p-md-1 d-flex flex-wrap"><div class="col tmp-mr-6">
<span class="mb-1 d-block text-small color-fg-muted">Triggered via pull request
<relative-time tense="past" datetime="2026-12-22T13:33:03Z">December 22, 2026 13:33</relative-time></span>
<div class="d-flex flex-wrap col-triggered-content flex-items-center color-fg-muted">
<a href="/polkanalanzaroteai-collab">owner</a>
<div class="d-flex flex-items-baseline color-fg-default mr-1"><span class="mr-1">opened</span>
<a class="Link--primary" data-hovercard-type="pull_request" data-hovercard-url="/polkanalanzaroteai-collab/PNL-APPLICATION/pull/19/hovercard" href="/polkanalanzaroteai-collab/PNL-APPLICATION/pull/19">#19</a></div>
<a title="proof/e0-b3-final-proof-001" href="/polkanalanzaroteai-collab/PNL-APPLICATION/tree/refs/heads/proof/e0-b3-final-proof-001">proof/e0-b3-final-proof-001</a>
</div></div></div></div>"""
assert summary_pr_link(summary_fixture,run_fixture,19,ref_fixture)
assert not summary_pr_link(summary_fixture,run_fixture,18,ref_fixture)
assert not summary_pr_link(summary_fixture.replace("Triggered via pull request","Triggered via push"),run_fixture,19,ref_fixture)
assert not summary_pr_link(summary_fixture.replace('aria-label="Workflow run summary"','aria-label="unrelated"'),run_fixture,19,ref_fixture)
assert not summary_pr_link(summary_fixture.replace("#19","#18"),run_fixture,19,ref_fixture)
assert not summary_pr_link(summary_fixture+summary_fixture,run_fixture,19,ref_fixture)

with tempfile.TemporaryDirectory() as d:
 root=Path(d)/'repo'; root.mkdir(); os.chdir(root)
 for f in ['state.py','tasks.json','DATA.md','MAPS.md','INTEGRATION_STATUS.md','BLOCKERS.md','AGENTS.md','PROJECT_STATE.md','NEXT_TASK.md','CONTEXT_INDEX.md','SESSION_CHECKPOINT.md','MEMORY.md','ROADMAP.md','QUALITY.md','SUPERVISOR.md']:
  shutil.copy(src/f,root/f)
 # The test-only subprocess driver replaces network transport. Production state.py
 # contains no fixture input or bypass.
 Path('test_driver.py').write_text("""import json,sys,state
from pathlib import Path
def fixture(path):
    return json.loads(Path('fixture.json').read_text())[path]
state.github_get=fixture
try: state.main(sys.argv[1:])
except (state.Invalid,KeyError,ValueError,TypeError,OSError) as exc: sys.exit('BLOCKED: '+str(exc))
""")
 baseline=json.loads(Path('tasks.json').read_text())[k]
 baseline.update(rev=0,status='BLOCKED',source_commit='a'*40,evidence={'BLOCKERS.md':sha('BLOCKERS.md')})
 for key in ('proof','review','until'): baseline.pop(key,None)
 data={k:baseline,'hold':dict(baseline),'independent':dict(baseline,evidence={'DATA.md':sha('DATA.md')}),'dependent':dict(baseline,owner='DATA',module='DATA',deps=['hold'])}
 write_json('tasks.json',data)
 def read(key=k,actor='Work'):return json.loads(run('read',key,actor))
 def db():return json.loads(Path('tasks.json').read_text())
 def proof(rev,status,actual,name='proof.json',key=k,author='Work',**extra):
  Path('result.txt').write_text('specific synthetic test result')
  v=dict(TASK_ID=key,STEP_ID='E0.1',revision=rev,status=status,actual=actual,
         source_commit='a'*40,author=author,artifacts={'result.txt':sha('result.txt')},**extra)
  write_json(name,v)
 def review(rev,status,proof_name='proof.json',reviewer='Independent-test-QA',name='review.json', reviewer_id=987654321):
  v=dict(TASK_ID=k,STEP_ID='E0.1',revision=rev,decision=status,source_commit='a'*40,
         proof_sha256=sha(proof_name),reviewer=reviewer,reviewer_id=reviewer_id,
         findings='synthetic acceptance for fixture only',pr=7,review_id=11,reviewed_head='b'*40)
  write_json(name,v)
  body={x:v[x] for x in ('TASK_ID','STEP_ID','revision','source_commit','decision','proof_sha256')}
  repo='polkanalanzaroteai-collab/PNL-APPLICATION'
  responses={
    'pulls/7':{'merged':True,'merge_commit_sha':'d'*40,'base':{'ref':'main','repo':{'full_name':repo}},'head':{'sha':'b'*40,'repo':{'full_name':repo}},'user':{'id':338784376}},
    'pulls/7/reviews?per_page=100':[{'id':11,'state':'APPROVED','commit_id':'b'*40,'user':{'id':reviewer_id,'login':reviewer},'body':json.dumps(body)}],
    'compare/'+'a'*40+'...'+'b'*40:{'status':'ahead'},
    'branches/main':{'protected':True,'commit':{'sha':'e'*40}},
    'compare/'+'d'*40+'...'+'e'*40:{'status':'ahead'},
    'collaborators/'+reviewer+'/permission':{'permission':'write','user':{'id':reviewer_id}},
    'rules/branches/main':[{'type':'pull_request','parameters':{'required_approving_review_count':1,'dismiss_stale_reviews_on_push':True,'require_last_push_approval':True}},{'type':'non_fast_forward'}]}
  for path in [proof_name,'result.txt']:
   blob=Path(path).read_bytes()
   for ref in ('b'*40,'d'*40,'e'*40):
    responses['contents/'+path+'?ref='+ref]={'type':'file','sha':hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()}
  write_json('fixture.json',responses)
 def manipulate(path,field,value):
  fixture=json.loads(Path('fixture.json').read_text())
  item=fixture[path]
  if isinstance(item,list):item=item[0]
  item[field]=value
  write_json('fixture.json',fixture)
 def assert_watch(needle):assert needle in run('watch')
 a=read();assert a['stage']=='E0' and a['status']=='BLOCKED'
 print('T01 current state aligned with assignment')
 assert set(a['docs'])=={'AGENTS.md','PROJECT_STATE.md','NEXT_TASK.md','CONTEXT_INDEX.md','SESSION_CHECKPOINT.md','MEMORY.md','ROADMAP.md','QUALITY.md','SUPERVISOR.md','BLOCKERS.md','INTEGRATION_STATUS.md'}
 assert '## E0 ' in a['docs']['ROADMAP.md'] and '## E1 ' not in a['docs']['ROADMAP.md']
 print('T02 complete selective context, roadmap section only')
 proof(0,'ACTIVE','result','active.json')
 args=['write',k,'Work',0,'ACTIVE','result','active.json','resume']
 # concurrent processes from same revision, exactly one winner
 procs=[sp.Popen([sys.executable,'test_driver.py',*map(str,args)],stdout=sp.PIPE,stderr=sp.PIPE) for _ in range(2)]
 for p in procs:p.communicate()
 assert sorted(p.returncode for p in procs)==[0,1] and read()['rev']==1
 print('T03 atomic local result, checkpoint and exclusive lock')
 assert read()['next']=='resume'
 print('T04 new process resumes')
 run('write',k,'Other',1,'ACTIVE','result','active.json','resume',fail=True)
 assert read()['rev']==1
 print('T05 unauthorized local writer denied; race one winner')
 run('write',k,'Work',1,'PASS','unverified','DATA.md','stop','MAPS.md',fail=True)
 assert_watch(k)
 proof(1,'PASS','ok')
 run('write',k,'Work',1,'PASS','ok','proof.json','stop',fail=True)
 os.environ.pop('PNL_GITHUB_QA_IDS',None)
 review(1,'PASS')
 run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json',fail=True)
 assert_watch(k)
 os.environ['PNL_GITHUB_QA_IDS']='987654321'
 review(1,'PASS',reviewer='Work',reviewer_id=338784376)
 run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json',fail=True)
 assert_watch(k)
 for path,field,value in [
      ('pulls/7/reviews?per_page=100','state','DISMISSED'),
      ('pulls/7/reviews?per_page=100','commit_id','c'*40),
      ('pulls/7/reviews?per_page=100','body','{}'),
      ('pulls/7','merged',False),
      ('collaborators/Independent-test-QA/permission','permission','read'),
      ('collaborators/Independent-test-QA/permission','user',{'id':1}),
      ('pulls/7','merge_commit_sha','invalid'),
      ('compare/'+'d'*40+'...'+'e'*40,'status','diverged'),
      ('contents/result.txt?ref='+'d'*40,'sha','0'*40),
      ('contents/result.txt?ref='+'e'*40,'sha','0'*40),
      ('branches/main','protected',False),
      ('contents/result.txt?ref='+'b'*40,'sha','0'*40)]:
  review(1,'PASS');manipulate(path,field,value)
  run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json',fail=True)
  assert_watch(k)
 review(1,'PASS',reviewer='grok')
 solo=json.loads(Path('review.json').read_text())
 solo.update(mode='solo-grok-v1',review_run_id=21,ci_run_id=22,artifact_id=23,artifact_zip='unused.zip')
 write_json('review.json',solo)
 pins=('PNL_SOLO_QA_TRUSTED_SHA','PNL_SOLO_CI_WORKFLOW_BLOB','PNL_SOLO_OWNER_ATTESTATION_SHA256')
 saved={k:os.environ.pop(k,None) for k in pins}
 try:
  run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json',fail=True)
  assert_watch(k)
  os.environ[pins[0]]='a'*40;os.environ[pins[1]]='b'*40
  run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json',fail=True)
  assert_watch(k)
 finally:
  for key,val in saved.items():
   os.environ.pop(key,None)
   if val is not None: os.environ[key]=val
 # New no-paid path: actual runtime pins and owner-authenticated report are
 # mandatory. Fixture success is NOT a live review or project PASS.
 review(1,'PASS',reviewer='Security Audit')
 no=json.loads(Path('review.json').read_text())
 no.update(mode='solo-nopaid-v1',report_comment_id=91,ci_run_id=92)
 write_json('review.json',no)
 bound={x:no[x] for x in ('TASK_ID','STEP_ID','revision','source_commit','decision','proof_sha256')}
 report={**bound,'stage':'E0','PR':7,'SHA':'b'*40,'reviewer':'Security Audit','advisory_only':True,
         'STATUS':'NO_ISSUE_FOUND','FINDINGS':[],'artifacts':{'result.txt':sha('result.txt')},
         'review_source':'synthetic fixture only'}
 body=json.dumps(report,ensure_ascii=False)
 report_sha=hashlib.sha256(body.encode()).hexdigest()
 owner={**bound,'stage':'E0','PR':7,'SHA':'b'*40,'reviewer':'Security Audit','report_sha256':report_sha,
        'report_comment_id':91,'ci_run_id':92,'owner_id':338784376,'trusted_sha':'c'*40}
 f=json.loads(Path('fixture.json').read_text())
 repo='polkanalanzaroteai-collab/PNL-APPLICATION'
 ci_path='.github/workflows/pnl-b3-verification.yml'
 f.update({'compare/'+'c'*40+'...'+'e'*40:{'status':'ahead'},
           'rules/branches/main':[{'type':'pull_request'},{'type':'non_fast_forward'},{'type':'deletion'}],
           'actions/runs/92':{'id':92,'workflow_id':461180132,'path':ci_path,'head_sha':'b'*40,
                              'event':'pull_request','status':'completed','conclusion':'success',
                              'head_repository':{'full_name':repo},
                              'pull_requests':[{'number':7,'head':{'sha':'b'*40},'base':{'ref':'main'}}],
                              'check_suite_id':93},
           'check-suites/93':{'id':93,'head_sha':'b'*40,'repository':{'full_name':repo},
                              'pull_requests':[{'number':7,'head':{'sha':'b'*40},'base':{'ref':'main'}}]},
           'contents/'+ci_path+'?ref='+'b'*40:{'sha':'f'*40},
           'issues/comments/91':{'id':91,'issue_url':'https://api.github.com/repos/'+repo+'/issues/7',
                                 'author_association':'OWNER','user':{'id':338784376},'body':body}})
 raw=Path('state.py').read_bytes()
 blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 for ref in ('c'*40,'e'*40):
  f['contents/state.py?ref='+ref]={'type':'file','sha':blob}
 for path in ('proof.json','result.txt'):
  raw=Path(path).read_bytes()
  blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
  for ref in ('b'*40,'d'*40,'e'*40):
   f['contents/'+path+'?ref='+ref]={'type':'file','sha':blob}
 write_json('fixture.json',f)
 pins={'PNL_SOLO_NOPAID_TRUSTED_SHA':'c'*40,'PNL_SOLO_CI_WORKFLOW_BLOB':'f'*40,
       'PNL_SOLO_NOPAID_REPORT_SHA256':report_sha,'PNL_SOLO_NOPAID_OWNER_ID':'338784376',
       'PNL_SOLO_OWNER_ATTESTATION_SHA256':hashlib.sha256(canonical(owner)).hexdigest()}
 saved={key:os.environ.pop(key,None) for key in pins}
 try:
  run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json',fail=True)
  assert_watch(k)
  os.environ.update(pins)
  manipulate('issues/comments/91','body',body+' ')
  run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json',fail=True)
  write_json('fixture.json',f)
  manipulate('actions/runs/92','head_sha','0'*40)
  run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json',fail=True)
  write_json('fixture.json',f)
  manipulate('actions/runs/92','pull_requests',[{'number':8,'head':{'sha':'b'*40},'base':{'ref':'main'}}])
  run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json',fail=True)
  write_json('fixture.json',f)
  manipulate('issues/comments/91','user',{'id':1})
  run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json',fail=True)
  write_json('fixture.json',f)
  os.environ['PNL_SOLO_OWNER_ATTESTATION_SHA256']='0'*64
  run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json',fail=True)
  os.environ.update(pins)
  # Actual GitHub run responses may have an empty pull_requests list; only a
  # confirmed association from its own authenticated check suite can recover.
  manipulate('actions/runs/92','pull_requests',[])
  manipulate('check-suites/93','pull_requests',[])
  run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json',fail=True)
  write_json('fixture.json',f)
  manipulate('actions/runs/92','pull_requests',[])
  before=Path('tasks.json').read_bytes()
  run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json')
  assert k not in run('watch')
  Path('tasks.json').write_bytes(before)
 finally:
  for key,val in saved.items():
   os.environ.pop(key,None)
   if val is not None: os.environ[key]=val
 review(1,'PASS')
 run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json')
 assert k not in run('watch')
 print('T06 unrelated proof, no trust, self-review, read-only or mismatched reviewer, dismissed/stale/unbound approval, unmerged result, unprotected main, divergent merge and changed canonical artifact rejected; mock GitHub approval closes')
 run('read','dependent','DATA',fail=True)
 Path('BLOCKERS.md').write_text('corrupted unrelated evidence')
 assert read('independent')['status']=='BLOCKED'
 assert 'hold' in run('watch') and 'independent' in run('watch')
 print('T07 dependency and corrupt-record isolation')
 run(*args,fail=True);assert read()['rev']==2
 print('T08 stale local revision rejected')
 assert read()['status']=='PASS'
 print('T09 read without NotebookLM (mock GitHub QA)')
 Path('result.txt').write_text('changed')
 run('read',k,'Work',fail=True)
 assert_watch(k)
 print('T10 tampered artifact causes PASS to reappear as blocker')
 # terminal records without proof never silently disappear; future deferral only suppresses its own reminder.
 v=db();v['falseclosed']=dict(v['independent'],status='CANCELLED')
 v['deferred']=dict(v['independent'],status='DEFERRED',until='2099-01-01')
 write_json('tasks.json',v)
 v['malformed']=[];v['no_next']=dict(v['independent']);v['no_next'].pop('next');v['zzz_independent']=dict(v['independent']);write_json('tasks.json',v)
 out=run('watch');assert 'falseclosed' in out and 'deferred' in out and 'zzz_independent' in out and 'malformed' in out and 'no_next' in out
 proof(0,'DEFERRED','waiting',name='defer.json',key='independent',until='2099-01-01')
 run('write','independent','Work',0,'DEFERRED','waiting','defer.json','recheck')
 out=run('watch');assert not any(line.startswith('independent ') for line in out.splitlines())
 v=db();v['independent']['until']='2099-02-01';write_json('tasks.json',v);assert any(line.startswith('independent ') for line in run('watch').splitlines())
 print('WATCH invalid closure and deferral retained, bound future deferral suppressed, malformed-record isolation')

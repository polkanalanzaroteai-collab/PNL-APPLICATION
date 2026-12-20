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
 # Isolated pre-merge preview. No GitHub review or owner assertion from disk.
 import state
 from unittest.mock import patch
 def solo_preview_tests():
  head='b'*40
  task=db()[k]
  before=sha('tasks.json')
  binding=dict(TASK_ID=k,STEP_ID='E0.1',revision=1,head_sha=head,pr=7,
               source_commit=task['source_commit'],author=task['owner'],
               proof_sha256=sha('proof.json'),run_id=42,run_attempt=1)
  qa=dict(binding,model='model-b',findings='synthetic review',decision='ACCEPT')
  owner=dict(binding,review_sha256=hashlib.sha256(canonical(qa)).hexdigest(),
             decision='ACCEPT_B3')
  api=json.loads(Path('fixture.json').read_text())
  api['pulls/7'].update(number=7,state='open',merged=False,merge_commit_sha=None)
  link=dict(number=7,head={'sha':head},base={'ref':'main'})
  api['actions/runs/42']=dict(id=42,pull_requests=[link],run_attempt=1,head_sha=head,event='pull_request',
      path='.github/workflows/pnl-b3-verification.yml',status='completed',
      conclusion='success',head_repository={'full_name':state.REPO})
  def preview():
   state.preview_b3(k,task,head,'ok','proof.json',42,7)
  def reject(reason):
   try: preview()
   except state.Invalid as exc:
    assert str(exc)==reason,exc
    print('SIM rejected:',exc)
   else: raise AssertionError(reason)
  with patch.object(state,'github_get',side_effect=api.__getitem__):
   reject('authenticated B3 evidence unavailable')
   with patch.object(state,'authenticated_b3_evidence') as source:
    source.return_value=({'model-a','model-c'},qa,owner)
    preview()
    print('SIM consistent evidence accepted for preview only')
    source.return_value=({'model-a'},qa,None)
    reject('owner decision missing or mismatched')
    source.return_value=({'model-a','model-b'},qa,owner)
    reject('missing model provenance or self-review')
    source.return_value=({'model-a'},qa,owner)
    with patch.dict(task,rev=0):
     reject('proof not bound to assignment')
    with patch.object(state,'read_json',side_effect=lambda path:
          {k:dict(task,rev=2)} if path=='tasks.json' else json.loads(Path(path).read_text())):
     reject('stale task snapshot')
    with patch.object(state,'github_get',wraps=api.__getitem__) as calls:
     preview()
     calls.assert_any_call('contents/result.txt?ref='+head)
    original=Path('result.txt').read_bytes()
    try:
     Path('result.txt').write_bytes(b'changed')
     reject('result artifact hash mismatch')
    finally:
     Path('result.txt').write_bytes(original)
    for record,field,value,reason in [
      (api['pulls/7']['head'],'sha','c'*40,'B3 PR mismatch'),
      (api['pulls/7'],'state','closed','B3 PR mismatch'),
      (link,'number',8,'B3 run mismatch'),
      (api['compare/'+task['source_commit']+'...'+head],'status','diverged','reviewed source not ancestor'),
      (owner,'pr',8,'owner decision missing or mismatched'),
      (qa,'source_commit','c'*40,'model review mismatch'),
      (owner,'head_sha','c'*40,'owner decision missing or mismatched'),
      (owner,'TASK_ID','other','owner decision missing or mismatched'),
      (qa,'findings','replaced','owner decision missing or mismatched'),
      (qa,'revision',0,'model review mismatch'),
      (api['actions/runs/42'],'head_sha','c'*40,'B3 run mismatch'),
      (api['actions/runs/42'],'conclusion','failure','B3 run mismatch'),
      (api['actions/runs/42'],'run_attempt',2,'model review mismatch'),
      (api['contents/result.txt?ref='+head],'sha','0'*40,
       'reviewed or canonical artifact differs from local evidence')]:
     with patch.dict(record,{field:value}):
      print('SIM mutate',field,end=' ')
      reject(reason)
  assert sha('tasks.json')==before
  assert_watch(k)
  print('SIM tasks.json unchanged; WATCH retained')
 solo_preview_tests()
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

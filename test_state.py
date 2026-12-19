import base64, copy, hashlib, json, os, shutil, subprocess as sp, sys, tempfile
from pathlib import Path
src=Path(__file__).resolve().parent
k='PNL-APP-003'
def write_json(path,v):Path(path).write_text(json.dumps(v,ensure_ascii=False))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
def run(*a,fail=False):
 r=sp.run([sys.executable,'state.py',*map(str,a)],capture_output=True,text=True)
 assert (r.returncode==0)!=fail,(a,r.stderr,r.stdout)
 return r.stdout
with tempfile.TemporaryDirectory() as d:
 root=Path(d)/'repo'; root.mkdir(); os.chdir(root)
 for f in ['state.py','tasks.json','DATA.md','MAPS.md','INTEGRATION_STATUS.md','BLOCKERS.md','AGENTS.md','PROJECT_STATE.md','NEXT_TASK.md','CONTEXT_INDEX.md','SESSION_CHECKPOINT.md','MEMORY.md','ROADMAP.md','QUALITY.md','SUPERVISOR.md']:
  shutil.copy(src/f,root/f)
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
 def review(rev,status,proof_name='proof.json',reviewer='Independent-test-QA',name='review.json'):
  v=dict(TASK_ID=k,STEP_ID='E0.1',revision=rev,decision=status,source_commit='a'*40,
         proof_sha256=sha(proof_name),reviewer=reviewer,findings='synthetic acceptance for fixture only')
  msg=Path(d)/'payload';msg.write_bytes(canonical(v))
  sig=sp.check_output(['openssl','dgst','-sha256','-sign',str(Path(d)/'key.pem'),str(msg)])
  v['signature']=base64.b64encode(sig).decode();write_json(name,v)
 def assert_watch(needle):assert needle in run('watch')
 a=read();assert a['stage']=='E0' and a['status']=='BLOCKED'
 print('T01 current state aligned with assignment')
 assert set(a['docs'])=={'AGENTS.md','PROJECT_STATE.md','NEXT_TASK.md','CONTEXT_INDEX.md','SESSION_CHECKPOINT.md','MEMORY.md','ROADMAP.md','QUALITY.md','SUPERVISOR.md','BLOCKERS.md','INTEGRATION_STATUS.md'}
 assert '## E0 ' in a['docs']['ROADMAP.md'] and '## E1 ' not in a['docs']['ROADMAP.md']
 print('T02 complete selective context, roadmap section only')
 proof(0,'ACTIVE','result','active.json')
 args=['write',k,'Work',0,'ACTIVE','result','active.json','resume']
 # concurrent processes from same revision, exactly one winner
 procs=[sp.Popen([sys.executable,'state.py',*map(str,args)],stdout=sp.PIPE,stderr=sp.PIPE) for _ in range(2)]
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
 sp.run(['openssl','genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:2048','-out',str(Path(d)/'key.pem')],capture_output=True,check=True)
 sp.run(['openssl','pkey','-in',str(Path(d)/'key.pem'),'-pubout','-out',str(Path(d)/'pub.pem')],capture_output=True,check=True)
 trust=Path(d)/'trust.json';trust.write_text(json.dumps({'Independent-test-QA':str(Path(d)/'pub.pem'),'Work':str(Path(d)/'pub.pem')}))
 os.environ.pop('PNL_QA_TRUST',None)
 review(1,'PASS')
 run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json',fail=True)
 assert_watch(k)
 os.environ['PNL_QA_TRUST']=str(trust)
 review(1,'PASS',reviewer='Work')
 run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json',fail=True)
 assert_watch(k)
 review(1,'PASS')
 forged=json.loads(Path('review.json').read_text());forged['signature']=base64.b64encode(b'forged').decode();write_json('review.json',forged)
 run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json',fail=True)
 assert_watch(k)
 review(1,'PASS')
 run('write',k,'Work',1,'PASS','ok','proof.json','stop','review.json')
 assert k not in run('watch')
 print('T06 unrelated proof, no trust, self-review and forged signature rejected; fixture signed approval alone closes')
 run('read','dependent','DATA',fail=True)
 Path('BLOCKERS.md').write_text('corrupted unrelated evidence')
 assert read('independent')['status']=='BLOCKED'
 assert 'hold' in run('watch') and 'independent' in run('watch')
 print('T07 dependency and corrupt-record isolation')
 run(*args,fail=True);assert read()['rev']==2
 print('T08 stale local revision rejected')
 assert read()['status']=='PASS'
 print('T09 offline read without NotebookLM')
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

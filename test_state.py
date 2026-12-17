import subprocess as sp, tempfile, shutil, json, os, sys
from pathlib import Path
src=Path(__file__).resolve().parent
def run(*a,fail=False):
 r=sp.run([sys.executable,'state.py',*map(str,a)],capture_output=True,text=True)
 assert (r.returncode==0)!=fail,(a,r.stderr)
 return r.stdout
with tempfile.TemporaryDirectory() as d:
 os.chdir(d)
 for f in ['state.py','tasks.json','DATA.md','INTEGRATION_STATUS.md','BLOCKERS.md']:shutil.copy(src/f,d)
 k='PNL-APP-003'
 def read():return json.loads(run('read',k,'Work'))
 data=json.loads(Path("tasks.json").read_text())
 # Próby dotyczą lokalnej rewizji zerowej, niezależnej od numeru w main.
 data[k]["rev"]=0
 data["hold"]=dict(data[k])
 data["PNL-APP-005"]=dict(data[k],owner="DATA",module="DATA",deps=["hold"])
 Path("tasks.json").write_text(json.dumps(data))
 a=read()
 assert a['stage']=='E0' and a['status']=='BLOCKED'
 print('T01 E0 BLOCKED')
 assert set(a['docs'])=={'BLOCKERS.md','INTEGRATION_STATUS.md'}
 print('T02 only two sources')
 Path('proof').write_text('sample result')
 args=['write',k,'Work',0,'ACTIVE','result','proof','resume']
 run(*args)
 print('T03 checkpoint written')
 assert read()['next']=='resume'
 print('T04 new process resumed')
 run('write',k,'Other',1,*args[4:],fail=True)
 assert read()['rev']==1
 print('T05 other writer denied')
 run('write',k,'Work',1,'PASS','ok','proof','stop',fail=True)
 assert k in run('watch')
 Path('review').write_text('QA accepted sample')
 run('write',k,'Work',1,'PASS','ok','proof','stop','review')
 assert k not in run('watch')
 print('T06 review required, reminder removed')
 run('read','PNL-APP-005','DATA',fail=True)
 print('T07 blocked prerequisite')
 run(*args,fail=True)
 assert read()['rev']==2
 print('T08 stale revision rejected')
 assert read()['status']=='PASS'
 print('T09 offline read')
 Path('proof').write_text('changed')
 run('read',k,'Work',fail=True)
 print('T10 altered evidence rejected')

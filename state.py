import os,sys,json,fcntl,hashlib
from pathlib import Path
def check(ok):
 if not ok: raise SystemExit('BLOCKED: assignment, evidence, dependency or revision')
def digest(name):
 p=Path(name)
 check(not p.is_absolute() and Path.cwd() in p.resolve().parents and p.is_file() and p.stat().st_size>0)
 return hashlib.sha256(p.read_bytes()).hexdigest()
routes={'STATE':['BLOCKERS.md','INTEGRATION_STATUS.md'],'DATA':['DATA.md'],'GEO':['GEOFENCING.md'],'MAPS':['MAPS.md'],'QA':['QUALITY.md'],'CONTENT':['CONTENT_AUDIO.md'],'AUDIO':['CONTENT_AUDIO.md']}
cmd,*args=sys.argv[1:]
db=Path('tasks.json')
with open('.state.lock','a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 tasks=json.loads(db.read_text())
 for t in tasks.values():
  check(t['evidence'] and all(digest(n)==h for n,h in t['evidence'].items()))
  check(t['status']!='PASS' or len(t['evidence'])>=2)
 if cmd=='watch':
  for k,t in tasks.items():
   if t['status']!='PASS':print(k,t['rev'],t['status'],t['next'])
  sys.exit()
 k,actor,*rest=args
 t=tasks[k]
 check(all(tasks[d]['status']=='PASS' for d in t['deps']))
 if cmd=='read':
  check(actor==t['owner'])
  docs=routes[t['module']]+t.get('extra',{}).get(t['stage'],[])
  print(json.dumps(dict(t,TASK_ID=k,docs={n:Path(n).read_text() for n in docs}),ensure_ascii=False))
 else:
  rev,status,actual,proof,nxt,*review=rest
  check(cmd=='write' and actor=='Work' and int(rev)==t['rev'] and t['status']!='PASS')
  check(status in ('ACTIVE','PASS','FAIL','BLOCKED') and actual.strip() and nxt.strip())
  evidence={n:digest(n) for n in [proof]+review}
  check(status!='PASS' or len(set(evidence.values()))==2)
  t.update(rev=int(rev)+1,status=status,actual=actual,next=nxt,evidence=evidence)
  with open('.state.tmp','w') as f:
   json.dump(tasks,f,ensure_ascii=False,indent=2)
   f.flush()
   os.fsync(f.fileno())
  os.replace('.state.tmp',db)

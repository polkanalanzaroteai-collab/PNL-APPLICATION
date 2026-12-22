"""Local state controller; closed records require live GitHub QA evidence."""
import datetime as dt
import fcntl
import hashlib
import io, zipfile
import json
import os
from pathlib import Path
from html.parser import HTMLParser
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
    for name in [proof_name,*artifacts]:
        local=file_path(name).read_bytes()
        blob=hashlib.sha1(b'blob '+str(len(local)).encode()+b'\0'+local).hexdigest()
        for ref in dict.fromkeys((head,merge_sha,main_sha)):
            result=github_get('contents/'+urllib.parse.quote(name,safe='/')+'?ref='+ref)
            check(result.get('type')=='file' and result.get('sha')==blob,
                  'reviewed or canonical artifact differs from local evidence')
    # Confirm the reviewed source is in the reviewed result's ancestry.
    ancestry=github_get('compare/'+review['source_commit']+'...'+head)
    check(ancestry.get('status') in {'ahead','identical'},'reviewed source not ancestor')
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

def verify_solo_review(review, proof_name, proof):
    check(review['reviewer'].casefold() == 'grok' and proof['author'].casefold() != 'grok', 'independent Grok reviewer required')
    pr, head = review.get('pr'), review.get('reviewed_head')
    run_id, ci_id, art_id = (review.get(k) for k in ('review_run_id','ci_run_id','artifact_id'))
    check(all(type(x) is int and x>0 for x in (pr,run_id,ci_id,art_id)) and isinstance(head,str) and re.fullmatch(r'[0-9a-f]{40}',head), 'invalid solo evidence references')
    # Runtime owner pins, never read from candidate records. Only independently
    # audited immutable workflow revision and CI workflow blob may be trusted.
    trusted=os.environ.get('PNL_SOLO_QA_TRUSTED_SHA','')
    ci_blob=os.environ.get('PNL_SOLO_CI_WORKFLOW_BLOB','')
    consent=os.environ.get('PNL_SOLO_OWNER_ATTESTATION_SHA256','')
    check(re.fullmatch(r'[0-9a-f]{40}',trusted) and re.fullmatch(r'[0-9a-f]{40}',ci_blob) and re.fullmatch(r'[0-9a-f]{64}',consent),'trusted solo review/CI/owner pins unavailable')
    info=github_get(f'pulls/{pr}')
    check(info.get('merged') is True and info['base']['ref']=='main' and info['base']['repo']['full_name']==REPO and info['head']['repo']['full_name']==REPO and info['head']['sha']==head,'review not for merged canonical result')
    merge_sha=info.get('merge_commit_sha')
    main=github_get('branches/main')
    main_sha=main.get('commit',{}).get('sha')
    check(main.get('protected') is True and all(isinstance(s,str) and re.fullmatch(r'[0-9a-f]{40}',s) for s in (merge_sha,main_sha)), 'canonical protection or SHA unavailable')
    for before,after in ((merge_sha,main_sha),(review['source_commit'],head),(trusted,main_sha)):
        check(github_get('compare/'+before+'...'+after).get('status') in {'ahead','identical'},'merged/review/workflow ancestry mismatch')
    rules=github_get('rules/branches/main')
    check(isinstance(rules,list) and any(x.get('type')=='pull_request' for x in rules) and any(x.get('type')=='non_fast_forward' for x in rules) and any(x.get('type')=='deletion' for x in rules),'required branch protections unavailable')
    run=github_get(f'actions/runs/{run_id}')
    check(run.get('id')==run_id and run.get('workflow_id')==461170778 and run.get('path')=='.github/workflows/pnl-grok-auditor.yml' and run.get('event')=='workflow_dispatch' and run.get('head_branch')=='main' and run.get('head_sha')==trusted and run.get('run_attempt')==1 and run.get('status')=='completed' and run.get('conclusion')=='success' and run.get('head_repository',{}).get('full_name')==REPO,'untrusted Grok workflow run')
    ci=github_get(f'actions/runs/{ci_id}')
    ci_path='.github/workflows/pnl-b3-verification.yml'
    check(ci.get('id')==ci_id and ci.get('workflow_id')==461180132 and ci.get('path')==ci_path and ci.get('head_sha')==head and ci.get('event')=='pull_request' and ci.get('status')=='completed' and ci.get('conclusion')=='success' and ci.get('head_repository',{}).get('full_name')==REPO,'CI not successful on exact reviewed HEAD')
    check(github_get('contents/'+ci_path+'?ref='+head).get('sha')==ci_blob,'CI workflow not pinned')
    art=github_get(f'actions/artifacts/{art_id}')
    ar=art.get('workflow_run',{})
    check(art.get('id')==art_id and art.get('name')==f'pnl-grok-report-{run_id}-1' and art.get('expired') is False and ar.get('id')==run_id and ar.get('head_sha')==trusted,'artifact not for trusted review run')
    p=file_path(review['artifact_zip'])
    check(0<p.stat().st_size<=262144,'oversized review archive')
    raw=p.read_bytes()
    check(art.get('digest')=='sha256:'+hashlib.sha256(raw).hexdigest(),'artifact digest not authenticated by GitHub')
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            entries=z.infolist()
            check(len(entries)==1 and entries[0].filename=='grok-report.json' and 0<entries[0].file_size<=32768 and not entries[0].is_dir(),'invalid review archive')
            with z.open(entries[0]) as f: content=f.read(32769)
            check(len(content)<=32768,'oversized review JSON')
            report=json.loads(content)
    except (zipfile.BadZipFile,RuntimeError,ValueError,OSError) as exc:
        raise Invalid('invalid review archive') from exc
    bound={k:review[k] for k in ('TASK_ID','STEP_ID','revision','source_commit','decision','proof_sha256')}
    check(isinstance(report,dict) and report.get('mode')=='audit' and report.get('advisory_only') is True and report.get('model')=='grok-4.7' and report.get('STATUS')=='NO_ISSUE_FOUND' and report.get('omitted')==[] and report.get('FINDINGS')==[] and report.get('TASK_ID')==bound['TASK_ID'] and report.get('SHA')==head and report.get('PR')==pr and report.get('proof_binding')==bound,'independent Grok report missing exact accepted proof binding')
    owner={**bound,'PR':pr,'SHA':head,'review_run_id':run_id,'ci_run_id':ci_id,'artifact_id':art_id}
    check(hashlib.sha256(canonical(owner)).hexdigest()==consent,'owner exact-result attestation unavailable')
    for name in [proof_name,*proof['artifacts']]:
        local=file_path(name).read_bytes()
        blob=hashlib.sha1(b'blob '+str(len(local)).encode()+b'\0'+local).hexdigest()
        for ref in dict.fromkeys((head,merge_sha,main_sha)):
            result=github_get('contents/'+urllib.parse.quote(name,safe='/')+'?ref='+ref)
            check(result.get('type')=='file' and result.get('sha')==blob,'reviewed or canonical artifact differs from local evidence')
    check(github_get('branches/main').get('commit',{}).get('sha')==main_sha,'main changed during verification')

# Exact public GitHub fallback for merged PR metadata which loses its association.
# No token, cookies, external redirects, scripts or arbitrary URL input.
def public_ci_resource(run_id, suite=False):
    check(type(run_id) is int and run_id>0,'invalid public CI identifier')
    url=('https://api.github.com/repos/'+REPO+'/check-suites/'+str(run_id) if suite else
         'https://github.com/'+REPO+'/actions/runs/'+str(run_id))
    req=urllib.request.Request(url,headers={'Accept':'application/vnd.github+json' if suite else 'text/html',
                                           'Accept-Language':'en-US','User-Agent':'PNL-state-QA'})
    try:
        with urllib.request.build_opener(RejectRedirect()).open(req,timeout=15) as response:
            check(response.geturl()==url,'unexpected public CI redirect')
            want='application/json' if suite else 'text/html'
            check(response.headers.get_content_type()==want,'unexpected public CI content type')
            raw=response.read(2_000_001)
            check(len(raw)<=2_000_000,'oversized public CI evidence')
        return json.loads(raw) if suite else raw.decode('utf-8')
    except (OSError,ValueError) as exc: raise Invalid('public CI evidence unavailable') from exc

class RunSummaryParser(HTMLParser):
    VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(self,run_id):
        super().__init__(convert_charrefs=True)
        self.expected='/'+REPO+'/actions/runs/'+str(run_id)+'/summary_partial'
        self.roots=[]; self.stack=[]; self.bad=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if not self.stack:
            if tag!='div' or a.get('role')!='region' or a.get('aria-label')!='Workflow run summary' or a.get('data-url')!=self.expected:
                return
            node={'tag':tag,'a':a,'children':[],'text':[]}
            self.roots.append(node);self.stack.append(node);return
        if len(self.stack)>=128 or (tag=='div' and a.get('role')=='region'
             and a.get('aria-label')=='Workflow run summary' and a.get('data-url')==self.expected):
            self.bad=True;self.stack=[];return
        node={'tag':tag,'a':a,'children':[],'text':[]}
        self.stack[-1]['children'].append(node)
        if tag not in self.VOID:self.stack.append(node)
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in self.VOID:self.handle_endtag(tag)
    def handle_data(self,data):
        if self.stack:self.stack[-1]['text'].append(data)
    def handle_endtag(self,tag):
        if not self.stack or tag in self.VOID:return
        if self.stack[-1]['tag']!=tag:
            self.bad=True;self.stack=[];return
        self.stack.pop()

def summary_pr_link(html,run,pr,ref):
    parser=RunSummaryParser(run['id']);parser.feed(html);parser.close()
    if parser.bad or parser.stack or len(parser.roots)!=1:return False
    def walk(node):
        yield node
        for child in node['children']:yield from walk(child)
    def classes(node):return set(node['a'].get('class','').split())
    def txt(node):return ' '.join(' '.join(node['text']).split())
    nodes=list(walk(parser.roots[0]))
    markers=[n for n in nodes if n['tag']=='span' and {'mb-1','d-block','text-small','color-fg-muted'}<=classes(n)
             and txt(n)=='Triggered via pull request']
    if len(markers)!=1:return False
    times=[n for n in walk(markers[0]) if n['tag']=='relative-time']
    if len(times)!=1 or times[0]['a'].get('datetime')!=run.get('run_started_at'):return False
    columns=[n for n in nodes if n['tag']=='div' and 'col-triggered-content' in classes(n)]
    if len(columns)!=1:return False
    column=list(walk(columns[0]))
    opened=[n for n in column if n['tag']=='div' and {'d-flex','flex-items-baseline','color-fg-default','mr-1'}<=classes(n)
            and any(c['tag']=='span' and txt(c)=='opened' for c in n['children'])]
    anchors=[n for n in column if n['tag']=='a' and n['a'].get('data-hovercard-type')=='pull_request']
    if len(opened)!=1 or len(anchors)!=1 or not any(c is anchors[0] for c in opened[0]['children']):return False
    a=anchors[0];href='/'+REPO+'/pull/'+str(pr)
    if a['a'].get('href')!=href or a['a'].get('data-hovercard-url')!=href+'/hovercard' or txt(a)!='#'+str(pr):return False
    branch=[n for n in column if n['tag']=='a' and n['a'].get('title')==ref
            and n['a'].get('href')=='/'+REPO+'/tree/refs/heads/'+urllib.parse.quote(ref,safe='/') and txt(n)==ref]
    return len(branch)==1

def historical_ci_association(ci,info,pr,head):
    # This route is restricted to merged exact-head results. Direct or suite
    # nonempty but conflicting associations never reach it.
    check(info.get('merged') is True and info['head']['sha']==head and info['head']['repo']['full_name']==REPO
          and info['base']['repo']['full_name']==REPO and info['base']['ref']=='main'
          and ci.get('head_sha')==head and ci.get('event')=='pull_request' and ci.get('run_attempt')==1
          and ci.get('head_branch')==info['head']['ref'] and ci.get('display_title')==info.get('title'),
          'historical CI PR identity mismatch')
    try:
        created,start,end,merged=[dt.datetime.fromisoformat(x.replace('Z','+00:00')) for x in
             (info['created_at'],ci['run_started_at'],ci['updated_at'],info['merged_at'])]
    except (KeyError,ValueError,TypeError,AttributeError) as exc:raise Invalid('historical CI timestamps unavailable') from exc
    check(created<=start<=end<=merged,'historical CI timestamps inconsistent')
    if (pr,head,ci['id'])==(19,'284f2b47d258d3c9ae266cf5852f430beba08427',51070514250):
        prior=github_get('issues/comments/7952919126')
        prior_body=prior.get('body')
        check(prior.get('id')==7952919126 and prior.get('issue_url')=='https://api.github.com/repos/'+REPO+'/issues/19'
              and prior.get('user',{}).get('id')==338784376 and prior.get('author_association')=='OWNER'
              and prior.get('created_at')==prior.get('updated_at')=='2026-12-22T13:34:41Z'
              and isinstance(prior_body,str) and hashlib.sha256(prior_body.encode()).hexdigest()==
              'c30cf6cc8e27e54d482da6c2610598e5f23975babfb2d0b8f2b7abd47d903164',
              'premerge exact CI observation unavailable')
    associations=github_get('commits/'+head+'/pulls?per_page=100')
    check(isinstance(associations,list) and len(associations)==1,'historical commit PR ambiguous')
    item=associations[0]
    check(item.get('number')==pr and item.get('merged_at')==info['merged_at'] and item['head']['sha']==head
          and item['head']['ref']==info['head']['ref'] and item['head']['repo']['full_name']==REPO
          and item['base']['ref']=='main' and item['base']['repo']['full_name']==REPO,'historical commit PR mismatch')
    check(summary_pr_link(public_ci_resource(ci['id']),ci,pr,info['head']['ref']),
          'official run summary does not uniquely confirm exact PR')
    merge=github_get('git/commits/'+info['merge_commit_sha'])
    parents=merge.get('parents',[])
    check(merge.get('sha')==info['merge_commit_sha'] and len(parents)==2 and parents[1].get('sha')==head
          and re.fullmatch(r'[0-9a-f]{40}',str(parents[0].get('sha',''))),'historical terminal merge parents unavailable')
    return parents[0]['sha']

def ci_pr_base(ci,info,pr,head,allow_historical=False):
    associations=ci.get('pull_requests')
    check(isinstance(associations,list),'CI PR association unavailable')
    if not associations:
        suite_id=ci.get('check_suite_id')
        check(type(suite_id) is int and suite_id>0,'CI PR association unavailable')
        # Public merged PR metadata may be fetched without Checks permission;
        # use the exact public endpoint ONLY on explicitly authorized route.
        suite=public_ci_resource(suite_id,suite=True) if allow_historical and info.get('merged') is True else github_get(f'check-suites/{suite_id}')
        check(suite.get('id')==suite_id and suite.get('head_sha')==head
              and suite.get('repository',{}).get('full_name')==REPO,'CI check suite identity mismatch')
        associations=suite.get('pull_requests')
    check(isinstance(associations,list),'CI PR association unavailable')
    if not associations and allow_historical and info.get('merged') is True:
        return historical_ci_association(ci,info,pr,head)
    matched=[p for p in associations if isinstance(p,dict) and p.get('number')==pr
             and p.get('head',{}).get('sha')==head and p.get('base',{}).get('ref')=='main']
    check(len(matched)==1,'CI not associated with exact reviewed PR')
    return matched[0].get('base',{}).get('sha')

def verify_nopaid_review(review, proof_name, proof, stage):
    # B3-specific owner-authorized advisory review. The GitHub comment is the
    # owner's attested copy of an independent model's report, NOT its signature.
    check((stage,review['TASK_ID'],review['STEP_ID'])==('E0','PNL-APP-003','E0.1'),
          'no-paid review outside authorized B3 scope')
    reviewer=review['reviewer']
    check(reviewer in {'Security Audit','Gemini'} and proof['author'].casefold()!=reviewer.casefold(),
          'independent no-paid reviewer required')
    pr,head=review.get('pr'),review.get('reviewed_head')
    comment_id,ci_id=(review.get(k) for k in ('report_comment_id','ci_run_id'))
    check(all(type(x) is int and x>0 for x in (pr,comment_id,ci_id)) and isinstance(head,str)
          and re.fullmatch(r'[0-9a-f]{40}',head),'invalid no-paid evidence references')
    trusted=os.environ.get('PNL_SOLO_NOPAID_TRUSTED_SHA','')
    ci_blob=os.environ.get('PNL_SOLO_CI_WORKFLOW_BLOB','')
    report_sha=os.environ.get('PNL_SOLO_NOPAID_REPORT_SHA256','')
    consent=os.environ.get('PNL_SOLO_OWNER_ATTESTATION_SHA256','')
    owner_id=os.environ.get('PNL_SOLO_NOPAID_OWNER_ID','')
    check(all(re.fullmatch(r'[0-9a-f]{40}',x) for x in (trusted,ci_blob)) and
          all(re.fullmatch(r'[0-9a-f]{64}',x) for x in (report_sha,consent)) and
          re.fullmatch(r'[1-9][0-9]*',owner_id),'trusted no-paid review/CI/owner pins unavailable')
    info=github_get(f'pulls/{pr}')
    check(info.get('merged') is True and info['base']['ref']=='main' and info['base']['repo']['full_name']==REPO
          and info['head']['repo']['full_name']==REPO and info['head']['sha']==head,'review not for merged canonical result')
    merge_sha=info.get('merge_commit_sha')
    main=github_get('branches/main')
    main_sha=main.get('commit',{}).get('sha')
    check(main.get('protected') is True and all(isinstance(x,str) and re.fullmatch(r'[0-9a-f]{40}',x)
          for x in (merge_sha,main_sha)),'canonical protection or SHA unavailable')
    for before,after in ((merge_sha,main_sha),(review['source_commit'],head),(trusted,main_sha)):
        check(github_get('compare/'+before+'...'+after).get('status') in {'ahead','identical'},
              'merged/review/trusted-source ancestry mismatch')
    rules=github_get('rules/branches/main')
    check(isinstance(rules,list) and all(any(x.get('type')==kind for x in rules)
          for kind in ('pull_request','non_fast_forward','deletion')),'required branch protections unavailable')
    raw=Path(__file__).read_bytes()
    blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    for ref in dict.fromkeys((trusted,main_sha)):
        item=github_get('contents/state.py?ref='+ref)
        check(item.get('type')=='file' and item.get('sha')==blob,'trusted validator source changed')
    ci=github_get(f'actions/runs/{ci_id}')
    ci_path='.github/workflows/pnl-b3-verification.yml'
    check(ci.get('id')==ci_id and ci.get('workflow_id')==461180132 and ci.get('path')==ci_path
          and ci.get('head_sha')==head and ci.get('event')=='pull_request' and ci.get('status')=='completed'
          and ci.get('conclusion')=='success' and ci.get('head_repository',{}).get('full_name')==REPO,
          'CI not successful on exact reviewed HEAD')
    check(github_get('contents/'+ci_path+'?ref='+head).get('sha')==ci_blob,'CI workflow not pinned')
    # Historical public UI fallback is limited to this exact reviewed B3 proof.
    historical=(pr,head,ci_id,ci.get('check_suite_id'))==(19,'284f2b47d258d3c9ae266cf5852f430beba08427',51070514250,137978411650)
    ci_pr_base(ci,info,pr,head,allow_historical=historical)
    comment=github_get(f'issues/comments/{comment_id}')
    check(comment.get('id')==comment_id and comment.get('issue_url')=='https://api.github.com/repos/'+REPO+'/issues/'+str(pr)
          and comment.get('author_association')=='OWNER' and comment.get('user',{}).get('id')==int(owner_id),
          'review report not attested by trusted repository owner on this PR')
    body=comment.get('body')
    check(isinstance(body,str) and 0<len(body.encode())<=32768 and hashlib.sha256(body.encode()).hexdigest()==report_sha,
          'owner-pinned report digest mismatch')
    try: report=json.loads(body)
    except ValueError as exc: raise Invalid('invalid owner-attested review report') from exc
    bound={k:review[k] for k in ('TASK_ID','STEP_ID','revision','source_commit','decision','proof_sha256')}
    expected={**bound,'stage':stage,'PR':pr,'SHA':head,'reviewer':reviewer,
              'advisory_only':True,'STATUS':'NO_ISSUE_FOUND','FINDINGS':[],
              'artifacts':proof['artifacts']}
    check(isinstance(report,dict) and set(report)==set(expected)|{'review_source'} and
          report.get('advisory_only') is True and type(report.get('revision')) is int and type(report.get('PR')) is int
          and all(report.get(k)==v for k,v in expected.items()) and isinstance(report.get('review_source'),str)
          and bool(report['review_source'].strip()) and len(report['review_source'])<=500,
          'no-paid report not bound to exact proof and independent scope')
    owner={**bound,'stage':stage,'PR':pr,'SHA':head,'reviewer':reviewer,'report_sha256':report_sha,
           'report_comment_id':comment_id,'ci_run_id':ci_id,'owner_id':int(owner_id),'trusted_sha':trusted}
    check(hashlib.sha256(canonical(owner)).hexdigest()==consent,'owner exact-result attestation unavailable')
    for name in [proof_name,*proof['artifacts']]:
        local=file_path(name).read_bytes()
        blob=hashlib.sha1(b'blob '+str(len(local)).encode()+b'\0'+local).hexdigest()
        for ref in dict.fromkeys((head,merge_sha,main_sha)):
            result=github_get('contents/'+urllib.parse.quote(name,safe='/')+'?ref='+ref)
            check(result.get('type')=='file' and result.get('sha')==blob,'reviewed or canonical artifact differs from local evidence')
    check(github_get('branches/main').get('commit',{}).get('sha')==main_sha,'main changed during verification')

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
    if review.get('mode') == 'solo-grok-v1':
        verify_solo_review(review, proof_name, read_json(proof_name))
    elif review.get('mode') == 'solo-nopaid-v1':
        verify_nopaid_review(review, proof_name, read_json(proof_name), t['stage'])
    else:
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

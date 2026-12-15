"""Read-only vLLM issue discovery. Store metadata only, never issue bodies or credentials."""
import collections
import json
import re
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = 'repo:vllm-project/vllm is:issue is:open no:assignee -linked:pr'
SELECT = """number title state locked updatedAt authorAssociation author{login}
assignees(first:1){totalCount} labels(first:30){nodes{name}}
body
comments(first:40){totalCount nodes{author{login} authorAssociation url body}}
timelineItems(first:40,itemTypes:[CROSS_REFERENCED_EVENT,CONNECTED_EVENT]){
 totalCount nodes{
 ... on CrossReferencedEvent{ source { ... on PullRequest{url state} } }
 ... on ConnectedEvent{ subject { ... on PullRequest{url state} } }
 }}"""
QUERY = """query($q:String!,$cursor:String){
 search(query:$q, type:ISSUE, first:50, after:$cursor){
 issueCount pageInfo{hasNextPage endCursor}
 nodes{... on Issue{""" + SELECT + """}}}}"""
MEMBERS = {'MEMBER','COLLABORATOR','OWNER'}
INVITE = re.compile(r'welcome|go ahead|feel free|happy to review|appreciat|accept.*(?:PR\b|pull request)|please (?:open|send|submit|file|create|make|raise|do)|would love|sounds good|sgtm|lgtm|good idea|makes sense|contribut|help wanted|please help|looking for|anyone (?:interested|want)|open to|ready (?:for|to)|up for grabs|would be great|can someone|good first|欢迎|可以提',re.I)
CLAIM = re.compile(r'\bassign (?:me|this|it)|\b(?:i|we)\b.{0,45}\b(?:work|working|take|tackle|implement|pick|send|submit|fix|prepar|open|address|handle|investigat|claim|try|start|plan|draft|push|post|propos|wip|look into|interested|volunteer)|working on (?:this|it)|taking this|on it\b|我来|我想|正在|认领',re.I)
PR = re.compile(r'/pull/\d+|\b(?:pr|pull request)\s*(?:[:#-]|\d)|(?:opened|submitted|sent|raised|merged|created|my|existing|draft|pushed|landed|here.s)\b.{0,30}\b(?:pr|pull request)\b|diff --git|已提',re.I)

def api(query, **variables):
    cred = subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\n\n',capture_output=True,text=True,check=True)
    secret = dict(line.split('=',1) for line in cred.stdout.splitlines() if '=' in line)['password']
    request = urllib.request.Request('https://api.github.com/graphql',json.dumps(dict(query=query,variables=variables)).encode(),{'Authorization':'Bearer '+secret,'Content-Type':'application/json'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request,timeout=60) as response:
                data=json.load(response)
            if data.get('errors'):
                raise ValueError([e['message'][:250] for e in data['errors']])
            return data['data']
        except (OSError,ValueError):
            if attempt==3:
                raise
            time.sleep(2**attempt)

def classify(i):
    c=i['comments']
    t=i['timelineItems']
    labels=[x['name'] for x in i['labels']['nodes']]
    refs=[r['url'] for x in t['nodes'] if x for r in x.values() if r and r.get('url')]
    items=[i]+c['nodes']
    invites=[x.get('url','body') for x in items if x['authorAssociation'] in MEMBERS and INVITE.search(x['body'])]
    return dict(number=i['number'],title=i['title'],updated=i['updatedAt'],labels=labels,role=i['authorAssociation'],
        comments=c['totalCount'],checked=len(c['nodes']),events=t['totalCount'],complete=all(x['totalCount']==len(x['nodes']) for x in [c,t]),
        refs=refs,invites=invites,help=bool(set(labels)&{'good first issue','help wanted'}),
        claim=any(CLAIM.search(x['body']) for x in items),pr=any(PR.search(x['body']) for x in items),
        eligible=i['state']=='OPEN' and not i['locked'] and i['assignees']['totalCount']==0)

def run():
    rows={}
    for partition in ['created:>=2026-09-15','created:<2026-09-15']:
        cursor=None
        while True:
            result=api(QUERY,q=BASE+' '+partition+' sort:created-desc',cursor=cursor)['search']
            if result['issueCount']>1000:
                raise ValueError(result['issueCount'])
            for issue in result['nodes']:
                row=classify(issue)
                rows[row['number']]=row
            print(partition,result['issueCount'],len(rows),flush=True)
            (ROOT/'.cache').mkdir(exist_ok=True)
            (ROOT/'.cache/metadata.json').write_text(json.dumps(list(rows.values()),ensure_ascii=False,indent=1))
            if not result['pageInfo']['hasNextPage']:
                break
            cursor=result['pageInfo']['endCursor']
if __name__=='__main__':
    run()

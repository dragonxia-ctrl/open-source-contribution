"""Check the union of the three contribution routes using GitHub's read-only GraphQL API."""
import json
import subprocess
import time
from pathlib import Path
from urllib import request

ROOT = Path(__file__).resolve().parent
QUERIES = ['label:contributions-welcome', 'label:"New model"', 'author:dragonxia-ctrl label:triaged']
BASE = 'repo:huggingface/transformers is:issue is:open no:assignee '
FIELDS = """number title createdAt updatedAt state locked author{login}
assignees(first:1){totalCount} labels(first:50){nodes{name}}
comments(first:100){totalCount nodes{url author{login}}}
timelineItems(first:100,itemTypes:[CROSS_REFERENCED_EVENT,CONNECTED_EVENT]){
 totalCount nodes{
 ... on CrossReferencedEvent{source{... on PullRequest{url state title}}}
 ... on ConnectedEvent{subject{... on PullRequest{url state title}}}
 }}"""

def api(query, **variables):
    cred=subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\n\n',text=True,capture_output=True,check=True)
    token=dict(line.split('=',1) for line in cred.stdout.splitlines() if '=' in line)['password']
    req=request.Request('https://api.github.com/graphql',json.dumps(dict(query=query,variables=variables)).encode(),{'Authorization':'Bearer '+token,'Content-Type':'application/json'})
    for attempt in range(4):
        try:
            with request.urlopen(req,timeout=60) as resp:
                result=json.load(resp)
            if result.get('errors'):
                raise ValueError([e['message'][:180] for e in result['errors']])
            return result['data']
        except (OSError,ValueError):
            if attempt==3:
                raise
            time.sleep(2**attempt)

def summarize(i):
    timeline=i.pop('timelineItems')
    assert timeline['totalCount']==len(timeline['nodes'])
    assert i['comments']['totalCount']==len(i['comments']['nodes'])
    i['labels']=[x['name'] for x in i['labels']['nodes']]
    i['prs']=[v for event in timeline['nodes'] if event for v in event.values() if v and v.get('url')]
    i['assignees']=i['assignees']['totalCount']
    return i

def main():
    rows={}
    query='''query($q:String!,$cursor:String){
    search(query:$q,type:ISSUE,first:30,after:$cursor){
    issueCount pageInfo{endCursor hasNextPage} nodes{... on Issue{'''+FIELDS+'''}}}}'''
    for condition in QUERIES:
        cursor=None
        while True:
            data=api(query,q=BASE+condition+' sort:created-desc',cursor=cursor)['search']
            for i in data['nodes']:
                rows[i['number']]=summarize(i)
            print(condition,data['issueCount'],len(rows),flush=True)
            if not data['pageInfo']['hasNextPage']:
                break
            cursor=data['pageInfo']['endCursor']
    (ROOT/'timeline.json').write_text(json.dumps(list(rows.values()),ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    main()

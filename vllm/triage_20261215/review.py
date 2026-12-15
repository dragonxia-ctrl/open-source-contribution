"""Check the full set without PR cross references for additional invitations."""
import json
import re
from scan import ROOT, api, MEMBERS, INVITE
from collections import Counter
rows=json.loads((ROOT/'.cache/metadata.json').read_text())
ids=[r['number'] for r in rows if (not r['refs'] or r['invites']) and r['eligible']]
def query(numbers):
    pattern='''i%d: issue(number:%d){number authorAssociation body comments(first:100){totalCount nodes{url authorAssociation body author{login}}}}'''
    fields=' '.join(pattern%(n,n) for n in numbers)
    return api('query{repository(owner:"vllm-project",name:"vllm"){'+fields+'}}')['repository'].values()

def review():
    data={}
    for offset in range(0,len(ids),40):
        for i in query(ids[offset:offset+40]):
            c=i['comments']
            items=c['nodes']
            def signal(x):
                if x.get('author') and x['author']['login'].endswith('[bot]'):
                    return False
                return bool(INVITE.search(x['body']) or re.search(r'\b(?:prs?|patches|volunteers?|anyone|please|approved|green light|someone)\b',x['body'],re.I))
            data[i['number']]=dict(count=c['totalCount'],read=len(items),member=[x['url'] for x in items if x['authorAssociation'] in MEMBERS],
                matches=[x.get('url','body') for x in [i]+items if signal(x)])
        print(len(data),flush=True)
        (ROOT/'.cache/review.json').write_text(json.dumps(data,indent=1))
if __name__=='__main__':
    review()

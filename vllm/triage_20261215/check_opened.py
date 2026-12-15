"""Recheck the previous unlinked issues and collect opening dates, with no raw comment storage."""
import json
import re
from scan import ROOT, SELECT, api, classify

DATA = ROOT / '.cache'
FIELDS = 'createdAt ' + SELECT.replace('first:40','first:100')
SIGNALS = {
    'pr': r'\bPRs?\b|pull request|/pull/|\bpatch(?:es)?\b|\bdiff --git|\bcommit(?:ted)?\b|\bbranch\b|已提|提了|提交',
    'ref': r'#\d{3,}|/issues/\d+',
    'take': r"\b(?:i|we)\b.{0,55}\b(?:work|take|tackle|implement|pick|send|submit|fix|prepar|open|address|handle|investigat|claim|try|start|plan|draft|push|post|propos|wip|look into|interested|volunteer|help|contribut|grab|solv|chang|made|wrote|built|own)|\b(?:working on|assign|volunteer|interested in|on it|take this|looking into|i.ll|wip|ready to|in progress|pick this|claiming|can i|may i|let me|happy to|implementing|drafting|preparing)\b|我来|我想|正在|认领|我会|我可以|我打算|我在|在做",
    'fixed': r'\b(?:fixed|addressed|resolved|solved|landed|merged|duplicate|closed by|already (?:supports|implemented|exists|has)|no longer|workaround|reverted|disappeared)\b|已修复|已解决|修好了|已支持',
}
RX={k:re.compile(v,re.I) for k,v in SIGNALS.items()}

def row(i):
    x=classify(i)
    x['created']=i['createdAt']
    x['hits']={}
    x['people']=0
    for j,y in enumerate([i]+i['comments']['nodes']):
        if (y.get('author') or {}).get('login','').endswith('[bot]'):
            continue
        if j:
            x['people']+=1
        body=re.sub(r'<details>.*?</details>|\x60\x60\x60.*?\x60\x60\x60',' ',y['body'],flags=re.I|re.S)
        for key,pattern in RX.items():
            if pattern.search(body):
                x['hits'].setdefault(key,[]).append(j)
    return x

if __name__=='__main__':
    nums=[x['number'] for x in json.loads((DATA/'metadata.json').read_text()) if not x['refs']]
    dst=DATA/'opened.json'
    result={}
    for pos in range(0,len(nums),28):
        fields=' '.join('i%d:issue(number:%d){%s}'%(n,n,FIELDS) for n in nums[pos:pos+28])
        issues=api('query{repository(owner:"vllm-project",name:"vllm"){'+fields+'}}')['repository']
        for i in issues.values():
            if i:
                result[i['number']]=row(i)
        dst.write_text(json.dumps(list(result.values()),ensure_ascii=False))
        print(len(result),flush=True)

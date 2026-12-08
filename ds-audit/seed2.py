import json,urllib.request,base64,random
random.seed(2)
def cmd(language,command):
    rq=urllib.request.Request('http://127.0.0.1:2490/api/v1/command/audit',data=json.dumps({'language':language,'command':command}).encode(),method='POST')
    rq.add_header('Authorization','Basic '+base64.b64encode(b'root:playwithdata123').decode())
    return json.loads(urllib.request.urlopen(rq).read())
rids=[r['@rid'] for r in cmd('sql','select @rid from Item')['result']]
s=['begin;']+[f"create edge Related from {random.choice(rids)} to {random.choice(rids)};" for _ in range(400)]+['commit;']
cmd('sqlscript','\n'.join(s))
print(cmd('sql','select count(*) from Related')['result'])

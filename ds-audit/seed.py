import json,urllib.request,base64,random
random.seed(1)
def cmd(db,language,command):
    rq=urllib.request.Request(f'http://127.0.0.1:2490/api/v1/command/{db}',data=json.dumps({'language':language,'command':command}).encode(),method='POST')
    rq.add_header('Authorization','Basic '+base64.b64encode(b'root:playwithdata123').decode())
    return urllib.request.urlopen(rq).read()[:120]
urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:2490/api/v1/server',data=json.dumps({'command':'create database audit'}).encode(),method='POST',headers={'Authorization':'Basic '+base64.b64encode(b'root:playwithdata123').decode()}))
print(cmd('audit','sql','create vertex type Item'))
types=['STRING']*10+['INTEGER']*6+['DOUBLE']*4+['BOOLEAN']*2+['DATETIME']*2
for i,t in enumerate(types): cmd('audit','sql',f'create property Item.property_number_{i:02d} {t}')
print(cmd('audit','sql','create edge type Related'))
lines=['begin;']
for n in range(300):
    c={}
    for i,t in enumerate(types):
        k=f'property_number_{i:02d}'
        c[k]={'STRING':f'value {n} long descriptive text for column {i} of the audit sample','INTEGER':random.randint(0,10**6),'DOUBLE':round(random.random()*1000,4),'BOOLEAN':bool(n%2),'DATETIME':'2026-12-08 10:00:00'}[t]
    lines.append('insert into Item content '+json.dumps(c)+';')
lines.append('commit;')
print(cmd('audit','sqlscript','\n'.join(lines)))
print(cmd('audit','sql','select count(*) from Item'))
l2=['begin;']
for n in range(200): l2.append(f"create edge Related from (select from Item where property_number_06={0}) to (select from Item limit 1);") if False else None
print(cmd('audit','sqlscript',"let rows = select from Item limit 300;\nforeach ($a in $rows) { create edge Related from $a to (select from Item order by rand() limit 2); }"))
print(cmd('audit','sql','select count(*) from Related'))

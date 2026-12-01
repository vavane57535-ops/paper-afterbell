import json, urllib.request, time, sys
URL = 'http://127.0.0.1:7861/api'
def api(c):
    req = urllib.request.Request(URL, data=json.dumps(c).encode(), headers={'Authorization': 'Bearer test123', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=7200) as r: return json.loads(r.read())
for i in range(60):
    try:
        api({'cmd': 'info'}); break
    except Exception: time.sleep(1)
t = time.time()
print(api({'cmd': 'project.open', 'args': {'path': '/home/claude/work/fight4/film4.srush'}})['ok'])
r = api({'cmd': 'export.video', 'args': {'out': '/home/claude/work/fight4/raw4.mp4', 'format': 'mp4', 'scale': 4, 'audio': True, 'quality': 'high'}})
print(json.dumps(r)[:400]); print('seconds', round(time.time() - t))

import json,re,sys,subprocess,html
def search(term):
    s=subprocess.run(['curl','-s','-A','Mozilla/5.0',f'https://mixkit.co/free-stock-video/{term}/'],capture_output=True,text=True).stdout
    out=[]
    for m in re.finditer(r'<script type="application/ld\+json"[^>]*>(.*?)</script>',s,re.S):
        try: j=json.loads(m.group(1))
        except Exception: continue
        def walk(o):
            if isinstance(o,dict):
                if o.get('@type')=='VideoObject' and o.get('contentUrl'): out.append(dict(name=html.unescape(o.get('name','')),url=o['contentUrl'],thumb=o.get('thumbnailUrl'),dur=o.get('duration'),lic=o.get('license')))
                for v in o.values(): walk(v)
            elif isinstance(o,list):
                for v in o: walk(v)
        walk(j)
    return out
if __name__=='__main__':
    for t in sys.argv[1:]:
        r=search(t);print('==',t,len(r))
        for x in r[:12]: print('  ',x['url'].split('/')[4],x['dur'],x['name'][:70])

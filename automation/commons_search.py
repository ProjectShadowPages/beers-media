import sys, json, urllib.parse, subprocess, re
UA="winners-media/1.0 (projectshadowpages@gmail.com)"
def api(params):
    u="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode({**params,"format":"json"})
    import time
    for k in range(5):
        o=subprocess.run(["curl","-s","-A",UA,u],capture_output=True,text=True).stdout
        try: return json.loads(o)
        except Exception: time.sleep(4+4*k)
    raise SystemExit("api failed")
q=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 8
r=api({"action":"query","generator":"search","gsrsearch":q+" filetype:bitmap","gsrnamespace":6,"gsrlimit":n,"prop":"imageinfo","iiprop":"extmetadata|size","iiextmetadatafilter":"LicenseShortName|Artist|Credit"})
for p in sorted(r.get("query",{}).get("pages",{}).values(), key=lambda x:x.get("index",0)):
    ii=p["imageinfo"][0]; m=ii.get("extmetadata",{})
    art=re.sub("<[^>]+>","",m.get("Artist",{}).get("value",""))[:60]
    print(f'{p["title"][5:]} | {ii["width"]}x{ii["height"]} | {m.get("LicenseShortName",{}).get("value","?")} | {art}')

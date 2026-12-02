import urllib.request, re, json
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept-Language":"sv-SE,sv;q=0.9"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode("utf-8","replace")
b=get("https://www.outnorth.se/search?q=skidjacka%20herr")
for ld in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>',b,re.S)[:3]: print("LD:",ld[:1200])
for m in re.findall(r'.{150}"(?:price|salePrice|originalPrice|listPrice)".{150}',b)[:6]: print("OUT:",m)
print("OUTURLS", re.findall(r'href="(/[^"]*skid[^"]*)"',b)[:15])
b=get("https://www.xxl.se/search?query=skidjacka%20herr&sort=price-asc")
nd=json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',b,re.S).group(1))
found=[]
def walk(o,p):
    if len(found)>2: return
    if isinstance(o,dict):
        if any("price" in k.lower() for k in o) and any(k in o for k in ("name","title","brand")):
            found.append((p,json.dumps(o,ensure_ascii=False)[:1500])); return
        for k,v in o.items(): walk(v,p+"."+k)
    elif isinstance(o,list):
        for i,v in enumerate(o[:50]): walk(v,p+f"[{i}]")
walk(nd,"")
for p,s in found: print("XXL",p,"\n",s)

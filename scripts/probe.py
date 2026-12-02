import urllib.request, re, json
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept-Language":"sv-SE,sv;q=0.9"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode("utf-8","replace")
for u in ["https://www.outnorth.se/herr/klader/jackor/skidjackor","https://www.outnorth.se/skidjackor-herr","https://www.outnorth.se/herr/skidjackor","https://www.outnorth.se/kategori/skidjackor","https://www.outnorth.com/se/herr/klader/jackor/skidjackor","https://www.outnorth.com/se/search?q=skidjacka"]:
    try: b=get(u); print("PROBE",u,len(b), b.count('"showRedPrice"'))
    except Exception as e: print("PROBE",u,"ERR",e)
b=get("https://www.outnorth.se/search?q=skidjacka")
i=b.find('"price":{"current"')
# walk back to find enclosing object start roughly; print 2500 chars before price stripped of description
seg=b[max(0,i-3000):i+600]
for k in ["name","title","url","brand","slug","categories","href","path"]:
    print("KEY",k, re.findall(r'"%s":("[^"]{0,120}"|\{[^{}]{0,200}\})'%k, seg)[-3:])
print("HREFS",sorted(set(re.findall(r'href="(https://www\.outnorth\.[^"]+|/[a-z0-9\-/]+)"',b)))[:60])
try:
    b=get("https://www.xxl.se/search?query=skidjacka%20herr&sort=price-asc")
    m=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',b,re.S); print("XXLND",bool(m),len(m.group(1)) if m else 0)
    nd=json.loads(m.group(1)); s=json.dumps(nd,ensure_ascii=False)
    j=s.find('rice'); print("XXLSNIP", s[max(0,j-1500):j+800])
except Exception as e: print("XXLERR",e)

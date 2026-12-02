import urllib.request, re, json, uuid
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept-Language":"sv-SE,sv;q=0.9"}
def get(u,h=UA): return urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=30).read().decode("utf-8","replace")
k=str(uuid.uuid4())
for u in [f"https://wae24fd27.elevate-api.cloud/api/storefront/v3/queries/search-page?market=SE&locale=sv-SE&customerKey={k}&sessionKey={k}&touchpoint=desktop&q=skidjacka%20herr&limit=5",
          f"https://wae24fd27.elevate-api.cloud/api/storefront/v3/queries/landing-page?market=SE&locale=sv-SE&customerKey={k}&sessionKey={k}&touchpoint=desktop&pageReference=/c/skidjackor&limit=5"]:
    try: b=get(u); print("ELEV",u[:90],len(b)); print("ELEVBODY",b[:3000])
    except Exception as e:
        try: print("ELEV",u[:90],"ERR",e,e.read()[:300])
        except Exception: print("ELEV ERR",e)
b=get("https://www.xxl.se/search?query=skidjacka%20herr")
print("XXLLINKS",sorted(set(re.findall(r'href="(/[^"]*skidjack[^"]*)"',b)))[:20])
i=b.find('"salesPrice"'); i=i if i>0 else b.find('"price"')
print("XXLPRICE",b[max(0,i-1200):i+600])

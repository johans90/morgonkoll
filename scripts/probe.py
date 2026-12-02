import urllib.request, re, json
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept-Language":"sv-SE,sv;q=0.9"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode("utf-8","replace")
b=get("https://www.outnorth.com/se/herr/herrklader")
print("CATS",sorted(set(re.findall(r'"url":"(/se/herr/herrklader/[^"]*jack[^"]*)","name":"([^"]+)","productCount":(\d+)',b))))
for u in ["https://www.outnorth.com/se/herr/herrklader/herrjackor/skidjackor-herr","https://www.outnorth.com/se/herr/herrklader/herrjackor/skidjackor-herr?sort=price_asc","https://www.outnorth.com/se/kampanjer/outlet"]:
    try:
        b=get(u); ps=re.findall(r'"displayName":"([^"]+)".{0,3000}?"price":\{"current":\{"inclVat":([\d.]+).{0,80}?"regular":\{"inclVat":([\d.]+)',b,re.S)
        print("PAGE",u,len(b),len(ps),ps[:6])
    except Exception as e: print("PAGE",u,"ERR",e)

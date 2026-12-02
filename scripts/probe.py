import urllib.request, re, json
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept-Language":"sv-SE,sv;q=0.9"}
b=urllib.request.urlopen(urllib.request.Request("https://www.outnorth.se/herr/skidjackor",headers=UA),timeout=30).read().decode("utf-8","replace")
i=b.find('"price":{"current"')
seg=b[max(0,i-6000):i+900]
seg=re.sub(r'"(?:description|longDescription|body)":\[.*?\]\}?\]','"DESC":0',seg,flags=re.S)
print("SEG",seg[-4000:].replace("\n"," "))
print("HREFPROD",re.findall(r'href="(/se/[^"]+)"',b)[40:70])
print("COUNT", len(re.findall(r'"showRedPrice":true',b)))

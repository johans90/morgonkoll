import urllib.request, re, sys
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept-Language":"sv-SE,sv;q=0.9"}
urls=["https://www.prisjakt.nu/search?search=skidjacka%20herr",
"https://www.prisjakt.nu/c/skidjackor",
"https://www.pricerunner.se/results?q=skidjacka%20herr",
"https://www.pricerunner.se/se/api/search-compare-gateway/public/search/suggest/SE?q=skidjacka",
"https://www.outnorth.se/search?q=skidjacka%20herr",
"https://www.addnature.com/sv/search?q=skidjacka",
"https://www.xxl.se/search?query=skidjacka%20herr&sort=price-asc",
"https://www.sportamore.com/sv-se/search?q=skidjacka"]
for u in urls:
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30); b=r.read().decode("utf-8","replace")
        print("==",u,r.status,len(b),"NEXT" if "__NEXT_DATA__" in b else "", "LD" if "application/ld+json" in b else "")
        for m in re.findall(r'.{60}(?:\d[\d ]{2,5}(?:,-| kr|&nbsp;kr|:-)).{30}',b)[:5]: print("   ",m.replace("\n"," "))
    except Exception as e: print("==",u,"ERR",e)

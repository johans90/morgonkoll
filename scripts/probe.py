import urllib.request,re
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept-Language":"sv-SE,sv;q=0.9"}
for u in ["https://temadagar.se/3-december/","https://temadagar.se/4-oktober/"]:
    b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode("utf-8","replace")
    print("TD",u,len(b))
    i=b.find("<main"); i=i if i>0 else b.find('id="content"')
    body=re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>","",b[i:],flags=re.S)
    body=re.sub(r"\s+"," ",body)
    print("TDHTML",body[:6000])

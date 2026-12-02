import json,sys,urllib.parse,uuid
sys.path.insert(0,"scripts")
src=open("scripts/fetch_data.py").read(); ns={}; exec(src[:src.index("result = {")],ns)
key=str(uuid.uuid4())
for skip in (0,100):
    q=urllib.parse.urlencode({"market":"SE","locale":"sv-SE","customerKey":key,"sessionKey":key,"touchpoint":"desktop","q":"skidjacka herr","limit":100,"skip":skip})
    d=json.loads(ns["get"]("https://wae24fd27.elevate-api.cloud/api/storefront/v3/queries/search-page?"+q))
    pl=d.get("primaryList") or {}
    print("XX skip",skip,"keys",list(pl.keys()),"total",pl.get("totalHits"),"groups",len(pl.get("productGroups") or []))
    for g in (pl.get("productGroups") or [])[:40]:
        p=g["products"][0]; print("XX  ",p.get("inStock"),p.get("sellingPrice"),p.get("listPrice"),p.get("brand"),p.get("title"))

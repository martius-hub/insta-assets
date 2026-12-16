import json,sys,urllib.request,urllib.parse
H={"AIC-User-Agent":"martius-art (hello@martius.kr)"}
q=sys.argv[1]
p={"q":q,"limit":40,"query[bool][must][0][term][is_public_domain]":"true","query[bool][must][1][term][artwork_type_title.keyword]":"Painting","fields":"id,title,artist_title,date_display,image_id,description"}
u="https://api.artic.edu/api/v1/artworks/search?"+urllib.parse.urlencode(p)
r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H)))
for a in r["data"]:
    d=(a.get("description") or "")
    if len(d)>600 and a["image_id"]: print(a["id"],a["title"],"|",a["artist_title"],a["date_display"],len(d))

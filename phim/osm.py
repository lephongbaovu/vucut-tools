import urllib.request,urllib.parse,json
q='''[out:json][timeout:170][bbox:12.50,107.90,12.88,108.32];(way["highway"~"^(motorway|trunk|primary|secondary|tertiary|construction|proposed|motorway_link|trunk_link|primary_link)$"];way["aeroway"];way["railway"];way["highway"]["name"~"Võ Nguyên Giáp|Đông Tây|tránh"];way["natural"="water"]["name"];);out tags geom;'''
r=urllib.request.urlopen('https://maps.mail.ru/osm/tools/overpass/api/interpreter',urllib.parse.urlencode({'data':q}).encode(),timeout=200).read(); open('/root/w3/osm.json','wb').write(r)
d=json.loads(r)['elements']; from collections import Counter; C=Counter()
for e in d:
    t=e['tags']; n=len(e['geometry'])
    C[(t.get('highway') or t.get('aeroway') or t.get('railway') or 'nuoc',t.get('ref',''),t.get('name',''),t.get('construction') or t.get('proposed') or '')]+=n
for k,v in sorted(C.items()):
    if k[1] or k[2] or k[0] in('construction','proposed','runway','terminal'): print(k,v)

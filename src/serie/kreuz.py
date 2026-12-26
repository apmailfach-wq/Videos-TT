import json,sys,glob,itertools
L=[(json.load(open(f))) for f in sorted(glob.glob(sys.argv[1]+'/*.json'))]
d={}
for j in L:
    for n,v in j.get('cross',[]): d.setdefault(n,[]).append((round(j['t'],2),v))
for n,v in d.items(): print(n,len(v),v[:40])
print(len(L),'Bilder geprueft')

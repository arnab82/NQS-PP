import re, numpy as np
s=open(__import__("sys").argv[1]).read()
body=s[s.index("</defs>"):]
def nums(d): return [float(x) for x in re.findall(r'-?\d+\.?\d*(?:e-?\d+)?', d)]
R=[]
for a in re.findall(r'<path ([^>]*)/>', body):
    d=re.search(r' d="([^"]+)"',' '+a); st=re.search(r'stroke="([^"]+)"',a); tr=re.search(r'transform="matrix\(([^)]+)\)"',a)
    if not d: continue
    v=nums(d.group(1)); xs=np.array(v[0::2]); ys=np.array(v[1::2])
    if tr:
        m=[float(x) for x in tr.group(1).replace(',',' ').split()]; X=m[0]*xs+m[2]*ys+m[4]; Y=m[1]*xs+m[3]*ys+m[5]
    else: X,Y=xs,ys
    R.append(dict(stroke=st.group(1) if st else 'none', x0=X.min(),x1=X.max(),y0=Y.min(),y1=Y.max(), curve='C' in d.group(1)))
blk=[r for r in R if r['stroke'].startswith('rgb(0%, 0%')]
hx=[r for r in blk if abs(r['x1']-r['x0']-101.5)<0.5 and r['y1']-r['y0']<0.05]     # horizontal frame edges
vy=[r for r in blk if abs(r['y1']-r['y0']-62.7)<0.5 and r['x1']-r['x0']<0.05]     # vertical frame edges
lefts=sorted(set(round(r['x0'],1) for r in hx)); print("frame x-left values:", lefts)
tops=sorted(set(round(r['y0'],1) for r in hx)); print("horizontal frame y values:", tops)
panels=[]
for xl in lefts:
    ys=sorted(set(round(r['y0'],1) for r in hx if abs(r['x0']-xl)<0.6))
    for i in range(0,len(ys)-1,2):
        panels.append((xl, xl+101.5, ys[i], ys[i+1]))
print(len(panels)); [print(p) for p in panels]
mk=[r for r in blk if abs(r['x1']-r['x0']-2.9)<0.2 and abs(r['y1']-r['y0']-2.9)<0.2]
ticks_v=[r for r in blk if r['x1']-r['x0']<0.05 and 0.6<r['y1']-r['y0']<1.0]
ticks_h=[r for r in blk if r['y1']-r['y0']<0.05 and 0.5<r['x1']-r['x0']<1.0]
import json
json.dump(dict(panels=panels, mk=[(r['x0']+1.45,r['y0']+1.45,r['curve']) for r in mk],
               tv=[((r['x0']+r['x1'])/2,r['y0'],r['y1']) for r in ticks_v], th=[(r['x0'],r['x1'],(r['y0']+r['y1'])/2) for r in ticks_h]),
          open(__import__("sys").argv[2],"w"))

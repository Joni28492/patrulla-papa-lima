import xml.etree.ElementTree as ET, math, json
r=ET.parse('osm/map.osm').getroot(); b=r.find('bounds').attrib
minlat,minlon,maxlat,maxlon=(float(b[k]) for k in('minlat','minlon','maxlat','maxlon'))
PPM=2.0; kx=math.cos(math.radians((minlat+maxlat)/2))*111320*PPM; ky=110540*PPM
W=int((maxlon-minlon)*kx); H=int((maxlat-minlat)*ky); out=[]
for n in r.findall('node'):
    t={x.get('k'):x.get('v') for x in n.findall('tag')}
    x=(float(n.get('lon'))-minlon)*kx; y=(maxlat-float(n.get('lat')))*ky
    if not(0<x<W and 0<y<H): continue
    k=None
    if t.get('highway')=='give_way' or t.get('traffic_sign')=='ES:R1': k='ceda_paso'
    elif t.get('highway')=='stop' or t.get('traffic_sign')=='ES:R2': k='stop'
    elif t.get('highway')=='traffic_signals' or t.get('crossing')=='traffic_signals': k='semaforo'
    elif t.get('crossing') in ('uncontrolled','marked','zebra'): k='paso_peatones'
    if k: out.append([k,round(x),round(y)])
# snap each sign onto the (simplified) street network; drop those far from any street
rw=json.load(open('osm/roads.json'))
def near(x,y):
    best=None;bd=1e9
    for r in rw:
        for (x0,y0),(x1,y1) in zip(r['p'],r['p'][1:]):
            dx,dy=x1-x0,y1-y0;L2=dx*dx+dy*dy or 1;t=max(0,min(1,((x-x0)*dx+(y-y0)*dy)/L2));px,py=x0+dx*t,y0+dy*t;d=(px-x)**2+(py-y)**2
            if d<bd:bd=d;best=(px,py,r['w'],dx,dy)
    return best,bd**.5
res=[]
for k,x,y in out:
    b_,d_=near(x,y)
    if d_>36:continue
    px,py,w,dx,dy=b_;L=(dx*dx+dy*dy)**.5 or 1
    if k in('paso_peatones',):res.append([k,round(px),round(py)])
    else:res.append([k,round(px-dy/L*(w+5)),round(py+dx/L*(w+5))])
out=res
d=json.load(open('osm/data.json')); d['signs']=out; json.dump(d,open('osm/data.json','w'),ensure_ascii=False,separators=(',',':'))
print('signs',len(out))

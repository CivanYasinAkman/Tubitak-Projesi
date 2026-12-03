import csv,re,json,numpy as np,geopandas as gpd
from shapely.geometry import shape,Point
from shapely.ops import transform as stf
SP='/tmp/claude-0/-home-claude/55967121-9eba-5e56-9560-a2bd81170163/scratchpad/'
rows=[l.strip().split(',') for l in open(SP+'geo/marmara_syb.points') if l[0] not in '#m' and l.strip()]
rows=[[float(x) for x in r] for r in rows if r[4]=='1']
a=np.array(rows);S=a[:,2:4];T=a[:,0:2]
C=np.linalg.lstsq(np.c_[S,np.ones(len(S))],T,rcond=None)[0]
print('n GCP',len(a),'scale',np.hypot(*C[0]),np.hypot(*C[1]),'rot',np.degrees(np.arctan2(C[0,1],C[0,0])))
def tf(x,y,z=None):
    x=np.asarray(x);y=np.asarray(y);P=np.c_[x,-y,np.ones_like(x)]@C
    return P[:,0],P[:,1]
gj=json.load(open(SP+'syb/syb_pixel.geojson'))
recs=[]
for f in gj['features']:
    g=stf(tf,shape(f['geometry']));recs.append({'SYB':f['properties']['SYB'],'geometry':g})
gdf=gpd.GeoDataFrame(recs,crs=3857)
gdf['geometry']=gdf.buffer(0)
gdf.to_file(SP+'geo/marmara_syb_3857.gpkg',layer='syb',driver='GPKG')
g4=gdf.to_crs(4326);g4.to_file(SP+'geo/marmara_syb_4326.geojson',driver='GeoJSON')
print(gdf.SYB.tolist())
# stations
L=open(SP+'b2018.txt').read().split('\n')
num=[i for i,l in enumerate(L) if re.match(r'^\s{4,}\d{1,3}\s{2,}\S+',l) and 430<i<860]
co=re.compile(r'(\d+)°\s*(\d+)\'\s*(\d+)"\s+(\d+)°\s*(\d+)\'\s*(\d+)"')
st=[]
for s in num:
    m=re.match(r'^\s+(\d{1,3})\s+(\S+)',L[s]);k=int(m.group(1));code=m.group(2)
    mr=None;pts=[]
    for i in (s-1,s,s+1):
        for t in re.findall(r'MRM\s?\d+(?:/\d+)?|MAU\s?\d',L[i]):mr=t.replace(' ','')
        for c in co.finditer(L[i]):
            d=[float(x) for x in c.groups()];pts.append((d[3]+d[4]/60+d[5]/3600,d[0]+d[1]/60+d[2]/3600))
    st.append((k,code,mr,pts))
import pyproj
tr=pyproj.Transformer.from_crs(4326,3857,always_xy=True)
res=[];ok=0;tot=0
for k,code,mr,pts in st:
    if not mr or not mr.startswith('MRM'):continue
    for lon,lat in pts:
        X,Y=tr.transform(lon,lat);p=Point(X,Y)
        hit=[r.SYB for r in gdf.itertuples() if r.geometry.contains(p)]
        d=gdf.distance(p);near=gdf.SYB[d.idxmin()];dm=d.min()
        want=mr.split('/')[0].replace('MRM','MRM')
        want=['MRM%02d'%int(x) for x in re.findall(r'\d+',mr)]
        right=any(h in want or h.startswith(w) for h in hit for w in want)
        tot+=1;ok+=right
        res.append((k,code,mr,round(lon,4),round(lat,4),hit,near,round(dm/1000*0.757,2),right))
for r in res:print(r)
print('correct',ok,'of',tot)
print('=== distance to labeled SYB ===')
skip={24,47,28}
d_all=[];strict=0;n=0;bad=[]
for k,code,mr,pts in st:
    if not mr or not mr.startswith('MRM') or k in skip:continue
    want=['MRM%02d'%int(x) for x in re.findall(r'\d+',mr)]
    sub=gdf[[any(s.startswith(w) for w in want) for s in gdf.SYB]]
    for lon,lat in pts:
        X,Y=tr.transform(lon,lat);p=Point(X,Y)
        dm=sub.distance(p).min()/1000*0.757
        n+=1;d_all.append(dm);strict+=dm==0
        if dm>0.5:bad.append((k,code,mr,round(dm,2)))
d=np.array(d_all)
print('n',n,'inside',strict,'<=0.5km',(d<=0.5).sum(),'<=1km',(d<=1).sum(),'max',d.max().round(2))
print(bad)

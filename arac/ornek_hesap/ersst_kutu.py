import netCDF4 as nc, numpy as np, json, sys
d=nc.Dataset(sys.argv[1]); t=d['time']; dates=nc.num2date(t[:],t.units)
lat=d['lat'][:]; lon=d['lon'][:]; sst=d['sst'][:]
yrs=np.array([x.year for x in dates]); mon=np.array([x.month for x in dates])
w=np.cos(np.deg2rad(lat))[:,None]*np.ones((1,len(lon)))
def box(la0,la1,lo0,lo1):
    lo=np.where((lon>=lo0%360)&(lon<=lo1%360))[0] if lo0%360<=lo1%360 else np.where((lon>=lo0%360)|(lon<=lo1%360))[0]
    la=np.where((lat>=la0)&(lat<=la1))[0]
    x=sst[:,la][:,:,lo]; ww=w[la][:,lo]
    m=~np.ma.getmaskarray(x); xv=np.ma.filled(x,0)
    return (xv*ww*m).sum((1,2))/(ww*m).sum((1,2)), int(m[0].sum())
glob,ng=box(-60,60,0,359.9)
spg,ns=box(46,61,-54,-20)
nea,nn=box(48,60,-15,-2)   # Ireland/UK shelf
def ann(s):
    out={}
    for y in range(1870,2027):
        k=(yrs==y)
        if k.sum()==12 or y==2026: out[y]=float(s[k].mean())
    return out,int(((yrs==2026)).sum())
G,n26=ann(glob); S,_=ann(spg); N,_=ann(nea)
base=lambda A:np.mean([A[y] for y in range(1991,2021)])
res={'n_months_2026':n26,'cells':[ng,ns,nn],'last':str(dates[-1])}
yy=list(range(1870,2027))
res['glob']=[round(G[y]-base(G),3) for y in yy]
res['spg']=[round(S[y]-base(S),3) for y in yy]
res['nea']=[round(N[y]-base(N),3) for y in yy]
res['idx']=[round((S[y]-G[y])-(np.mean([S[z]-G[z] for z in range(1870,1900)])),3) for y in yy]
json.dump(res,open('sonuc.json','w'))
a=np.array(res['idx'][:-1]); x=np.array(yy[:-1])
print(res['last'],n26,res['cells'])
for p in [(1870,2025),(1900,2025),(1950,2025),(1980,2025)]:
    k=(x>=p[0])&(x<=p[1]); b=np.polyfit(x[k],a[k],1)[0]*100; print('idx trend /century',p,round(b,2))
for k,v in res.items():
    if isinstance(v,list): print(k, v[-12:])
gl=np.array(res['glob'][:-1]); sp=np.array(res['spg'][:-1])
k=x>=1900; print('glob warm 1900-2025 per century', round(np.polyfit(x[k],gl[k],1)[0]*100,2),'spg',round(np.polyfit(x[k],sp[k],1)[0]*100,2))

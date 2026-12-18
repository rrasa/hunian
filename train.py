import os
os.environ['OMP_NUM_THREADS']='2'
import json, pathlib, numpy as np, pandas as pd
from catboost import CatBoostRegressor
from lightgbm import LGBMRegressor
from sklearn.cluster import KMeans
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler
P=pathlib.Path(__file__).resolve().parent
out=P/'site'
df=pd.read_csv(P/'surabaya_bersih.csv')
y=df['Harga Rp'].values/1e6
geo=json.loads((P/'surabaya.geojson').read_text(encoding='utf8'))
names=sorted(df.Kecamatan.unique())
conditions=['Butuh Renovasi','Bagus','Sudah Renovasi','Bagus Sekali','Baru']
X=np.column_stack([df[c].fillna(d) for c,d in [('Luas Tanah',0),('Luas Bangunan',0),('Kamar Tidur',0),('Kamar Mandi',0),('Jumlah Lantai',1),('Daya Listrik',0)]]+[df.Sertifikat.str.startswith('SHM'),*[df['Kondisi Properti']==n for n in conditions],*[df.Kecamatan==n for n in names]]).astype(int)
groups=df.groupby(['Kecamatan','Luas Tanah','Luas Bangunan','Kamar Tidur','Kamar Mandi']).ngroup()
tr,te=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(X,y,groups))
cat=CatBoostRegressor(iterations=330,depth=6,learning_rate=.095,random_seed=42,verbose=False,allow_writing_files=False,thread_count=3)
metrics={}
for name,model in [('CatBoost',cat),('LightGBM',LGBMRegressor(n_estimators=270,learning_rate=.06,num_leaves=24,random_state=42,n_jobs=3,verbosity=-1))]:
 model.fit(X[tr],np.log(y[tr]))
 pred=np.exp(model.predict(X[te]))
 metrics[name]=[round(float(f(y[te],pred))**p,4) for f,p in [(mean_absolute_error,1),(mean_squared_error,.5),(r2_score,1)]]
 if name=='CatBoost':cp=pred
print(metrics,len(te))
cat.save_model(str(P/'cat.json'),format='json')
m=json.loads((P/'cat.json').read_text())
trees=[]
for tree in m['oblivious_trees']:
 splits=[[s['float_feature_index'],s['border']] for s in tree['splits']]
 trees.append([splits,[round(v,10) for v in tree['leaf_values']],tree['leaf_weights']])
rows=[]
for f in geo['features']:
 d=f['properties']
 if not d['n']:continue
 poly=f['geometry']['coordinates']
 if f['geometry']['type']=='MultiPolygon':poly=max(poly,key=lambda x:len(x[0]))
 coords=np.array(poly[0])
 center=(coords.max(0)+coords.min(0))/2
 price=df.loc[df.Kecamatan==d['kecamatan'],'Harga Rp']
 rows.append([*center,np.log(d['median_per_lb'])])
 d['q1'],d['q3']=[int(price.quantile(q)) for q in [.25,.75]]
clusters=KMeans(n_clusters=5,random_state=42,n_init=20).fit_predict(StandardScaler().fit_transform(rows))
for f,i in zip([f for f in geo['features'] if f['properties']['n']],clusters):f['properties']['cluster']=int(i)+1
data=dict(names=names,conditions=conditions,trees=trees,bias=m['scale_and_bias'][1][0],metrics=metrics,train=len(tr),test=len(te),median=np.median(y),sqm=np.median(y*1e6/X[:,1]),error=np.quantile(abs(np.log(y[te]/cp)),.8),listings=[[names.index(df.Kecamatan[i]),*X[i,:4].tolist(),round(y[i],2),round(pr,3)] for i,pr in zip(te,cp)],check=[X[te[0]].tolist(),cp[0]])
for file,obj in [('model.json',data),('map.json',geo)]: (out/file).write_text(json.dumps(obj,separators=(',',':')),encoding='utf8')


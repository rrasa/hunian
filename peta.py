import json,csv,html
from pathlib import Path
base=Path(__file__).resolve().parent
rows=list(csv.reader((base/'ringkasan_kecamatan.csv').read_text(encoding='utf-8-sig').splitlines()))[1:]
stats={r[0]:list(map(int,r[1:5])) for r in rows}
assert sum(r[0] for r in stats.values())==7995
g=json.loads((base/'data/kecamatan.geojson').read_bytes())
paths=[]
for f in g['features']:
 n=f['properties']['name']
 a=stats.get(n,[0,None,None,None])
 f['properties']=dict(kecamatan=n,n=a[0],median_rp=a[1],median_per_lt=a[2],median_per_lb=a[3])
 geom=f['geometry']
 rings=geom['coordinates'] if geom['type']=='Polygon' else [r for poly in geom['coordinates'] for r in poly]
 d=''.join('M'+' '.join(f'{(x-112.55)*3000:.1f},{(-7.15-y)*3000:.1f}' for x,y in ring)+'Z' for ring in rings)
 paths.append(f'<path d="{d}" tabindex="0" aria-label="{html.escape(n)}" data-n="{html.escape(n)}"/>')
assert len(g['features'])==31 and set(stats)<=set(f['properties']['kecamatan'] for f in g['features'])
g['attribution']='© OpenStreetMap contributors, ODbL, via jujushessh/Surabaya-health-GIS. Listing summaries from Hansel D. S., Kaggle, late 2023.'
(base/'surabaya.geojson').write_text(json.dumps(g),encoding='utf8')
page="""<!doctype html><html lang=id><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>HUNIAN · Surabaya</title>
<style>body{background:#f6f1e8;color:#263a30;font:16px/1.55 system-ui;margin:5vw auto;width:min(90%,1080px)}header{display:flex;justify-content:space-between;letter-spacing:.16em;border-bottom:1px solid #c5bba7;padding-bottom:14px;font-size:12px}h1,h2{font:normal clamp(32px,5vw,62px)/1 Georgia;margin:28px 0 10px}h2{font-size:34px}main{display:grid;grid-template-columns:2fr 1fr;align-items:center;gap:4%}svg{width:100%}path{stroke:#fffaf0;stroke-width:2;cursor:pointer;fill-rule:evenodd}path:hover,path.active{stroke:#aa472b;stroke-width:4}aside{background:#fffcf7;padding:24px;border:1px solid #ded5c5}select{font:inherit;width:100%;background:none;padding:10px;color:inherit}small,footer{font-size:13px}footer{border-top:1px solid #c5bba7;margin-top:35px;padding:15px 0}a{color:inherit}b{display:block;font-size:21px}i{display:inline-block;width:42%;height:9px;background:linear-gradient(to right,#ebe1b0,#145246)}@media(max-width:720px){main{display:block}aside{margin-top:16px}}</style>
<header><strong>HUNIAN</strong> SURABAYA / 2023</header><h1>Harga rumah per kecamatan</h1>Median harga iklan dibagi luas bangunan · Akhir 2023
<main><section><svg viewBox="0 0 930 820">PATHS</svg><br><small id=legend></small></section>
<aside><select id=area aria-label="Kecamatan"></select><div id=detail></div></aside></main>
<footer>7.995 baris setelah deduplikasi · 27 dari 31 kecamatan. Abu-abu berarti data tidak tersedia. Nilai per m² dihitung dari harga total tiap iklan, lalu diambil mediannya. Angka ini bukan harga transaksi atau valuasi saat ini.<p><a href="https://www.kaggle.com/datasets/hanselds/surabaya-housing-dataset">Hansel D. S. / Kaggle</a> · <a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors, ODbL</a> melalui <a href="https://github.com/jujushessh/Surabaya-health-GIS">Surabaya Health GIS</a></p></footer>
<script>
const data=DATA,vals=Object.values(data).map(a=>a[3]),lo=Math.min(...vals),hi=Math.max(...vals),rp=x=>'Rp'+x.toLocaleString('id-ID'),sel=document.querySelector('select'),paths=[...document.querySelectorAll('path')]
document.querySelector('#legend').innerHTML=rp(lo)+' <i></i> '+rp(hi)
function pick(n){
 sel.value=n
 paths.forEach(p=>p.classList.toggle('active',p.dataset.n===n))
 const a=data[n]
 document.querySelector('#detail').innerHTML='<h2>'+n+'</h2>'+(a? a[0]+' baris'+(a[0]<30?' · Sampel kecil':'')+'<p>Median harga penawaran<b>'+rp(a[1])+'</b></p>Per m² bangunan<b>'+rp(a[3])+'</b><p>Per m² tanah<b>'+rp(a[2])+'</b></p>':'Belum ada data harga.')
}
for(const p of paths){
 const n=p.dataset.n,a=data[n]
 sel.add(new Option(n,n))
 const t=a?(a[3]-lo)/(hi-lo):0
 p.style.fill=a?'rgb('+[235-215*t,225-143*t,176-106*t].join(',')+')':'#d5d3ce'
 p.onclick=p.onfocus=()=>pick(n)
}
sel.onchange=()=>pick(sel.value)
pick('Wiyung')
</script></html>"""
(base/'Peta-HUNIAN.html').write_text(page.replace('PATHS',''.join(paths)).replace('DATA',json.dumps(stats)),encoding='utf8')

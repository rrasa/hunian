import {predict} from './model.js'
const $=s=>document.querySelector(s),num=(x,d=2)=>x.toLocaleString('id-ID',{maximumFractionDigits:d}),rp=x=>'Rp'+num(x>=1000?x/1000:x)+(x>=1000?' miliar':' juta'),icon=id=>'<svg class="icon" aria-hidden="true"><use href="icons.svg#'+id+'"/></svg>',options=a=>a.map(x=>'<option>'+x+'</option>').join('')
const dlg=$('dialog'),main=$('#content'),menu=$('#menu'),nav=$('nav')
function open(title,html){$('#heading').textContent=title;main.innerHTML=html;if(!dlg.open)dlg.showModal();dlg.scrollTop=0}
$('#close').onclick=()=>dlg.close()
dlg.onclick=e=>{if(e.target===dlg)dlg.close()}
menu.onclick=()=>menu.setAttribute('aria-expanded',nav.classList.toggle('open'))
document.querySelectorAll('header a').forEach(a=>a.onclick=()=>{nav.classList.remove('open');menu.setAttribute('aria-expanded',false)})
const links=[...nav.children]
function track(){const a=links.filter(el=>$(el.hash).getBoundingClientRect().top<=150).pop();links.forEach(l=>l.classList.toggle('current',l===a))}
window.addEventListener('scroll',track,{passive:true});track()
const [m,g]=await Promise.all(['model','map'].map(async f=>{const r=await fetch(f+'.json');if(!r.ok)throw Error(f);return r.json()})).catch(e=>{$('#notice').hidden=false;$('#notice').textContent='Data belum termuat. Muat ulang halaman.';throw e})
const data=Object.fromEntries(g.features.map(f=>[f.properties.kecamatan,f.properties])),zone=$('#zone'),region=$('#region'),dist=$('#district')
dist.innerHTML=options(m.names);dist.value='Wiyung'
region.innerHTML=options(Object.keys(data).sort());region.value='Wiyung'
zone.innerHTML='<option value="">Semua kecamatan</option>'+options(m.names)
let saved=[]
try{saved=JSON.parse(localStorage.getItem('hunian.sby.v1'))||[]}catch{}
function store(){try{localStorage.setItem('hunian.sby.v1',JSON.stringify(saved))}catch{}$('#count').textContent=saved.length}
store()
const category=$('#category'),list=m.listings.map(([id,lt,lb,bed,bath,price,est],i)=>{
 const delta=price/est-1
 return {i,name:m.names[id],lt,lb,bed,bath,price,est,delta,tag:delta<-.15?'Relatif murah':delta>.15?'Relatif mahal':'Dalam kisaran'}
})
function card(v){const active=saved.includes(v.i)
 return '<div class="card paper"><div class="row"><span class="tag '+(v.delta>.15?'neg':v.delta>=-.15?'neutral':'')+'">'+v.tag+' · '+(v.delta>0?'+':'')+num(v.delta*100,1)+'%</span><button data-save="'+v.i+'" aria-label="'+(active?'Hapus dari tersimpan':'Simpan iklan')+'" class="'+(active?'active':'')+'">'+icon('Bookmark')+'</button></div><h3>'+v.name+'</h3><p>Tanah '+v.lt+' m² · Bangunan '+v.lb+' m²<br>'+v.bed+' kamar tidur · '+v.bath+' kamar mandi</p><small>Harga iklan</small><strong>'+rp(v.price)+'</strong><small>Estimasi model '+rp(v.est)+'</small></div>'}
let limit=6
function cards(reset=true){
 if(reset)limit=6
 const filtered=list.filter(v=>(!zone.value||v.name===zone.value)&&(!category.value||v.tag===category.value))
 $('#found').textContent=num(filtered.length)+' iklan'
 $('#cards').innerHTML=filtered.slice(0,limit).map(card).join('')||'<p>Tidak ada iklan uji untuk filter ini. Coba wilayah atau kategori lain.</p>'
 $('#more').hidden=limit>=filtered.length
}
function showSaved(){open('Properti tersimpan',saved.map(i=>card(list[i])).join('')||'<p>Tekan ikon penanda pada properti pembanding untuk menyimpannya di browser ini.</p>')}
$('#saved').onclick=showSaved
document.addEventListener('click',e=>{let b=e.target.closest('[data-save]');if(!b)return
 let i=+b.dataset.save;saved=saved.includes(i)?saved.filter(k=>k!==i):[...saved,i];store();cards(false)
 if(dlg.open){const y=dlg.scrollTop;showSaved();dlg.scrollTop=y}})
category.onchange=zone.onchange=()=>cards();$('#more').onclick=()=>{limit+=6;cards(false)}
$('#all').onclick=()=>{zone.value=category.value='';cards()};cards()
function compare(n){zone.value=n;category.value='';cards();dlg.close();$('#properti').scrollIntoView()}
const labels=['Luas tanah','Luas bangunan','Kamar tidur','Kamar mandi','Jumlah lantai','Daya listrik','Sertifikat SHM','Kondisi properti','Kecamatan']
function vector(a){return [...a.slice(0,7).map(Number),...m.conditions.map(c=>+(c===a[7])),...m.names.map(n=>+(n===a[8]))]}
function fields(a){
 return '<div class="fields">'+[...labels].map((n,j)=>{
 const opt=[null,null,[1,2,3,4,5,6,7],[1,2,3,4,5,6,7,8],[1,2,3,4],[0,900,1300,2200,3500,4400,5500,6600,7700,10600,13200,16500,17600],[1,0],m.conditions,m.names][j]
 return '<label>'+n+(j<2?' (m²)':j===5?' (VA)':'')+(opt?'<select name="v">'+opt.map(v=>'<option value="'+v+'" '+(v==a[j]?'selected':'')+'>'+(j===6?(v?'Ya':'Tidak'):j===5&&!v?'Tidak tercatat':v)+'</option>').join('')+'</select>':'<input name="v" type="number" required min="'+(j?50:45)+'" max="'+(j?3300:1000)+'" value="'+a[j]+'">')+'</label>'}).join('')+'</div>'
}
function result(a){
 const {price,values,base}=predict(m,vector(a),true),n=a[8],d=data[n]
 const contributions=[...values.slice(0,7),values.slice(7,12).reduce((a,b)=>a+b,0),values.slice(12).reduce((a,b)=>a+b,0)]
 const max=Math.max(...contributions.map(Math.abs))
 open('Estimasi harga',`<div class="result">${n} · Akhir 2023<strong>${rp(price)}</strong><p>Rentang indikatif ${rp(price/Math.exp(m.error))} – ${rp(price*Math.exp(m.error))}</p></div>
 <small>${a[0]} m² tanah · ${a[1]} m² bangunan · ${a[2]} kamar tidur</small>
 <p>Harga penawaran historis. Rentang memakai persentil ke-80 galat absolut log pada data uji seluruh kota. Akurasi tiap kecamatan bisa berbeda. ${d.n<30?'Sampel sangat terbatas. ':''}Ada ${num(d.n)} iklan di ${n}.</p>
 <button class="primary" id="renov">Simulasi renovasi ${icon('ArrowRight')}</button>
 <details style="margin:18px 0"><summary>Ubah spesifikasi & asumsi</summary><form id="edit">${fields(a)}<button class="primary">Hitung ulang</button></form></details>
 <p class="note">Asumsi saat ini · ${a[3]} kamar mandi, ${a[4]} lantai, ${+a[5]?a[5]+' VA':'listrik tidak tercatat'}, ${+a[6]?'SHM':'non-SHM'}, kondisi ${a[7]}.</p>
 <hr><h3>Faktor harga · SHAP</h3><p>Kontribusi terhadap log harga dari nilai dasar ${rp(Math.exp(base))}. Hijau menaikkan estimasi, cokelat menurunkannya.</p>
 ${contributions.map((v,i)=>[v,labels[i]]).sort((a,b)=>Math.abs(b[0])-Math.abs(a[0])).map(([v,l])=>'<div class="bar">'+l+'<span>'+(v>0?'+':'')+num(v,3)+'</span><div style="width:'+Math.abs(v)/max*100+'%;background:'+(v>=0?'#517762':'#bd8459')+'"></div></div>').join('')}
 <p class="note">SHAP intervensional dihitung dari bobot daun pohon pada data latih. Kontribusi fitur kategori dijumlahkan. Hubungan ini tidak membuktikan sebab akibat.</p><button class="outline" id="near">Lihat pembanding di ${n}</button>`)
 $('#edit').onsubmit=e=>{e.preventDefault();result(new FormData(e.target).getAll('v'))}
 $('#near').onclick=()=>compare(n)
 $('#renov').onclick=()=>{
 open('Simulasi renovasi','<div class="result" id="after"></div><p>Ubah luas dan fasilitas untuk membandingkan dua skenario berdasarkan harga iklan 2023. Selisih ini belum memperhitungkan biaya renovasi.</p><form id="scenario">'+fields(a)+'<button class="primary">Gunakan skenario baru</button></form><button id="back" style="margin-top:15px">Kembali ke estimasi awal</button>')
 const f=$('#scenario'),read=()=>new FormData(f).getAll('v')
 f.querySelectorAll('label')[8].hidden=true
 f.oninput=()=>{
 if(!f.checkValidity()){$('#after').textContent='Periksa luas tanah (45–1.000 m²) dan bangunan (50–3.300 m²).';return}
 const val=predict(m,vector(read())).price,diff=val-price
 $('#after').innerHTML='Awal '+rp(price)+'<strong>'+rp(val)+'</strong><p>Selisih '+(diff<0?'−':diff>0?'+':'')+rp(Math.abs(diff))+' ('+num(diff/price*100,1)+'%)</p>'
 };f.oninput();f.onsubmit=e=>{e.preventDefault();result(read())};$('#back').onclick=()=>result(a)
 }
}
$('#quick button').disabled=false
$('#quick').onsubmit=e=>{e.preventDefault();result([+$('#lt').value,+$('#lb').value,+$('#bed').value,2,2,2200,1,'Bagus',dist.value])}
$('#method').textContent='Pelatihan memakai '+num(m.train)+' iklan dan pengujian memakai '+num(m.test)+' iklan. Rumah dengan kecamatan, luas tanah, luas bangunan, serta jumlah kamar tidur dan mandi yang sama ditempatkan di kelompok yang sama. CatBoost dipakai untuk estimasi karena MAE lebih rendah.'
$('tbody').innerHTML=Object.entries(m.metrics).map(([k,[a,b,r]])=>'<tr><td>'+k+'</td><td>'+rp(a)+'</td><td>'+rp(b)+'</td><td>'+num(r,3)+'</td></tr>').join('')
const map=L.map('map',{scrollWheelZoom:false,attributionControl:false,zoomSnap:.25,zoomDelta:.5,dragging:!matchMedia('(pointer:coarse)').matches})
L.control.attribution({prefix:false}).addTo(map).addAttribution('<a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a>')
map.on('zoomend',()=>{if(matchMedia('(pointer:coarse)').matches){if(map.getZoom()>map.getBoundsZoom(shapes.getBounds()))map.dragging.enable();else map.dragging.disable()}})
const layer=$('#layer'),green=['#dfe4ca','#b8caac','#82a38b','#507663','#27493c'],groups=['#ae7058','#88a897','#7c83a4','#dab16f','#427969']
let shapes
function selectRegion(n){
 region.value=n
 let d=data[n]
 $('#detail').innerHTML=d.n?`<p>${num(d.n)} iklan · Klaster ${d.cluster} ${d.n<30?' · Sampel kecil':''}</p><p>Median harga iklan<strong>${rp(d.median_rp/1e6)}</strong></p><p>Per m² bangunan<strong>${rp(d.median_per_lb/1e6)}</strong></p><p>Per m² tanah<strong>${rp(d.median_per_lt/1e6)}</strong></p><button id="use" class="primary">Estimasi di sini ${icon('ArrowUpRight')}</button><button id="look">Lihat pembanding</button>`:'<p>Belum ada data iklan di kecamatan ini.</p>'
 if(d.n){$('#use').onclick=()=>{dist.value=n;$('#quick').scrollIntoView({block:'center'});$('#lt').focus({preventScroll:true})};$('#look').onclick=()=>compare(n)}
 shapes.eachLayer(l=>{const on=l.feature.properties.kecamatan===n;l.setStyle({weight:on?3:1.3,color:on?'#a96831':'#fffdf2'});if(on)l.bringToFront()})
}
function draw(){
 const field=layer.value,isGroup=field==='cluster',palette=isGroup?groups:green,vals=Object.values(data).filter(v=>v.n).map(v=>v[field]).sort((a,b)=>a-b)
 if(shapes)map.removeLayer(shapes)
 shapes=L.geoJSON(g,{style:f=>{
 const v=f.properties[field],i=isGroup?v-1:Math.floor(vals.indexOf(v)*5/vals.length)
 return {fillColor:v?palette[i]:'#cbc9bf',fillOpacity:.96}
 },onEachFeature:(f,l)=>{
 let d=f.properties,n=d.kecamatan
 l.bindTooltip(n+' · '+(!d.n?'Tanpa data':isGroup?'Klaster '+d.cluster:rp(d[field]/1e6)))
 l.on('click',()=>selectRegion(n))
 }}).addTo(map)
 map.fitBounds(shapes.getBounds(),{padding:[12,12]})
 $('#legend').innerHTML=palette.map((v,i)=>'<span title="'+(isGroup?i+1:rp(vals[Math.ceil(i*vals.length/5)]/1e6))+'" style="background:'+v+'"></span>').join('')
 $('#legend').insertAdjacentHTML('afterbegin',isGroup?'Klaster 1 &nbsp;':rp(vals[0]/1e6)+' &nbsp;')
 $('#legend').insertAdjacentHTML('beforeend',isGroup?' &nbsp; 5':' &nbsp; '+rp(vals.at(-1)/1e6))
 $('#mapnote').textContent=(isGroup?'Lima klaster K-Means berdasarkan titik tengah batas wilayah dan log median harga per m² bangunan yang distandardisasi. Nomor klaster tidak menunjukkan peringkat.':'Warna dibagi dalam lima kelompok berisi jumlah kecamatan yang hampir sama. Semakin gelap, semakin tinggi median harga iklan.')+' Abu-abu berarti tidak ada data.'
 selectRegion(region.value)
}
region.onchange=()=>selectRegion(region.value);layer.onchange=draw;draw()
new ResizeObserver(()=>{map.invalidateSize();map.fitBounds(shapes.getBounds(),{padding:[12,12]})}).observe($('#map'))


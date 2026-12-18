from pathlib import Path
import csv,io,zipfile,statistics,collections
p=Path(__file__).resolve().parent
z=zipfile.ZipFile(p/'data/surabaya.zip')
rows=csv.reader(io.StringIO(z.read('Combined_Datalist_v1.1.csv').decode('utf-8-sig')),delimiter=';')
header=[v.strip().replace('Price','Harga Rp') for v in next(rows)]
all_rows=list(rows)
unique={}
for row in all_rows:
    row=[v.strip() for v in row]
    row[0]=row[0].title()
    row[1]=int(row[1].replace('.',''))
    row[4],row[5]=int(row[4]),int(row[5])
    assert len(row)==18 and min(row[1],row[4],row[5])>0
    unique[tuple(row)]=None
groups=collections.defaultdict(list)
with (p/'surabaya_bersih.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(header)
    for row in sorted(unique):
        w.writerow(row);groups[row[0]].append(row)
print(len(all_rows),len(unique),len(groups),statistics.median(row[1] for row in unique))
with (p/'ringkasan_kecamatan.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['Kecamatan','Jumlah baris','Median harga iklan Rp','Median harga total per m2 tanah Rp','Median harga total per m2 bangunan Rp','Sampel di bawah 30'])
    for k,g in groups.items():
        summary=[k,len(g),round(statistics.median(r[1] for r in g)),*[round(statistics.median(r[1]/r[j] for r in g)) for j in [4,5]],'Ya' if len(g)<30 else 'Tidak']
        w.writerow(summary)
        if k in ['Wiyung','Sukolilo','Dukuh Pakis','Sambikerep']:print(summary)

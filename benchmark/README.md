# Dari iklan rumah ke API

[Hasil lengkap](results.json) · [Pelatihan](train.py) · [API](api.py) · [Pengujian](test_api.py) · [Status Docker CI](https://github.com/rrasa/hunian/actions/workflows/housing-api.yml)

Berapa banyak galat yang bisa dikurangi jika kita tahu kecamatan, luas tanah, luas bangunan, serta jumlah kamar tidur dan kamar mandi? Eksperimen ini menggunakan lima fitur tersebut. Demo web utama tetap memakai CatBoost dengan lebih banyak fitur.

## Hasil uji pada 1.623 iklan

| Model | MAE | Median galat absolut | Persentil ke-90 |
| --- | ---: | ---: | ---: |
| Median harga data latih | 2.061,8 | 850,0 | 4.750,0 |
| Random Forest | 1.001,5 | 407,8 | 2.226,5 |

Satuan juta rupiah. MAE turun 51,4% dibandingkan tebakan median. Pada sepersepuluh sampel terburuk, galat model masih mencapai sekitar Rp2,23 miliar atau lebih. Ini data penawaran akhir 2023 dan belum diuji pada transaksi atau periode selanjutnya.

### Validasi

1. Unduh [Surabaya Housing Dataset karya Hansel D. S.](https://www.kaggle.com/datasets/hanselds/surabaya-housing-dataset) dan simpan arsip asli sebagai `data/surabaya.zip`. [Kode pembersihan](../bersihkan.py) menghapus 985 duplikat persis dari 8.980 iklan.
2. Kelompokkan iklan berdasarkan kombinasi kelima fitur. Sebanyak 5.129 kelompok dibagi dengan GroupShuffleSplit (seed 42). Kelompok yang sama tidak boleh muncul pada data latih dan uji. Ini belum menjamin dua iklan dengan atribut berbeda tidak merujuk ke properti yang sama.
3. Gunakan GroupKFold empat lipatan pada 6.372 iklan latih. MAE validasi untuk ukuran daun minimum 1, 3, dan 8 masing-masing 1.055,4, 1.037,5, dan 1.078,1 juta. Pilih 3 sebelum mengevaluasi data uji.
4. Acak satu fitur pada data uji sebanyak lima kali. Mengacak luas tanah menaikkan MAE rata-rata Rp1.215 juta, dibandingkan Rp341 juta untuk luas bangunan. Ini menggambarkan ketergantungan model, bukan pengaruh sebab akibat.

## Jalankan dari direktori utama repo dengan Python 3.13

Gunakan virtual environment terpisah. Untuk melacak eksperimen di Windows atau Linux, jalankan perintah berikut dari direktori utama repo setelah mengaktifkan environment.

```sh
python -m pip install -r benchmark/dev.txt
python -m benchmark.train --track
python -m pytest benchmark -q
python -m uvicorn benchmark.api:app --port 8000
```

Buka [Swagger UI](http://127.0.0.1:8000/docs) untuk menguji `POST /predict`. Periksa daftar kecamatan yang didukung di `GET /districts`. Harga keluaran memakai rupiah.

```json
{"district":"Wiyung","land_m2":100,"building_m2":120,"bedrooms":3,"bathrooms":2}
```

MLflow mencatat parameter, skor, dan laporan pada eksperimen `hunian-grouped` di `benchmark/artifacts/runs.db`. Bandingkan `benchmark/artifacts/metrics.json` dengan [hasil acuan](results.json). Nilai bisa sedikit berbeda akibat pembulatan atau versi pustaka. Periksa hash sumber jika arsip Kaggle berubah.

## Docker

Setelah melatih model sendiri, hentikan server lokal sebelum memakai port yang sama.

```sh
docker build -t hunian-api benchmark
docker run --rm -p 127.0.0.1:8000:8000 hunian-api
```

Gunakan hanya artefak joblib dari pelatihan tepercaya. CI menguji alur pada data sintetis kecil agar tidak memerlukan kredensial Kaggle. Hasil tabel berasal dari arsip asli yang dijalankan lokal.

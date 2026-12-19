# HUNIAN Surabaya

[![Lihat Notebook Kaggle](https://img.shields.io/badge/Lihat%20Notebook%20Kaggle-152844?style=for-the-badge&logo=kaggle&logoColor=40C4FF)](https://www.kaggle.com/code/rasyasamrid/surabaya-housing-when-the-mean-error-misleads)

[**Buka demo HUNIAN**](https://hunian-black.vercel.app/) · [GitHub Notebook](analysis-check.ipynb) · [CI](https://github.com/rrasa/hunian/actions/workflows/check-results.yml)

**Seberapa besar selisih tipikal antara prediksi dan harga iklan rumah?**

Median galat absolut CatBoost pada 1.623 iklan uji sekitar **Rp373 juta**. Rata-ratanya Rp1,004 miliar. Selisih ini menunjukkan pengaruh beberapa galat besar terhadap rata-rata.

<details>
<summary>Periksa angka di atas</summary>

Dari folder utama repo, jalankan `python verify_results.py` (Python 3.10+). Pemeriksaan memakai data olahan di repo. Skor tersimpan dibaca dari ekspor model. Skrip ini tidak melatih ulang model atau memvalidasi sumber mentah.

</details>

Eksplorasi 7.995 iklan rumah di 27 kecamatan Surabaya. Coba estimasi di Wiyung, ubah luas bangunan lewat simulasi renovasi, lalu lihat faktor harga dan iklan pembanding di kecamatan yang sama.

**Cakupan data** — Harga penawaran akhir 2023. Estimasi ini tidak menunjukkan nilai transaksi atau harga pasar terkini. Harga terendah dalam sampel Rp600 juta. Gambar rumah pada halaman depan adalah ilustrasi AI.

| Model | MAE | RMSE | R² |
| --- | ---: | ---: | ---: |
| CatBoost | Rp1,004 miliar | Rp2,454 miliar | 0,657 |
| LightGBM | Rp1,017 miliar | Rp2,508 miliar | 0,642 |

## Dari data mentah ke API

[Reproduksi eksperimen lima fitur](benchmark/README.md) · [Metrik](benchmark/results.json) · [FastAPI](benchmark/api.py) · [CI](https://github.com/rrasa/hunian/actions/workflows/housing-api.yml)

Random Forest mengurangi MAE sebesar **51,4%** dibandingkan prediksi median data latih pada 1.623 iklan uji. Eksperimen terpisah ini mencakup validasi silang per kelompok, MLflow, pengujian API, dan Docker.

## Demo lokal

Jalankan dari folder proyek dengan Python 3.

    python -m http.server 3540 --bind 127.0.0.1 --directory site

Buka http://127.0.0.1:3540/ di browser. Folder site sudah memuat data, Leaflet, ikon Lucide, font Inter, ilustrasi AI dan model. Unggah hanya isi folder site untuk hosting statis. Tombol penanda menyimpan pilihan di browser setempat.

## Reproduksi

Gunakan Python 3.13 dengan lingkungan virtual terpisah. Simpan arsip Kaggle Surabaya di data/surabaya.zip dan batas kecamatan pada data/kecamatan.geojson. Arsip kota lain tidak diperlukan.

    python -m pip install -r requirements.txt
    python bersihkan.py
    python peta.py
    python train.py
    node test.js

Model memakai 6.372 baris latih dan 1.623 baris uji dari GroupShuffleSplit dengan seed 42. Data uji dipakai membandingkan dua model dan menentukan rentang indikatif. Belum ada validasi eksternal atau uji lintas tahun. Ambang selisih 15% untuk penyaringan eksploratif. Penjelasan SHAP intervensional memakai distribusi daun latih pada pohon simetris CatBoost dan dihitung dalam log harga. K-Means menggunakan pusat kotak pembatas tiap kecamatan serta log median harga per m² bangunan. Lima klaster dipilih untuk eksplorasi. Gambar villa dibuat dengan AI.


## Data dan atribusi

Untuk melatih ulang model, buat folder data lalu unduh dua sumber berikut. Demo dan pengujian Node.js bisa dijalankan tanpa mengunduh data mentah.

- [Surabaya Housing Dataset](https://www.kaggle.com/datasets/hanselds/surabaya-housing-dataset) oleh Hansel D. S., Apache 2.0 menurut Kaggle. Simpan sebagai `data/surabaya.zip`. Proses pembersihan menghapus 985 baris identik, menormalkan harga, dan menghasilkan ringkasan kecamatan. Baris berbeda belum tentu rumah berbeda.
- [Batas kecamatan dari Surabaya Health GIS](https://github.com/jujushessh/Surabaya-health-GIS/blob/HEAD/public/data/kecamatan.geojson), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Simpan sebagai `data/kecamatan.geojson`. File site/map.json berisi geometri dengan atribut statistik dan klaster pengganti. Empat wilayah tanpa iklan berwarna abu-abu.

Lisensi Leaflet, Inter, dan Lucide disertakan di folder site.

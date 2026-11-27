# Pemeriksa URL Phishing

Aplikasi web (Django) yang memeriksa apakah sebuah URL tergolong phishing atau legitimate memakai model Random Forest, lalu menjelaskan hasilnya dalam beberapa kalimat dengan bantuan AI. Proyek UAS mata kuliah Sistem Cerdas.

## Masalah yang diselesaikan

Phishing memakai alamat situs palsu yang mirip situs asli untuk mencuri data login atau data pribadi. Orang awam sulit membedakannya hanya dengan melihat URL. Aplikasi ini menerima satu URL, mengambil 19 ciri dari teks URL-nya (panjang, jumlah titik, jumlah garis miring, ada tidaknya `www`, dan sebagainya), lalu memprediksi apakah URL itu phishing beserta tingkat keyakinannya. Sebuah penjelasan singkat berbahasa Indonesia ditampilkan agar hasilnya mudah dipahami.

## Dataset

- Sumber: https://www.kaggle.com/datasets/shashwatwork/web-page-phishing-detection-dataset
- Lisensi: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Jumlah data: 11.430 URL (5.715 phishing dan 5.715 legitimate, seimbang), dengan 87 fitur per URL.
- Berkas: `dataset/dataset_phishing.csv` (kolom `url`, 87 kolom fitur, dan `status` sebagai label).

Aplikasi hanya memakai 19 fitur yang bisa dihitung langsung dari teks URL, supaya URL baru bisa diperiksa tanpa membuka situsnya. Daftar lengkapnya ada di `FEATURE_COLUMNS` pada `core/feature_extractor.py`.

## Metode

- **Model:** Random Forest (scikit-learn), dilatih lewat `train_model.py` dan disimpan ke `model/phishing_model.pkl`.
- **Pembagian data:** 80% data latih dan 20% data uji.
- **Ekstraksi fitur:** `core/feature_extractor.py` mengubah URL menjadi 19 fitur numerik.
- **Prediksi:** `core/views.py` memuat model sekali saat server menyala, lalu mengembalikan label dan keyakinan (`predict_proba`).
- **Penjelasan AI:** `core/ai_explainer.py` mengirim URL, label, dan fitur ke Groq API untuk dirangkum menjadi maksimal 3 kalimat. AI hanya menjelaskan hasil model, tidak mengubahnya. Isi URL diperlakukan sebagai data tidak tepercaya di dalam prompt. Kalau API key kosong atau API gagal, deteksi tetap berjalan tanpa penjelasan.
- **Antarmuka:** satu halaman (`templates/index.html`) berisi kolom URL, hasil, penjelasan, tabel 19 fitur, dan metrik evaluasi.

## Hasil & evaluasi

Evaluasi pada 20% data uji (nilai persisnya tersimpan di `model/metrics.json` dan tampil di bagian bawah halaman aplikasi):

| Metrik | Nilai |
|---|---|
| Accuracy | [ISI dari metrics.json]% |
| Precision | [ISI dari metrics.json]% |
| Recall | [ISI dari metrics.json]% |
| F1-score | [ISI dari metrics.json]% |

Uji kasus manual:

| URL | Prediksi | Keyakinan | Catatan |
|---|---|---|---|
| `https://netflix.com/id/` | Phishing | 64,0% | Salah (false positive), lihat Refleksi |
| `https://www.netflix.com/id/` | [ISI setelah dicoba] | [ISI] | Sama dengan di atas, tetapi memakai `www` |
| [ISI URL phishing contoh] | [ISI] | [ISI] | [ISI] |
| [ISI URL legitimate contoh] | [ISI] | [ISI] | [ISI] |

## Cara menjalankan

```bash
# 1. Buat dan aktifkan virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# 2. Pasang dependensi
pip install -r requirements.txt

# 3. Isi API key Groq (opsional, hanya untuk penjelasan AI)
cp .env.example .env
# lalu isi GROQ_API_KEY=gsk_... di dalam .env

# 4. Latih model (membuat model/phishing_model.pkl dan model/metrics.json)
python train_model.py

# 5. Jalankan aplikasi
python manage.py runserver
```

Buka http://127.0.0.1:8000. Tanpa `GROQ_API_KEY`, aplikasi tetap berjalan, hanya bagian "Penjelasan singkat" yang tidak muncul.

## Refleksi singkat

**Yang berhasil:** Model dapat memisahkan URL phishing dan legitimate dengan akurasi tinggi pada data uji, dan hasilnya bisa dipakai lewat antarmuka web yang sederhana. Penjelasan AI membantu pengguna awam memahami alasan di balik hasil.

**Keterbatasan:**
- **Bias dataset.** Di dataset ini, 67% URL legitimate memakai `www.`, sedangkan phishing hanya 21%. URL dengan `https` + `www.` + pendek hanya 3% berlabel phishing, tetapi `https` + domain polos + pendek 55%. Akibatnya, situs asli tanpa `www` seperti `https://netflix.com/id/` bisa salah dinilai phishing.
- **Hanya membaca teks URL.** Model tidak tahu umur domain, lalu lintas, atau reputasi, sehingga tidak bisa mengenali bahwa `netflix.com` adalah domain asli.
- **Penjelasan AI bisa keliru.** AI hanya menerima nama dan nilai fitur, sehingga bisa salah menafsirkan fitur (misalnya `https_token` di dataset ini bernilai 1 untuk URL yang tidak memakai https). Karena itu hasil AI diberi catatan bahwa ia bisa salah.

**Rencana perbaikan:**
- Tambahkan daftar domain tepercaya (misalnya dari daftar Tranco) yang diperiksa sebelum model dipanggil.
- Beri AI panduan arti tiap fitur di dalam prompt agar penjelasannya akurat.
- Latih ulang dengan lebih banyak contoh halaman utama situs populer tanpa `www`, atau hilangkan `www` dari URL sebelum ekstraksi fitur.
- Batasi jumlah permintaan ke API supaya biaya dan kecepatan tetap terkendali.

## Atribusi

Dataset: *Web page phishing detection dataset* di Kaggle (CC BY 4.0). Penjelasan hasil dibuat dengan Groq API.
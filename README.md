# lbp-svm-wood-robustness

Robustness Analysis of Wood Image Classification Using Local Binary Pattern (LBP) and Support Vector Machine (SVM) under Varying Image Quality Conditions.

**Analisis Robustness Klasifikasi Citra Kayu Menggunakan Local Binary Pattern dan Support Vector Machine terhadap Variasi Kualitas Citra**
Tugas Besar — Project Sains Data

---

## Tujuan

Mengukur seberapa tahan model klasifikasi citra kayu berbasis **LBP + SVM (RBF)** ketika kualitas citra uji menurun. Model dilatih pada citra asli, lalu diuji pada citra uji yang diberi gangguan.

| Jenis gangguan | Level pada pengujian 12 kondisi | Level pada kurva severity |
|---|---|---|
| Brightness | ×0,7 dan ×1,3 | ×0,5 sampai ×1,5 |
| Contrast | ×0,7 dan ×1,3 | ×0,5 sampai ×1,5 |
| Gaussian blur | kernel 3×3, 5×5 | σ 0 sampai 2,0 |
| Gaussian noise | σ = 10, 25, 50 | σ 0 sampai 25 |
| Resolusi | 64×64, 32×32 | 128 sampai 32 piksel |

Metrik: accuracy, precision, recall, F1-score (macro), dan penurunan accuracy terhadap citra bersih.

## Data

- **12 kelas** kayu; **1.906** citra latih (train + valid) dan **223** citra uji (folder `test`).
- Sumber: folder `data12` dari pembimbing KP, dipakai dengan izin pembimbing. Asal-usul aslinya belum terkonfirmasi (lihat Keterbatasan).
- Ukuran citra asli beragam: 2160×2160 (9 kelas), 3456×3456 (kelas `6171631` dan `N4127`), dan campuran 1000×1000 / 1718×1562 / 2160×2160 (kelas `7012`). Semua citra diubah ke grayscale 128×128.
- **Koreksi label:** folder `7017` dan `N4217` di `test` salah nama; keduanya adalah kelas `7012` dan `N4127`. Koreksi dilakukan lewat `LABEL_ALIASES` di `config.py`, tanpa mengubah dataset.
- Pengecekan duplikat persis (`cek_dataset.py`): tidak ada gambar identik antara train dan test.

## Alur pipeline

```
citra → grayscale → resize 128×128 → [degradasi, hanya data uji] → LBP histogram → StandardScaler → SVM RBF → metrik
```

- Degradasi diterapkan **setelah** resize ke 128×128 agar tingkat gangguan konsisten.
- Kondisi acak (noise) diulang 5 kali dengan seed berbeda dan dilaporkan sebagai rata-rata (± std di file CSV).
- **Konfigurasi final:** LBP uniform multi-scale (P,R) = (8,1), (16,2), (24,3), histogram global; StandardScaler; SVM RBF dengan `C=10`, `gamma='scale'` (hasil grid search 5-fold pada data latih; F1 validasi silang 0,979).
- **Strategi perbaikan robustness:** latih dengan augmentasi (`--augment`): tiap citra latih ditambah 2 salinan dengan satu gangguan acak ringan (blur σ 0,3–1,5; noise σ 1–10; resolusi 64–112; brightness dan contrast ×0,7–1,3).

## Hasil

> Seluruh angka berasal dari satu pembagian data (223 citra uji; satu citra = 0,45 poin). Selisih di bawah sekitar 3–4 poin sebaiknya tidak ditafsirkan sebagai tren. Lihat bagian Keterbatasan.

### 1. Pengaruh fitur LBP pada citra bersih

| Konfigurasi | Accuracy | F1-macro |
| --- | ---: | ---: |
| LBP global (8,1) — baseline | 88.8% | 0.890 |
| LBP grid 4×4 | 92.8% | 0.931 |
| LBP multi-scale (8,1)+(16,2)+(24,3) | **98.2%** | **0.984** |
| Multi-scale + latih dengan augmentasi | 97.3% | 0.974 |
| Multi-scale + pre-smoothing σ=1 | 96.9% | 0.969 |

Fitur yang lebih kaya (grid dan terutama multi-scale) menaikkan akurasi citra bersih. Hasil `--tune` memilih parameter yang sama dengan nilai bawaan (`C=10`, `gamma='scale'`).

### 2. Pengujian 12 kondisi

Perbandingan empat konfigurasi. Kolom "Multi-scale" adalah model yang dilatih hanya dengan citra bersih.

| Kondisi | Global | Multi-scale | Multi-scale + augmentasi | Multi-scale + pre-smoothing |
| --- | ---: | ---: | ---: | ---: |
| Original | 88.8% | 98.2% | 97.3% | 96.9% |
| Brightness −30% | 81.2% | 98.7% | 98.2% | 87.4% |
| Brightness +30% | 30.5% | 45.3% | 81.6% | 83.9% |
| Contrast −30% | 79.4% | 98.2% | 98.7% | 89.7% |
| Contrast +30% | 73.5% | 96.0% | 96.9% | 95.5% |
| Blur 3×3 | 9.4% | 10.8% | 95.1% | 55.6% |
| Blur 5×5 | 9.4% | 9.4% | 91.0% | 22.9% |
| Noise σ=10 | 18.2% | 44.1% | 91.1% | 90.2% |
| Noise σ=25 | 8.4% | 8.7% | 17.0% | 34.2% |
| Noise σ=50 | 6.9% | 7.0% | 8.5% | 10.5% |
| Resolusi 64×64 | 9.4% | 9.4% | 87.4% | 29.1% |
| Resolusi 32×32 | 9.4% | 9.4% | 26.9% | 9.4% |

- Gangguan intensitas (kontras, kecerahan rendah) nyaris tidak berpengaruh pada Multi-scale; brightness +30% merusak karena piksel terang mentok di 255 (*clipping*).
- **Blur, penurunan resolusi, dan noise berat menyebabkan keruntuhan total**: accuracy sekitar 9,4% = semua gambar diprediksi sebagai satu kelas. Pola ini muncul pada **semua** konfigurasi fitur yang dilatih tanpa augmentasi, sehingga penyebabnya bukan pemilihan fitur.
- Augmentasi memulihkan sebagian besar kondisi dengan biaya kecil pada citra bersih (98,2% → 97,3%).
- Pre-smoothing σ=1 tanpa augmentasi memperbaiki noise ringan tetapi tidak cukup untuk blur dan resolusi, dan menurunkan ketahanan terhadap brightness/contrast gelap (brightness −30%: 98,7% → 87,4%).

### 3. Kurva severity: tanpa vs dengan augmentasi

Konfigurasi multi-scale. Rentang yang dilatihkan: noise σ 1–10, blur σ 0,3–1,5, resolusi 64–112, brightness dan contrast ×0,7–1,3.

**Gaussian noise (σ)**

| Level | 0 | 1 | 2 | 3 | 5 | 8 | 10 | 15 | 25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tanpa augmentasi | 98.2% | 97.9% | 97.9% | 98.0% | 95.4% | 69.9% | 44.1% | 15.2% | 8.7% |
| Dengan augmentasi | 97.3% | 98.1% | 98.0% | 98.0% | 96.9% | 95.6% | 91.1% | 59.7% | 17.0% |

**Gaussian blur (σ)**

| Level | 0 | 0.3 | 0.5 | 0.75 | 1.0 | 1.5 | 2.0 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tanpa augmentasi | 98.2% | 98.2% | 55.2% | 11.7% | 9.4% | 9.4% | 9.4% |
| Dengan augmentasi | 97.3% | 97.3% | 92.4% | 95.5% | 92.8% | 75.3% | 22.9% |

**Resolusi (piksel)**

| Level | 128 | 112 | 96 | 80 | 64 | 48 | 32 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tanpa augmentasi | 98.2% | 18.8% | 15.2% | 9.9% | 9.4% | 9.4% | 9.4% |
| Dengan augmentasi | 97.3% | 92.8% | 96.0% | 96.0% | 87.4% | 79.4% | 26.9% |

**Brightness (faktor)**

| Level | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 | 1.1 | 1.2 | 1.3 | 1.4 | 1.5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tanpa augmentasi | 97.8% | 98.2% | 98.7% | 98.2% | 98.2% | 98.2% | 97.8% | 77.6% | 45.3% | 35.9% | 24.7% |
| Dengan augmentasi | 97.3% | 99.1% | 98.2% | 97.8% | 98.2% | 97.3% | 97.8% | 95.5% | 81.6% | 48.4% | 24.7% |

**Contrast (faktor)**

| Level | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 | 1.1 | 1.2 | 1.3 | 1.4 | 1.5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tanpa augmentasi | 97.3% | 98.7% | 98.2% | 98.2% | 98.2% | 98.2% | 98.7% | 98.2% | 96.0% | 91.0% | 87.4% |
| Dengan augmentasi | 97.8% | 98.2% | 98.7% | 97.3% | 97.3% | 97.3% | 98.7% | 98.2% | 96.9% | 93.3% | 88.8% |

![Perbandingan severity](results/perbandingan_severity_ms_vs_severity_ms_aug/perbandingan.png)

Titik runtuh tanpa augmentasi: noise σ≈8, blur σ≈0,5, resolusi 112 piksel (hanya pengecilan 12,5%), brightness ×1,2.

### 4. Ringkasan: dalam vs luar rentang augmentasi

| Zona | Tanpa augmentasi | Dengan augmentasi | Selisih |
| --- | ---: | ---: | ---: |
| Citra bersih | 98.2% | 97.3% | −0.9 |
| Dalam rentang latih | 70.3% | **95.0%** | +24.6 |
| Luar rentang latih | 52.5% | 65.7% | +13.1 |

| Gangguan | Dalam rentang: tanpa | Dalam rentang: dengan | Luar rentang: tanpa | Luar rentang: dengan |
| --- | ---: | ---: | ---: | ---: |
| Gaussian blur | 36.8% | 90.7% | 9.4% | 22.9% |
| Resolusi | 13.3% | 93.1% | 9.4% | 53.1% |
| Gaussian noise | 83.9% | 96.3% | 11.9% | 38.4% |
| Brightness | 87.7% | 95.2% | 64.1% | 67.4% |
| Contrast | 98.0% | 97.8% | 93.6% | 94.5% |

Pemulihan terjadi **di dalam** rentang gangguan yang dilatihkan. Di luar rentang (noise σ=25, blur σ=2,0, resolusi 32, brightness ×1,4–1,5) model tetap runtuh, dengan ekstrapolasi kecil di dekat tepi rentang (noise σ=15: 59,7%). Karena jenis gangguan yang dievaluasi sama dengan yang dilatihkan, bagian "dalam rentang" bukan ujian ketahanan yang independen; bagian "luar rentang" adalah ujian yang lebih jujur. Rata-rata per zona bergantung pada level mana yang dipilih, jadi argumen utama sebaiknya dibaca dari kurva per level.

## Kesimpulan

1. LBP multi-scale dengan SVM RBF mencapai **98,2%** pada citra bersih (12 kelas, 223 citra uji), dan sangat **tahan terhadap perubahan intensitas** (kontras ×0,5–1,3 dan kecerahan ×0,5–1,1 berubah kurang dari 2,5 poin). Kecerahan di atas ×1,2 merusak karena *clipping*.
2. Model yang dilatih hanya dengan citra bersih **runtuh total** terhadap blur halus (σ≥0,5), penurunan resolusi (128→112 piksel), dan noise (σ≥8): semua gambar diprediksi sebagai satu kelas. Penyebab runtuhnya diduga pergeseran distribusi fitur ke luar daerah yang dikenal kernel RBF; hasil augmentasi konsisten dengan dugaan ini, tetapi mekanismenya belum diuji langsung.
3. **Melatih dengan augmentasi gangguan ringan** memulihkan akurasi di dalam rentang gangguan yang dilatihkan (rata-rata 70,3% → 95,0%) dengan biaya kecil pada citra bersih (98,2% → 97,3%).
4. Ketahanan hasil augmentasi **terbatas pada rentang yang dilatihkan**; di luar rentang tersebut model tetap rapuh (rata-rata 52,5% → 65,7%).
5. Pre-smoothing sebelum LBP, tanpa augmentasi, tidak menyaingi augmentasi dan melemahkan ketahanan terhadap brightness/contrast gelap.

## Keterbatasan

- **Satu pembagian data, 223 citra uji.** Belum ada rentang kepercayaan; selisih kecil bisa hanya fluktuasi. Contoh: blur σ=0,5 (92,4%) lebih rendah dari σ=0,75 (95,5%) pada model beraugmentasi.
- **Kemungkinan kemiripan foto antar split.** Duplikat persis nol, tetapi belum diketahui apakah split dibuat per papan kayu atau per gambar, dan belum ada pengecekan kemiripan hasil crop atau papan yang sama. Akurasi 98% sebaiknya dibaca dengan catatan ini.
- **Sumber foto tidak seragam.** Kelas `6171631` dan `N4127` (3456×3456, file lebih besar) berasal dari pemotretan berbeda dari kelas lain; model mungkin sebagian mengenalinya dari karakter pemotretan. Kelas `7012` berisi campuran ukuran. Belum dianalisis per kelas.
- **Degradasi diterapkan pada citra 128×128**, setelah pengecilan dari 2160 atau 3456 piksel. Degradasi pada resolusi asli lalu di-resize akan jauh lebih ringan (sebagian besar terserap pengecilan); skenario ini belum diuji.
- **Gangguan adalah simulasi**, belum tentu mewakili kondisi pengambilan gambar nyata.
- **Pemilihan konfigurasi dilakukan dengan melihat data uji** (multi-scale dipilih karena akurasi uji tertinggi), sehingga angka 98,2% sedikit optimistis.
- Evaluasi "dalam rentang" memakai jenis gangguan yang sama dengan augmentasi latih.
- Asal-usul asli dataset belum terkonfirmasi (dari pembimbing KP).

## Struktur repo

```
lbp-svm-wood-robustness/
├── README.md
├── requirements.txt
├── config.py                  # parameter eksperimen (seed, LBP, SVM, path, LABEL_ALIASES)
├── run_experiment.py          # pengujian 12 kondisi
├── run_severity.py            # kurva severity (level halus)
├── bandingkan_severity.py     # membandingkan dua hasil severity
├── cek_dataset.py             # ukuran citra per kelas, duplikat persis antar split
├── diagnose.py                # distribusi prediksi per kondisi, pergeseran histogram LBP
├── src/
│   ├── data_loader.py         # baca dataset, alias label, cek konsistensi kelas
│   ├── features.py            # LBP (global / grid / multi-scale, pre-smoothing)
│   ├── degradations.py        # brightness, contrast, blur, noise, resolusi, augmentasi acak
│   ├── training.py            # penyusunan data latih (+ augmentasi)
│   ├── model.py               # SVM + tuning GridSearchCV
│   └── evaluate.py            # metrik, run robustness, plot
├── notebooks/
│   └── 01_pipeline_utama.ipynb
├── tests/
│   └── test_pipeline.py       # smoke test (dataset sintetis)
├── results/                   # satu subfolder per eksperimen
└── data/                      # lokal saja, TIDAK di-commit
```

### Peta folder `results/`

| Folder | Isi |
|---|---|
| `baseline_v2` | LBP global (baseline) |
| `lbp_grid4x4` | LBP grid 4×4 |
| `lbp_multiscale` | multi-scale, tanpa augmentasi |
| `ms_tuned` | multi-scale + grid search (parameter terbaik = bawaan) |
| `ms_augment` | multi-scale + augmentasi |
| `ms_presmooth1` | multi-scale + pre-smoothing σ=1 |
| `severity`, `severity_ms`, `severity_ms_aug` | kurva severity (global; multi-scale; multi-scale + augmentasi) |
| `perbandingan_severity_ms_vs_severity_ms_aug` | grafik dan tabel perbandingan |
| `cek_dataset.csv` | ringkasan ukuran citra per kelas |

## Dataset dan setup

Dataset **tidak disimpan di GitHub**. Letakkan di folder `data/` (atau atur `WOOD_DATASET_DIR`) dengan format:

```
data/
├── train/   kelas_1/ kelas_2/ ...
├── valid/   (opsional)
└── test/    kelas_1/ kelas_2/ ...
```

Lokasi dicari berurutan: variabel lingkungan `WOOD_DATASET_DIR` → path Google Drive Colab (lihat `config.py`) → folder `data/`. Dataset berasal dari pembimbing KP; jangan dibagikan di luar tim.

```bash
git clone https://github.com/AdityaTq/lbp-svm-wood-robustness.git
cd lbp-svm-wood-robustness
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -q
```

## Mereproduksi hasil

> **Penting:** konfigurasi bawaan `config.py` masih LBP global (baseline). Untuk konfigurasi final, **selalu** sertakan `--scales 8,1 16,2 24,3`.

```bash
# Tabel 1: ablasi fitur
python run_experiment.py --name baseline_v2
python run_experiment.py --grid 4 4 --name lbp_grid4x4
python run_experiment.py --scales 8,1 16,2 24,3 --name lbp_multiscale
python run_experiment.py --scales 8,1 16,2 24,3 --tune --name ms_tuned

# Tabel 2: strategi perbaikan
python run_experiment.py --scales 8,1 16,2 24,3 --augment --name ms_augment
python run_experiment.py --scales 8,1 16,2 24,3 --presmooth 1.0 --name ms_presmooth1

# Tabel 3 dan 4: kurva severity dan perbandingan
python run_severity.py --scales 8,1 16,2 24,3 --name severity_ms
python run_severity.py --scales 8,1 16,2 24,3 --augment --name severity_ms_aug
python bandingkan_severity.py severity_ms severity_ms_aug

# Pemeriksaan dataset
python cek_dataset.py
python diagnose.py
```

Hasil tersimpan di `results/<nama>/`. Waktu terlama ada pada pembacaan dataset (citra beresolusi tinggi) dan `--tune`.

## Rencana eksperimen

- [x] **E0 — Baseline:** LBP global (8,1), SVM `C=10`
- [x] **E1 — Tuning SVM:** `C=10`, `gamma='scale'` terpilih
- [x] **E2 — LBP grid 4×4**
- [x] **E3 — LBP multi-scale** (8,1), (16,2), (24,3)
- [x] **E4 — Kurva severity** (noise, blur, resolusi, brightness, contrast)
- [x] **E7 — Latih dengan augmentasi** gangguan ringan
- [x] **E8 — Pre-smoothing** sebelum LBP
- [ ] **E5 — Analisis per kelas:** confusion matrix sudah tersimpan, belum dianalisis (terutama kelas 3456×3456 dan `7012`)
- [ ] **E6 — Kebocoran data:** duplikat persis sudah dicek (nol); kemiripan antar foto dan asal split belum
- [ ] **E9 — Beberapa pembagian data acak** untuk rentang kepercayaan
- [ ] **E10 — Degradasi pada resolusi asli** sebelum resize (skenario kedua)

## Pembagian tugas

| Bagian | Penanggung jawab | File utama |
|---|---|---|
| Dataset, loader, cek leakage | _isi nama_ | `src/data_loader.py`, `cek_dataset.py` |
| Fitur LBP | _isi nama_ | `src/features.py` |
| Degradasi citra + augmentasi | _isi nama_ | `src/degradations.py`, `src/training.py` |
| SVM, tuning, evaluasi | _isi nama_ | `src/model.py`, `src/evaluate.py` |
| Visualisasi + laporan | _isi nama_ | `bandingkan_severity.py`, `results/` |

## Alur kerja Git

1. **Jangan push langsung ke `main`.** Buat branch per tugas: `git checkout -b fitur/nama-fitur`.
2. Commit kecil dengan pesan jelas, lalu buka **Pull Request** dan minta minimal satu review.
3. Jalankan `pytest -q` sebelum PR.
4. Ubah parameter eksperimen hanya di `config.py`, jangan di-hardcode.
5. Bersihkan output notebook sebelum commit: `pip install nbstripout && nbstripout --install`.
6. Satu eksperimen = satu `--name` unik, supaya hasil tidak saling menimpa.
7. Jangan commit dataset atau token.

## Catatan

- Folder `test` hanya untuk evaluasi akhir; tuning parameter memakai data latih (CV).
- Notebook `01_pipeline_utama.ipynb` memakai konfigurasi bawaan `config.py` dan belum memuat opsi augmentasi; hasil laporan dihasilkan dari skrip di atas.
- Jika kelas tidak seimbang, lihat juga hasil per kelas, bukan hanya accuracy.

# lbp-svm-wood-robustness

Robustness Analysis of Wood Image Classification Using Local Binary Pattern (LBP) and Support Vector Machine (SVM) under Varying Image Quality Conditions.

**Analisis Robustness Klasifikasi Citra Kayu Menggunakan Local Binary Pattern dan Support Vector Machine terhadap Variasi Kualitas Citra**
Tugas Besar — Project Sains Data

---

## Tujuan

Mengukur seberapa tahan model klasifikasi citra kayu berbasis **LBP + SVM (RBF)** ketika kualitas citra uji menurun. Model dilatih **sekali** pada citra asli, lalu diuji pada citra uji yang sudah diberi gangguan.

| Jenis gangguan | Level |
|---|---|
| Brightness | −30%, +30% |
| Contrast | −30%, +30% |
| Gaussian blur | 3×3, 5×5 |
| Gaussian noise | σ = 10, 25, 50 |
| Resolusi | 64×64, 32×32 |

Metrik: accuracy, precision, recall, F1-score (macro), serta **penurunan accuracy** terhadap citra original.

## Alur pipeline

```
citra → grayscale → resize 128×128 → [degradasi, hanya data uji] → LBP histogram → StandardScaler → SVM RBF → metrik
```

Degradasi diterapkan **setelah** resize ke 128×128 agar tingkat gangguan konsisten dan tidak bergantung resolusi asli dataset. Kondisi acak (noise) diulang beberapa kali dengan seed berbeda dan dilaporkan sebagai rata-rata ± std.

## Struktur repo

```
lbp-svm-wood-robustness/
├── README.md
├── requirements.txt
├── config.py                 # SEMUA parameter eksperimen (seed, LBP, SVM, path)
├── run_experiment.py         # jalankan pipeline dari terminal
├── src/
│   ├── data_loader.py        # baca dataset, grayscale + resize
│   ├── features.py           # LBP (global / grid / multi-scale)
│   ├── degradations.py       # brightness, contrast, blur, noise, resolusi
│   ├── model.py              # SVM + tuning GridSearchCV
│   └── evaluate.py           # metrik, run robustness, plot
├── notebooks/
│   └── 01_pipeline_utama.ipynb
├── tests/
│   └── test_pipeline.py      # smoke test (dataset sintetis)
├── results/                  # CSV + gambar hasil, satu subfolder per eksperimen
└── data/                     # lokal saja, TIDAK di-commit
```

## Dataset

Dataset **tidak disimpan di GitHub**. Simpan di Google Drive bersama dengan format:

```
Copy of data12/
├── train/   kelas_1/ kelas_2/ ...
├── valid/   (opsional)
└── test/    kelas_1/ kelas_2/ ...
```

Jika tidak ada `train`/`test`, subfolder kelas dibaca langsung lalu dibagi stratified 80:20. Nama subfolder = label kelas.

Lokasi dataset dicari berurutan: variabel lingkungan `WOOD_DATASET_DIR` → path Google Drive Colab (lihat `config.py`) → folder `data/`.

## Cara menjalankan

### Lokal

```bash
git clone https://github.com/AdityaTq/lbp-svm-wood-robustness.git
cd lbp-svm-wood-robustness
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt

export WOOD_DATASET_DIR="/path/ke/dataset"            # Windows PowerShell: $env:WOOD_DATASET_DIR="C:\path\ke\dataset"
python run_experiment.py                              # baseline
python run_experiment.py --grid 4 4 --name lbp_grid4x4
python run_experiment.py --scales 8,1 16,2 --name lbp_multiscale
python run_experiment.py --tune --name baseline_tuned
```

Hasil tersimpan di `results/<nama_eksperimen>/`.

### Google Colab

Repo bersifat private, jadi clone memakai Personal Access Token (GitHub → Settings → Developer settings → Tokens, izin `repo`):

```python
from google.colab import drive, userdata
drive.mount("/content/drive")
token = userdata.get("GITHUB_TOKEN")   # simpan token di menu Secrets Colab, jangan ditulis di notebook
!git clone https://{token}@github.com/AdityaTq/lbp-svm-wood-robustness.git /content/lbp-svm-wood-robustness
%cd /content/lbp-svm-wood-robustness
!pip install -q -r requirements.txt
```

Lalu buka `notebooks/01_pipeline_utama.ipynb`.

### Tes cepat

```bash
pytest -q
```

## Rencana eksperimen

- [ ] **E0 — Baseline:** LBP global (P=8, R=1), SVM `C=10`
- [ ] **E1 — Tuning SVM:** grid search `C` dan `gamma` dengan CV pada data latih
- [ ] **E2 — LBP grid:** histogram per sel (mis. 4×4) agar informasi spasial terjaga
- [ ] **E3 — LBP multi-scale:** (8,1), (16,2), (24,3)
- [ ] **E4 — Kurva severity:** noise σ = 0…75, blur kernel 3…11, resolusi 128…16
- [ ] **E5 — Analisis per kelas:** kelas mana yang paling cepat gagal
- [ ] **E6 — Pengecekan data leakage:** pastikan tidak ada duplikat/augmentasi yang bocor antara train dan test

Hipotesis awal: LBP tidak berubah terhadap perubahan intensitas monoton, jadi brightness/contrast berpengaruh kecil; noise dan blur paling merusak karena mengubah relasi piksel tetangga.

## Pembagian tugas

| Bagian | Penanggung jawab | File utama |
|---|---|---|
| Dataset, loader, cek leakage | _isi nama_ | `src/data_loader.py` |
| Fitur LBP (grid, multi-scale) | _isi nama_ | `src/features.py` |
| Degradasi citra + severity | _isi nama_ | `src/degradations.py` |
| SVM, tuning, evaluasi | _isi nama_ | `src/model.py`, `src/evaluate.py` |
| Visualisasi + laporan | _isi nama_ | `notebooks/`, `results/` |

## Alur kerja Git

1. **Jangan push langsung ke `main`.** Buat branch per tugas: `git checkout -b fitur/lbp-grid`.
2. Commit kecil dengan pesan jelas, lalu buka **Pull Request** dan minta minimal satu review.
3. Jalankan `pytest -q` sebelum PR.
4. Ubah parameter eksperimen hanya di `config.py`, jangan di-hardcode di notebook.
5. Bersihkan output notebook sebelum commit agar diff tidak berantakan:
   ```bash
   pip install nbstripout
   nbstripout --install
   ```
6. Satu eksperimen = satu `--name` unik, supaya hasil tidak saling menimpa.
7. Jangan commit dataset atau token.

## Catatan metodologi

- Folder `test` hanya untuk evaluasi akhir; tuning parameter memakai data latih (CV).
- Variasi kualitas di sini adalah **simulasi**; hasil belum tentu mewakili kondisi pengambilan gambar nyata.
- Jika kelas tidak seimbang, lihat juga hasil per kelas, bukan hanya accuracy.

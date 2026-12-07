# Panduan Kontributor

Panduan ini untuk anggota tim yang baru bergabung di proyek **Analisis Robustness Klasifikasi Citra Kayu Menggunakan LBP dan SVM**. Ikuti urutannya dari atas; setup pertama memakan waktu sekitar 20–30 menit (sebagian besar menunggu instalasi library dan unduhan dataset).

Perintah ditulis untuk **Windows (PowerShell)**. Untuk Mac/Linux, perbedaannya dicatat di tempatnya.

---

## 1. Yang perlu disiapkan

| Kebutuhan | Cek dengan | Catatan |
|---|---|---|
| Git | `git --version` | https://git-scm.com/downloads |
| Python 3.10 atau lebih baru | `python --version` | https://www.python.org/downloads (centang *Add Python to PATH*) |
| VS Code | — | Pasang ekstensi **Python** dan **Jupyter** (Microsoft) |
| Akun GitHub | — | https://github.com/signup |
| Ruang disk | — | sekitar 2 GB: dataset (±50 MB) dan virtual environment (±1 GB) |

---

## 2. Akses ke repo

Repo bersifat **private**: https://github.com/AdityaTq/lbp-svm-wood-robustness

Minta pemilik repo (Aditya) mengundang akun GitHub-mu sebagai **collaborator**. Lalu buka email undangan dari GitHub (atau https://github.com/notifications) dan klik **Accept invitation**. Tanpa undangan, repo tidak bisa dibuka maupun di-clone.

---

## 3. Clone repo

Buka PowerShell di folder tempat kamu ingin menyimpan proyek, lalu:

```powershell
git clone https://github.com/AdityaTq/lbp-svm-wood-robustness.git
cd lbp-svm-wood-robustness
code .
```

Saat pertama kali, akan muncul jendela login GitHub di browser; login dengan akun yang sudah menerima undangan.

Atur identitas Git sekali saja (kalau belum pernah):

```powershell
git config --global user.name "Nama Kamu"
git config --global user.email "email@kamu.com"
```

---

## 4. Buat virtual environment dan pasang library

Di terminal VS Code (`` Ctrl+` ``), pastikan posisi terminal ada di folder repo, lalu:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Berhasil kalau prompt diawali `(.venv)`. **Aktivasi ini perlu diulang setiap kali membuka terminal baru.**

- Kalau muncul error *running scripts is disabled*, jalankan sekali `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, lalu ulangi perintah aktivasi.
- Kalau `python` tidak dikenali, coba `py -m venv .venv`.
- Mac/Linux: `python3 -m venv .venv` lalu `source .venv/bin/activate`.

Pilih interpreter di VS Code: `Ctrl+Shift+P` → **Python: Select Interpreter** → pilih yang bertuliskan `.venv`.

---

## 5. Siapkan dataset

Dataset: **Wood Species Dataset** (Barmpoutis, 2019), lisensi **CC BY 4.0**, terbuka untuk umum. Dataset **tidak ada di GitHub**; unduh sendiri dari salah satu sumber:

- Zenodo (sumber asli): https://zenodo.org/records/2545611
- Salinan Drive tim (sudah dalam folder `Train` dan `Test`): https://drive.google.com/drive/folders/19LkwiR8w2Q1cixei7dI2amr6EGAihMSi?usp=sharing

Ekstrak dan letakkan di dalam folder repo sehingga strukturnya persis seperti ini:

```
lbp-svm-wood-robustness/
└── data/
    ├── Train/   1/  2/  ...  12/     (berkas seperti 100_1.jpg)
    └── Test/    1000_1.jpg  1001_1.jpg  ...    (berkas langsung, tanpa subfolder)
```

Pastikan `Train` dan `Test` langsung berada di dalam `data/`, bukan terbungkus satu folder lagi. Nama folder boleh huruf besar atau kecil. Nama berkas berpola `<nomor_foto>_<kelas>.jpg`; di `Test`, kelasnya dibaca dari angka setelah garis bawah.

**Kalau dataset mau disimpan di luar folder repo**, arahkan lewat variabel lingkungan:

```powershell
$env:WOOD_DATASET_DIR = "D:\data\wood"          # berlaku untuk terminal ini saja
setx WOOD_DATASET_DIR "D:\data\wood"            # permanen (buka ulang VS Code setelahnya)
```

Mac/Linux: `export WOOD_DATASET_DIR="/path/ke/wood"`.

Jangan commit dataset ke repo. `.gitignore` sudah menjaganya, tetapi tetap periksa `git status` sebelum `git add .`.

---

## 6. Verifikasi setup

```powershell
pytest -q
python -c "import config; print(config.DATASET_DIR, config.DATASET_DIR.exists())"
python cek_dataset.py
```

Hasil yang benar:
- `6 passed`
- `...\data True` (atau path yang kamu atur)
- `cek_dataset.py` mencetak **Total: 8543 citra | kelas: 12**, ukuran citra `200x200`, dan `Tidak cocok dengan nama folder: 0`

---

## 7. Jalankan eksperimen pertama

```powershell
python run_experiment.py --scales 8,1 16,2 24,3 --name coba_<namamu>
```

Ganti `<namamu>` dengan namamu, misalnya `coba_budi`. Tiap eksperimen **wajib** memakai `--name` yang unik, supaya hasilnya tidak menimpa hasil orang lain. Hasil tersimpan di `results\coba_<namamu>\`.

Baris pertama output harus berbunyi:

```
Mode: train / test dari folder | latih=5708 uji=2835 kelas=12
```

Angka acuan untuk memastikan setup-mu benar (selisih sampai sekitar 1 poin masih wajar karena versi library bisa sedikit berbeda):

| Perintah | Accuracy Original | Blur 3×3 | Noise σ=10 |
|---|---|---|---|
| `python run_experiment.py --scales 8,1 16,2 24,3` (konfigurasi final) | sekitar **77,5%** | sekitar 31,3% | sekitar 9,5% |
| `python run_experiment.py --scales 8,1 16,2 24,3 --augment` | sekitar **75,1%** | sekitar 71,1% | sekitar 43,3% |
| `python run_experiment.py` (baseline bawaan) | sekitar **56,8%** | sekitar 25,8% | sekitar 7,9% |

> **Penting:** konfigurasi bawaan `config.py` masih LBP global (baseline). Untuk konfigurasi final, **selalu** sertakan `--scales 8,1 16,2 24,3`.

Opsi lain yang tersedia:

| Opsi | Fungsi |
|---|---|
| `--grid 4 4` | LBP per sel grid 4×4 |
| `--augment` | latih dengan augmentasi gangguan ringan |
| `--presmooth 1.0` | Gaussian blur σ=1 sebelum LBP |
| `--tune` | grid search SVM (lambat) |
| `--cv` | cetak F1 validasi silang pada data latih |
| `--img-size 200` | pakai ukuran asli 200×200 tanpa resize |
| `python run_severity.py ...` | kurva severity (level gangguan halus) |
| `python analisis_kelas.py ...` | analisis per kelas |

Penjelasan lengkap dan hasil semua eksperimen ada di [README.md](README.md).

---

## 8. Alur kerja Git

**Jangan push langsung ke `main`.** Setiap pekerjaan dikerjakan di branch sendiri.

```powershell
git checkout main
git pull                                   # ambil perubahan terbaru
git checkout -b fitur/nama-singkat         # buat branch, contoh: fitur/presmooth-zenodo

# ... kerjakan, jalankan pytest -q ...

git status                                 # periksa apa yang berubah
git add .
git commit -m "Pesan singkat tentang apa yang diubah"
git push -u origin fitur/nama-singkat
```

Setelah push, buka halaman repo di GitHub, klik **Compare & pull request**, tulis ringkasan perubahan, lalu minta satu anggota lain mereview sebelum di-merge ke `main`.

Sebelum `git add .`, selalu cek `git status`:
- Folder `data/` dan `.venv/` **tidak boleh** muncul (sudah diabaikan `.gitignore`).
- Tidak boleh ada file dataset atau file model besar.
- Hasil eksperimen di `results/` (CSV dan grafik) boleh di-commit.

Peringatan `LF will be replaced by CRLF` di Windows tidak berbahaya dan bisa diabaikan.

Kalau terjadi konflik saat `git pull` atau merge, jangan dipaksa. Kabari anggota tim yang lain.

---

## 9. Aturan tim

- Ubah parameter eksperimen hanya di `config.py`, jangan ditulis langsung di dalam kode lain.
- Jalankan `pytest -q` sebelum membuat Pull Request.
- Satu eksperimen = satu `--name` unik.
- Jangan mengubah dataset atau nama foldernya.
- Jangan commit dataset, token, atau kata sandi.
- Ubah seperlunya saja pada file yang dipakai bersama (`src/`), dan jelaskan perubahannya di deskripsi Pull Request.
- Kalau mengubah cara menghitung hasil, jalankan ulang dan bandingkan dengan angka acuan di bagian 7 agar tidak merusak hasil yang sudah ada.
- Cantumkan sitasi dataset (lihat README) pada laporan.

---

## 10. Pekerjaan yang masih terbuka

Pilih salah satu dan koordinasikan dulu di grup supaya tidak dikerjakan dobel. Status lengkap ada di bagian *Rencana eksperimen* di README.

| Kode | Pekerjaan | Petunjuk |
|---|---|---|
| E8 | Pre-smoothing sebelum LBP pada dataset ini | opsi `--presmooth` sudah ada; jalankan tanpa dan dengan `--augment`, bandingkan lewat `run_severity.py` dan `bandingkan_severity.py` |
| E6 | Cek kemiripan citra Train dan Test (kebocoran) | `cek_dataset.py` baru mendeteksi duplikat persis; cari ukuran kemiripan (mis. jarak fitur terdekat) antara citra uji dan citra latih |
| E9 | Pengulangan untuk rentang kepercayaan | variasikan seed augmentasi dan pelatihan di `src/training.py` dan `config.py` |
| E10 | Degradasi pada resolusi asli (200×200), baru di-resize | `src/degradations.py` dan `src/data_loader.py`; citra kecil sehingga cepat dijalankan |
| — | Perbarui notebook agar memakai konfigurasi final dan opsi augmentasi | `notebooks/01_pipeline_utama.ipynb` |

---

## 11. Pemecahan masalah

| Gejala | Kemungkinan penyebab dan solusi |
|---|---|
| `pytest` atau `python` tidak dikenali, prompt tanpa `(.venv)` | Environment belum aktif. Jalankan `.venv\Scripts\Activate.ps1`. |
| `ModuleNotFoundError: No module named 'src'` atau `'config'` | Terminal tidak berada di folder root repo. Jalankan `cd` ke folder repo. |
| `ModuleNotFoundError: cv2` (atau `skimage`, `sklearn`) | Library belum terpasang di environment ini. Aktifkan `.venv`, lalu `pip install -r requirements.txt`. |
| `ValueError: Tidak ada gambar ditemukan` | Folder `data/` kosong atau salah tingkat. Periksa struktur di bagian 5. |
| `ValueError: Kelas pada train dan test tidak sama` | Nama berkas atau folder kelas tidak konsisten. Jangan ubah dataset; kabari anggota tim. |
| `FileNotFoundError` untuk dataset | `WOOD_DATASET_DIR` menunjuk ke path yang salah. Jalankan perintah verifikasi di bagian 6. |
| `Mode: ... latih=... uji=...` angkanya berbeda dari 5708 dan 2835 | Dataset tidak lengkap atau berbeda versi. Unduh ulang dan cek dengan `python cek_dataset.py`. |
| `git clone` atau `git push` ditolak (*not found* / *permission denied*) | Kamu belum menerima undangan collaborator, atau login dengan akun GitHub yang berbeda. |
| `git push` ditolak (*rejected*, ada perubahan lain di remote) | Jalankan `git pull --rebase`, lalu push lagi. |
| Angka hasil jauh berbeda dari acuan | Pastikan memakai `--scales 8,1 16,2 24,3` dan dataset lengkap (5708 latih, 2835 uji, 12 kelas). |

---

## 12. Contekan perintah

```powershell
# Mulai bekerja
cd lbp-svm-wood-robustness
.venv\Scripts\Activate.ps1
git checkout main
git pull

# Eksperimen
python run_experiment.py --scales 8,1 16,2 24,3 --name <nama_unik>
python run_severity.py   --scales 8,1 16,2 24,3 --name <nama_unik>

# Simpan pekerjaan
pytest -q
git status
git add .
git commit -m "Pesan commit"
git push
```

---

## Alternatif: Google Colab

Kalau laptop tidak kuat, jalankan di Colab. Karena repo **private**, clone memerlukan Personal Access Token (GitHub → Settings → Developer settings → Personal access tokens, izin `repo`). Simpan token di menu **Secrets** Colab dengan nama `GITHUB_TOKEN`, jangan tulis langsung di notebook.

```python
from google.colab import drive, userdata
drive.mount("/content/drive")
token = userdata.get("GITHUB_TOKEN")

!git clone https://{token}@github.com/AdityaTq/lbp-svm-wood-robustness.git
%cd lbp-svm-wood-robustness
!pip install -q -r requirements.txt
```

Untuk dataset: buka tautan Drive tim di bagian 5, klik kanan folder `Data` → **Organize → Add shortcut** → pilih lokasi di Drive-mu. Lalu arahkan program ke folder itu:

```python
import os
os.environ["WOOD_DATASET_DIR"] = "/content/drive/MyDrive/<lokasi shortcut>/Data"
!python run_experiment.py --scales 8,1 16,2 24,3 --name coba_colab
```

Hasil di Colab akan hilang saat sesi berakhir; unduh folder `results/` atau simpan ke Drive. Untuk mengirim perubahan kode ke GitHub, lebih mudah mengerjakannya di laptop dengan alur Git di bagian 8.

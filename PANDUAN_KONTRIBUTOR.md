# Panduan Kontributor

Panduan ini untuk anggota tim yang baru bergabung di proyek **Analisis Robustness Klasifikasi Citra Kayu Menggunakan LBP dan SVM**. Ikuti urutannya dari atas; setup pertama memakan waktu sekitar 30–45 menit (sebagian besar menunggu unduhan dataset dan instalasi library).

Perintah di bawah ditulis untuk **Windows (PowerShell)**. Untuk Mac/Linux, perbedaannya dicatat di tempatnya.

---

## 1. Yang perlu disiapkan

| Kebutuhan | Cek dengan | Catatan |
|---|---|---|
| Git | `git --version` | https://git-scm.com/downloads |
| Python 3.10 atau lebih baru | `python --version` | https://www.python.org/downloads (centang *Add Python to PATH*) |
| VS Code | — | Pasang ekstensi **Python** dan **Jupyter** (Microsoft) |
| Akun GitHub | — | https://github.com/signup |
| Ruang disk | — | sekitar 4–5 GB: dataset (±3 GB) dan virtual environment (±1 GB) |

Kalau drive C hampir penuh, simpan seluruh proyek dan dataset di drive lain (misalnya `D:\Project\`).

---

## 2. Akses ke repo

Repo: https://github.com/AdityaTq/lbp-svm-wood-robustness

- **Kamu sudah diundang sebagai collaborator:** buka email undangan dari GitHub (atau https://github.com/notifications), lalu klik **Accept invitation**. Dengan akses ini kamu bisa membuat branch dan push langsung ke repo.
- **Kamu belum diundang:** repo bisa dibaca dan di-clone tanpa login, tapi tidak bisa di-push. Klik tombol **Fork** di halaman repo, kerjakan di fork milikmu, lalu kirim perubahan lewat Pull Request (lihat bagian 8).

---

## 3. Clone repo

Buka PowerShell di folder tempat kamu ingin menyimpan proyek, lalu:

```powershell
git clone https://github.com/AdityaTq/lbp-svm-wood-robustness.git
cd lbp-svm-wood-robustness
code .
```

Perintah `code .` membuka folder itu di VS Code. Untuk fork, ganti `AdityaTq` dengan username GitHub-mu.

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

Berhasil kalau prompt diawali `(.venv)`.

- Kalau muncul error *running scripts is disabled*, jalankan sekali `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, lalu ulangi perintah aktivasi.
- Kalau `python` tidak dikenali, coba `py -m venv .venv`.
- Mac/Linux: `python3 -m venv .venv` lalu `source .venv/bin/activate`.

Lalu pilih interpreter di VS Code: `Ctrl+Shift+P` → **Python: Select Interpreter** → pilih yang bertuliskan `.venv`.

---

## 5. Siapkan dataset

Dataset **tidak ada di GitHub**. Dataset berasal dari pembimbing KP dan dipakai dengan izin, jadi **jangan dibagikan di luar tim** dan jangan pernah di-commit.

1. Unduh dari: **[ISI LINK GOOGLE DRIVE DI SINI]**
2. Ekstrak dan letakkan di dalam folder repo sehingga strukturnya persis seperti ini:

```
lbp-svm-wood-robustness/
└── data/
    ├── train/   (subfolder per kelas)
    ├── valid/
    └── test/
```

Pastikan `train`, `valid`, dan `test` langsung berada di dalam `data/`, bukan terbungkus satu folder lagi (misalnya `data/data12/train`).

**Kalau dataset mau disimpan di luar folder repo** (misalnya karena ruang C terbatas), arahkan lewat variabel lingkungan:

```powershell
$env:WOOD_DATASET_DIR = "D:\data\data12"          # berlaku untuk terminal ini saja
setx WOOD_DATASET_DIR "D:\data\data12"            # permanen (buka ulang VS Code setelahnya)
```

Mac/Linux: `export WOOD_DATASET_DIR="/path/ke/data12"`.

> Nama folder `7017` dan `N4217` di `test` memang salah nama (seharusnya `7012` dan `N4127`). Koreksinya sudah diatur otomatis lewat `LABEL_ALIASES` di `config.py`. **Jangan ubah nama folder dataset dan jangan ubah pemetaan itu.**

---

## 6. Verifikasi setup

```powershell
pytest -q
python -c "import config; print(config.DATASET_DIR, config.DATASET_DIR.exists())"
```

Hasil yang benar:
- `5 passed`
- `...\data True` (atau path yang kamu atur)

Opsional, memeriksa isi dataset (ukuran citra per kelas, duplikat):

```powershell
python cek_dataset.py
```

Harus terlihat **12 kelas** dan `Duplikat lintas split : 0`.

---

## 7. Jalankan eksperimen pertama

Pembacaan dataset (citra beresolusi tinggi) memakan **beberapa menit tanpa tampilan apa pun**. Jangan ditutup atau di-`Ctrl+C` selama menunggu.

```powershell
python run_experiment.py --scales 8,1 16,2 24,3 --name coba_<namamu>
```

Ganti `<namamu>` dengan namamu, misalnya `coba_budi`. Tiap eksperimen **wajib** memakai `--name` yang unik, supaya hasilnya tidak menimpa hasil orang lain. Hasil tersimpan di `results\coba_<namamu>\`.

Angka acuan untuk memastikan setup-mu benar (selisih sampai sekitar 1 poin masih wajar karena versi library bisa sedikit berbeda):

| Perintah | Accuracy Original | Blur 3×3 |
|---|---|---|
| `python run_experiment.py --scales 8,1 16,2 24,3` (konfigurasi final) | sekitar **98,2%** | sekitar 10,8% |
| `python run_experiment.py` (baseline bawaan) | sekitar **88,8%** | sekitar 9,4% |

Baris pertama output harus berbunyi:

```
Mode: train(+valid) / test dari folder | latih=1906 uji=223 kelas=12
```

Kalau angkanya jauh berbeda, periksa dulu struktur folder dataset (bagian 5) sebelum mencari penyebab lain.

> **Penting:** konfigurasi bawaan `config.py` masih LBP global (baseline). Untuk konfigurasi final, **selalu** sertakan `--scales 8,1 16,2 24,3`.

Opsi lain yang tersedia:

| Opsi | Fungsi |
|---|---|
| `--grid 4 4` | LBP per sel grid 4×4 |
| `--augment` | latih dengan augmentasi gangguan ringan |
| `--presmooth 1.0` | Gaussian blur σ=1 sebelum LBP |
| `--tune` | grid search SVM (lambat) |
| `python run_severity.py ...` | kurva severity (level gangguan halus) |

Penjelasan lengkap dan hasil semua eksperimen ada di [README.md](README.md).

---

## 8. Alur kerja Git

**Jangan push langsung ke `main`.** Setiap pekerjaan dikerjakan di branch sendiri.

```powershell
git checkout main
git pull                                   # ambil perubahan terbaru
git checkout -b fitur/nama-singkat         # buat branch, contoh: fitur/analisis-per-kelas

# ... kerjakan, jalankan pytest -q ...

git status                                 # periksa apa yang berubah
git add .
git commit -m "Pesan singkat tentang apa yang diubah"
git push -u origin fitur/nama-singkat
```

Setelah push, buka halaman repo di GitHub, klik **Compare & pull request**, tulis ringkasan perubahan, lalu minta satu anggota lain mereview sebelum di-merge ke `main`.

Sebelum `git add .`, selalu cek `git status`:
- Folder `data/` dan `.venv/` **tidak boleh** muncul (sudah diabaikan `.gitignore`).
- Tidak boleh ada file gambar kayu atau file model besar.
- Hasil eksperimen di `results/` (CSV dan grafik) boleh di-commit.

Peringatan `LF will be replaced by CRLF` di Windows tidak berbahaya dan bisa diabaikan.

Kalau terjadi konflik saat `git pull` atau merge, jangan dipaksa. Kabari anggota tim yang lain.

---

## 9. Aturan tim

- Ubah parameter eksperimen hanya di `config.py`, jangan ditulis langsung di dalam kode lain.
- Jalankan `pytest -q` sebelum membuat Pull Request.
- Satu eksperimen = satu `--name` unik.
- Jangan mengubah dataset, nama foldernya, atau `LABEL_ALIASES`.
- Jangan commit dataset, token, atau kata sandi.
- Ubah seperlunya saja pada file yang dipakai bersama (`src/`), dan jelaskan perubahannya di deskripsi Pull Request.
- Kalau mengubah cara menghitung hasil, jalankan ulang dan bandingkan dengan angka acuan di bagian 7 agar tidak merusak hasil yang sudah ada.

---

## 10. Pekerjaan yang masih terbuka

Pilih salah satu dan koordinasikan dulu di grup supaya tidak dikerjakan dobel. Status lengkap ada di bagian *Rencana eksperimen* di README.

| Kode | Pekerjaan | Petunjuk |
|---|---|---|
| E5 | Analisis per kelas | `results/*/cm_original.png` sudah ada; bandingkan kelas `6171631` dan `N4127` (foto 3456×3456) dengan kelas lain |
| E6 | Cek kemiripan antar foto (kebocoran data) | `cek_dataset.py` baru mendeteksi duplikat persis; cari kemiripan hasil crop atau papan yang sama |
| E9 | Beberapa pembagian data acak | perlu menyesuaikan `src/data_loader.py` dan mengulang eksperimen untuk rentang kepercayaan |
| E10 | Degradasi pada resolusi asli, baru di-resize | `src/degradations.py` dan `src/data_loader.py`; lebih lambat karena citra asli 2160 atau 3456 piksel |

---

## 11. Pemecahan masalah

| Gejala | Kemungkinan penyebab dan solusi |
|---|---|
| `ModuleNotFoundError: No module named 'src'` atau `'config'` | Terminal tidak berada di folder root repo. Jalankan `cd` ke folder repo. |
| `ModuleNotFoundError: cv2` (atau `skimage`, `sklearn`) | Environment belum aktif atau library belum terpasang. Aktifkan `.venv`, lalu `pip install -r requirements.txt`. |
| `ValueError: Tidak ada gambar ditemukan` | Folder `data/` kosong atau salah tingkat. Periksa struktur di bagian 5. |
| `ValueError: Kelas pada train dan test tidak sama` | Nama folder kelas tidak konsisten antar split. Jangan ubah dataset; kabari anggota tim. |
| `FileNotFoundError` untuk dataset | `WOOD_DATASET_DIR` menunjuk ke path yang salah. Jalankan perintah verifikasi di bagian 6. |
| Program "diam" saat dijalankan | Normal: membaca ratusan foto besar butuh beberapa menit. Tunggu. |
| Prompt tidak diawali `(.venv)` | Jalankan `.venv\Scripts\Activate.ps1` lagi. |
| `git push` ditolak (*permission denied*) | Kamu belum menerima undangan collaborator, atau bukan collaborator. Gunakan Fork (bagian 2). |
| `git push` ditolak (*rejected*, ada perubahan lain di remote) | Jalankan `git pull --rebase`, lalu push lagi. |
| Angka hasil jauh berbeda dari acuan | Pastikan memakai `--scales 8,1 16,2 24,3` dan dataset lengkap (1906 latih, 223 uji, 12 kelas). |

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

Kalau laptop tidak kuat atau ruang disk terbatas, jalankan di Colab. Repo bersifat publik, jadi clone tidak butuh token:

```python
from google.colab import drive
drive.mount("/content/drive")

!git clone https://github.com/AdityaTq/lbp-svm-wood-robustness.git
%cd lbp-svm-wood-robustness
!pip install -q -r requirements.txt
```

Dataset dibaca dari Google Drive. Jika path-nya berbeda dari `/content/drive/MyDrive/Project Sains data/Copy of data12`, atur sebelum menjalankan:

```python
import os
os.environ["WOOD_DATASET_DIR"] = "/content/drive/MyDrive/<lokasi dataset-mu>"
!python run_experiment.py --scales 8,1 16,2 24,3 --name coba_colab
```

Hasil di Colab akan hilang saat sesi berakhir; unduh folder `results/` atau simpan ke Drive. Untuk mengirim perubahan kode ke GitHub dari Colab, lebih mudah mengerjakannya di laptop dengan alur Git di bagian 8.

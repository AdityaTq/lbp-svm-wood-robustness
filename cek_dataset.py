"""Cek dataset: (1) ukuran & ukuran file citra per kelas, (2) duplikat persis antar split.

Tujuan: mendeteksi kemungkinan 'jalan pintas' (kelas berbeda memiliki resolusi/kompresi
yang berbeda) dan kebocoran data (gambar identik ada di train dan test).

Jalankan:  python cek_dataset.py
Hasil: dicetak di terminal + results/cek_dataset.csv
"""
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd
from PIL import Image

import config
from src.data_loader import IMAGE_EXTENSIONS

root = Path(config.DATASET_DIR)
aliases = getattr(config, "LABEL_ALIASES", {})

rows, hashes = [], defaultdict(list)
for split in ("train", "valid", "test"):
    sdir = root / split
    if not sdir.exists():
        continue
    for cdir in sorted(p for p in sdir.iterdir() if p.is_dir()):
        label = aliases.get(cdir.name, cdir.name)
        for f in cdir.rglob("*"):
            if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS:
                with Image.open(f) as im:
                    size = im.size
                    fmt = im.format
                data = f.read_bytes()
                hashes[hashlib.md5(data).hexdigest()].append((split, label, f.name))
                rows.append({"split": split, "kelas": label, "lebar": size[0],
                             "tinggi": size[1], "format": fmt, "kb": len(data) / 1024})

df = pd.DataFrame(rows)
df["ukuran"] = df["lebar"].astype(str) + "x" + df["tinggi"].astype(str)

print("\n== Per kelas: jumlah, ukuran citra terbanyak, jumlah ukuran berbeda, rata-rata KB ==")
summary = df.groupby("kelas").agg(
    jumlah=("kb", "size"),
    ukuran_terbanyak=("ukuran", lambda s: s.value_counts().index[0]),
    n_ukuran_berbeda=("ukuran", "nunique"),
    format_terbanyak=("format", lambda s: s.value_counts().index[0]),
    rata2_KB=("kb", "mean"),
).round(1)
print(summary.to_string())

multi = summary[summary["n_ukuran_berbeda"] > 1].index
for k in multi:
    print(f"\n== Kelas {k} memiliki lebih dari satu ukuran: sebaran per split ==")
    print(pd.crosstab(df[df["kelas"] == k]["split"], df[df["kelas"] == k]["ukuran"]).to_string())

print("\n== Sebaran ukuran per split (semua kelas) ==")
print(pd.crosstab(df["split"], df["ukuran"]).to_string())

dups = {h: v for h, v in hashes.items() if len(v) > 1}
cross = {h: v for h, v in dups.items() if len({x[0] for x in v}) > 1}
print("\n== Duplikat persis (isi file identik) ==")
print(f"Grup duplikat total       : {len(dups)}")
print(f"Duplikat lintas split     : {len(cross)}  (inilah yang berbahaya: gambar sama di train & test)")
for h, v in list(cross.items())[:10]:
    print("  ", v)

config.OUTPUT_DIR.mkdir(exist_ok=True)
summary.to_csv(config.OUTPUT_DIR / "cek_dataset.csv")
print("\nTersimpan di", config.OUTPUT_DIR / "cek_dataset.csv")
print("Catatan: ini hanya mendeteksi duplikat PERSIS. Gambar hasil augmentasi/crop dari foto yang sama tidak terdeteksi.")
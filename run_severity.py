"""E4 - Kurva severity: akurasi sebagai fungsi tingkat gangguan (level halus).

Model dilatih SEKALI pada citra bersih, lalu diuji pada banyak level gangguan
supaya terlihat di mana tepatnya model mulai gagal.

Contoh:
    python run_severity.py
    python run_severity.py --grid 4 4 --name severity_grid4x4
Hasil: results/<name>/severity.csv dan severity.png
"""
import argparse

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score

import config
from src.data_loader import load_dataset
from src.degradations import (change_brightness, change_contrast,
                              gaussian_blur_sigma, gaussian_noise,
                              reduce_resolution)
from src.features import extract_features
from src.model import build_model

# (judul, label sumbu x, daftar level, fungsi(img, level, rng), apakah acak)
SWEEPS = {
    "Gaussian noise": ("Sigma noise", [0, 1, 2, 3, 5, 8, 10, 15, 25],
                       lambda im, v, rng: gaussian_noise(im, v, rng) if v > 0 else im.copy(), True),
    "Gaussian blur": ("Sigma blur", [0, 0.3, 0.5, 0.75, 1.0, 1.5, 2.0],
                      lambda im, v, rng: gaussian_blur_sigma(im, v), False),
    "Resolusi": ("Ukuran sisi (piksel)", [128, 112, 96, 80, 64, 48, 32],
                 lambda im, v, rng: reduce_resolution(im, int(v)) if v < 128 else im.copy(), False),
    "Brightness": ("Faktor kecerahan", [0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5],
                   lambda im, v, rng: change_brightness(im, v), False),
    "Contrast": ("Faktor kontras", [0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5],
                 lambda im, v, rng: change_contrast(im, v), False),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grid", nargs=2, type=int, default=list(config.LBP_GRID))
    ap.add_argument("--name", default="severity")
    ap.add_argument("--dataset", default=None)
    args = ap.parse_args()
    grid, scales = tuple(args.grid), config.LBP_SCALES
    out = config.OUTPUT_DIR / args.name
    out.mkdir(parents=True, exist_ok=True)

    X_tr, X_te, y_tr, y_te = load_dataset(args.dataset or config.DATASET_DIR,
                                          config.IMG_SIZE, config.SEED)
    model = build_model(**config.SVM_DEFAULT).fit(
        extract_features(X_tr, scales, grid, config.LBP_METHOD), y_tr)

    rows = []
    for title, (xlabel, levels, fn, is_random) in SWEEPS.items():
        n_runs = config.N_NOISE_RUNS if is_random else 1
        for v in levels:
            accs, f1s = [], []
            for r in range(n_runs):
                rng = np.random.default_rng(config.SEED + r)
                feats = extract_features([fn(im, v, rng) for im in X_te],
                                         scales, grid, config.LBP_METHOD)
                pred = model.predict(feats)
                accs.append(accuracy_score(y_te, pred))
                f1s.append(f1_score(y_te, pred, average="macro", zero_division=0))
            rows.append({"Gangguan": title, "Level": v,
                         "Accuracy": np.mean(accs), "Accuracy std": np.std(accs),
                         "F1-macro": np.mean(f1s), "N run": n_runs})
            print(f"{title:15s} level={v:<6} acc={np.mean(accs):.4f}", flush=True)

    df = pd.DataFrame(rows)
    df.to_csv(out / "severity.csv", index=False)

    fig, axes = plt.subplots(2, 3, figsize=(15, 8))
    for ax, (title, (xlabel, *_)) in zip(axes.ravel(), SWEEPS.items()):
        d = df[df["Gangguan"] == title]
        ax.errorbar(range(len(d)), d["Accuracy"], yerr=d["Accuracy std"], marker="o", capsize=3)
        ax.set_xticks(range(len(d)))
        ax.set_xticklabels(d["Level"], rotation=45)
        ax.set_ylim(0, 1)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Accuracy")
        ax.set_title(title)
        ax.grid(alpha=0.3)
    axes.ravel()[-1].axis("off")
    plt.tight_layout()
    fig.savefig(out / "severity.png", dpi=150)
    print("Hasil disimpan di", out)


if __name__ == "__main__":
    main()
"""Jalankan seluruh pipeline dari terminal (alternatif notebook).

Contoh:
    python run_experiment.py                       # baseline LBP global
    python run_experiment.py --grid 4 4            # LBP grid 4x4
    python run_experiment.py --scales 8,1 16,2     # multi-scale
    python run_experiment.py --tune                # tuning SVM dengan CV
    python run_experiment.py --name lbp_grid4x4    # nama eksperimen -> results/<name>/
"""
import argparse

import config
from src.data_loader import load_dataset
from src.evaluate import plot_accuracy, plot_confusion, plot_drop, run_robustness
from src.features import extract_features
from src.model import build_model, tune_model


def parse_scales(items):
    return [tuple(int(v) for v in s.split(",")) for s in items]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grid", nargs=2, type=int, default=list(config.LBP_GRID))
    ap.add_argument("--scales", nargs="+", default=None, help="contoh: 8,1 16,2")
    ap.add_argument("--tune", action="store_true")
    ap.add_argument("--name", default="baseline")
    ap.add_argument("--dataset", default=None)
    args = ap.parse_args()

    grid = tuple(args.grid)
    scales = parse_scales(args.scales) if args.scales else config.LBP_SCALES
    dataset_dir = args.dataset or config.DATASET_DIR
    out = config.OUTPUT_DIR / args.name
    out.mkdir(parents=True, exist_ok=True)

    X_tr, X_te, y_tr, y_te = load_dataset(dataset_dir, config.IMG_SIZE, config.SEED)
    F_tr = extract_features(X_tr, scales, grid, config.LBP_METHOD)

    if args.tune:
        model, _ = tune_model(F_tr, y_tr, config.SVM_GRID, config.CV_FOLDS, config.SEED)
    else:
        model = build_model(**config.SVM_DEFAULT).fit(F_tr, y_tr)

    summary, preds = run_robustness(
        model, X_te, y_te, seed=config.SEED, n_noise_runs=config.N_NOISE_RUNS,
        scales=scales, grid=grid, method=config.LBP_METHOD)

    print(summary.round(4).to_string(index=False))
    summary.to_csv(out / "hasil_robustness.csv", index=False)
    plot_accuracy(summary, out / "accuracy.png")
    plot_drop(summary, out / "penurunan_accuracy.png")
    plot_confusion(y_te, preds["Original"], model.classes_,
                   "Confusion Matrix - Original", out / "cm_original.png")
    print("Hasil disimpan di", out)


if __name__ == "__main__":
    main()

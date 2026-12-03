"""Membaca dataset citra kayu (subfolder = label kelas).

Semua citra langsung diubah ke grayscale dan di-resize ke IMG_SIZE saat dibaca.
Dengan begitu degradasi kualitas (blur, noise, dll.) selalu diterapkan pada
citra ukuran yang sama, tidak bergantung pada resolusi asli dataset.
"""
from pathlib import Path

import cv2
import numpy as np
from sklearn.model_selection import train_test_split

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def preprocess_image(image_bgr, img_size):
    """BGR -> grayscale -> resize. Mengembalikan array uint8 2D."""
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    return cv2.resize(gray, img_size, interpolation=cv2.INTER_AREA)


def read_split(split_dir, img_size):
    """Baca satu split (train/valid/test). Return (list citra gray, list label)."""
    split_dir = Path(split_dir)
    images, labels = [], []
    if not split_dir.exists():
        return images, labels

    for class_dir in sorted(p for p in split_dir.iterdir() if p.is_dir()):
        paths = sorted(
            p for p in class_dir.rglob("*")
            if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
        )
        for path in paths:
            img = cv2.imread(str(path))
            if img is None:
                print("Peringatan: gambar tidak terbaca:", path)
                continue
            images.append(preprocess_image(img, img_size))
            labels.append(class_dir.name)
    return images, labels


def load_dataset(dataset_dir, img_size, seed=42, test_size=0.20):
    """Return X_train, X_test, y_train, y_test (X berupa list citra gray).

    - Jika ada folder train & test: train(+valid) dipakai melatih, test untuk uji.
    - Jika tidak: subfolder kelas dibaca langsung lalu dibagi stratified.
    """
    dataset_dir = Path(dataset_dir)
    if not dataset_dir.exists():
        raise FileNotFoundError(f"Folder dataset tidak ditemukan: {dataset_dir}")

    train_dir, valid_dir, test_dir = (dataset_dir / n for n in ("train", "valid", "test"))

    if train_dir.exists() and test_dir.exists():
        X_train, y_train = read_split(train_dir, img_size)
        X_valid, y_valid = read_split(valid_dir, img_size)
        X_train += X_valid
        y_train += y_valid
        X_test, y_test = read_split(test_dir, img_size)
        if not X_train or not X_test:
            raise ValueError("Data train atau test kosong. Periksa struktur folder.")
        mode = "train(+valid) / test dari folder"
    else:
        X_all, y_all = read_split(dataset_dir, img_size)
        if not X_all:
            raise ValueError("Tidak ada gambar ditemukan di " + str(dataset_dir))
        X_train, X_test, y_train, y_test = train_test_split(
            X_all, y_all, test_size=test_size, random_state=seed, stratify=y_all
        )
        mode = f"split stratified {int((1 - test_size) * 100)}:{int(test_size * 100)}"

    print(f"Mode: {mode} | latih={len(X_train)} uji={len(X_test)} "
          f"kelas={len(set(y_train))}")
    return X_train, X_test, np.array(y_train), np.array(y_test)

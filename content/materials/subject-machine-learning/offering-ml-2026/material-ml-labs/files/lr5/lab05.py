# -*- coding: utf-8 -*-
"""Lab 5: clustering of the water-treatment dataset."""

import os
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, DBSCAN, KMeans
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    calinski_harabasz_score,
    davies_bouldin_score,
    silhouette_score,
)
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "water_treatment_plant", "water-treatment.data")
PLOTS_DIR = os.path.join(BASE, "plots")
os.makedirs(PLOTS_DIR, exist_ok=True)

report_lines = []


def log(text=""):
    print(text)
    report_lines.append(str(text))


def load_and_scale():
    df = pd.read_csv(
        DATA_FILE,
        header=None,
        na_values=["?"],
    )
    dates = df.iloc[:, 0]
    X_raw = df.iloc[:, 1:].astype(float)

    imputer = SimpleImputer(strategy="median")
    X_imputed = imputer.fit_transform(X_raw)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_imputed)
    return dates, X_scaled, X_raw


def clustering_metrics(X, labels):
    labels = np.asarray(labels)
    unique = np.unique(labels)
    unique = unique[unique != -1]
    if len(unique) < 2 or len(unique) >= len(X):
        return np.nan, np.nan, np.nan

    mask = np.asarray(labels) != -1
    if mask.sum() < 2 or len(np.unique(labels[mask])) < 2:
        return np.nan, np.nan, np.nan

    return (
        silhouette_score(X[mask], labels[mask]),
        davies_bouldin_score(X[mask], labels[mask]),
        calinski_harabasz_score(X[mask], labels[mask]),
    )


def plot_kmeans_selection(k_values, inertias, silhouettes):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].plot(k_values, inertias, "o-", color="#4C78A8")
    axes[0].set_title("KMeans: elbow criterion")
    axes[0].set_xlabel("Количество кластеров k")
    axes[0].set_ylabel("Inertia")
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(k_values, silhouettes, "o-", color="#F58518")
    axes[1].set_title("KMeans: silhouette score")
    axes[1].set_xlabel("Количество кластеров k")
    axes[1].set_ylabel("Silhouette")
    axes[1].grid(True, alpha=0.3)
    fig.tight_layout()
    path = os.path.join(PLOTS_DIR, "kmeans_selection.png")
    fig.savefig(path, dpi=140)
    plt.close(fig)
    log("  график сохранён: plots/kmeans_selection.png")


def plot_pca(X, labels, title, filename):
    pca = PCA(n_components=2, random_state=42)
    points = pca.fit_transform(X)
    plt.figure(figsize=(8, 6))
    unique_labels = np.unique(labels)
    palette = plt.colormaps["tab20"]

    for i, label in enumerate(unique_labels):
        name = "Шум" if label == -1 else f"Кластер {label}"
        mask = labels == label
        color = "black" if label == -1 else palette(i % 20)
        marker = "x" if label == -1 else "o"
        plt.scatter(
            points[mask, 0],
            points[mask, 1],
            s=28,
            c=[color],
            marker=marker,
            alpha=0.75,
            label=name,
        )

    plt.title(title)
    plt.xlabel(f"PC1 ({pca.explained_variance_ratio_[0]:.1%})")
    plt.ylabel(f"PC2 ({pca.explained_variance_ratio_[1]:.1%})")
    plt.legend(fontsize=8, ncol=2)
    plt.grid(True, alpha=0.25)
    plt.tight_layout()
    path = os.path.join(PLOTS_DIR, filename)
    plt.savefig(path, dpi=140)
    plt.close()
    log(f"  график сохранён: plots/{filename}")


def plot_kmeans_boundaries(X, model, labels, filename):
    pca = PCA(n_components=2, random_state=42)
    points = pca.fit_transform(X)
    centers = pca.transform(model.cluster_centers_)

    padding = 0.08
    x_min, x_max = points[:, 0].min(), points[:, 0].max()
    y_min, y_max = points[:, 1].min(), points[:, 1].max()
    x_pad = (x_max - x_min) * padding
    y_pad = (y_max - y_min) * padding
    xx, yy = np.meshgrid(
        np.linspace(x_min - x_pad, x_max + x_pad, 250),
        np.linspace(y_min - y_pad, y_max + y_pad, 250),
    )
    grid_2d = np.column_stack((xx.ravel(), yy.ravel()))
    grid_full = pca.inverse_transform(grid_2d)
    regions = model.predict(grid_full).reshape(xx.shape)

    plt.figure(figsize=(9, 7))
    plt.contourf(xx, yy, regions, alpha=0.16, cmap="tab20")
    plt.contour(xx, yy, regions, levels=np.arange(model.n_clusters - 1) + 0.5,
                colors="gray", linewidths=0.8, alpha=0.8)
    plt.scatter(
        points[:, 0],
        points[:, 1],
        c=labels,
        cmap="tab20",
        s=28,
        alpha=0.75,
        edgecolors="white",
        linewidths=0.25,
    )
    plt.scatter(
        centers[:, 0],
        centers[:, 1],
        marker="X",
        s=240,
        c="red",
        edgecolors="black",
        linewidths=1.2,
        label="Центроиды",
        zorder=3,
    )
    plt.title("KMeans: центроиды и границы кластеров (PCA-проекция)")
    plt.xlabel(f"PC1 ({pca.explained_variance_ratio_[0]:.1%})")
    plt.ylabel(f"PC2 ({pca.explained_variance_ratio_[1]:.1%})")
    plt.legend()
    plt.grid(True, alpha=0.2)
    plt.tight_layout()
    path = os.path.join(PLOTS_DIR, filename)
    plt.savefig(path, dpi=140)
    plt.close()
    log(
        f"  график сохранён: plots/{filename} "
        "(границы аппроксимированы в PCA-проекции)"
    )


def main():
    dates, X, X_raw = load_and_scale()
    log("Лабораторная работа №5. Алгоритмы кластеризации")
    log(f"Объектов: {len(X)}, исходных признаков: {X_raw.shape[1]}")
    log(
        f"Пропущенных значений до заполнения: "
        f"{int(X_raw.isna().sum().sum())}"
    )
    log("Предобработка: median imputation + StandardScaler")

    comparison = []

    # 1. KMeans: подбор k.
    log("\n=== Алгоритм 1: KMeans ===")
    k_values = list(range(2, 11))
    inertias = []
    k_silhouettes = []
    k_labels_by_k = {}
    for k in k_values:
        model = KMeans(n_clusters=k, n_init=20, random_state=42)
        labels = model.fit_predict(X)
        k_labels_by_k[k] = labels
        inertias.append(model.inertia_)
        silhouette, db, ch = clustering_metrics(X, labels)
        k_silhouettes.append(silhouette)
        log(
            f"k={k}: silhouette={silhouette:.4f}, "
            f"Davies-Bouldin={db:.4f}, CH={ch:.2f}"
        )
    plot_kmeans_selection(k_values, inertias, k_silhouettes)

    valid_k = [
        (k, score)
        for k, score in zip(k_values, k_silhouettes)
        if not np.isnan(score)
    ]
    best_k = max(valid_k, key=lambda item: item[1])[0]
    k_labels = k_labels_by_k[best_k]
    k_metrics = clustering_metrics(X, k_labels)
    comparison.append(("KMeans", best_k, k_metrics))
    kmeans_model = KMeans(n_clusters=best_k, n_init=20, random_state=42)
    kmeans_model.fit(X)
    log(f"Лучшее k по silhouette: {best_k}")
    plot_pca(
        X,
        k_labels,
        f"KMeans (k={best_k}, StandardScaler)",
        "kmeans_pca.png",
    )
    plot_kmeans_boundaries(
        X,
        kmeans_model,
        k_labels,
        "kmeans_centroids_boundaries.png",
    )

    # 2. AgglomerativeClustering: linkage и k.
    log("\n=== Алгоритм 2: Agglomerative Clustering ===")
    agglomerative_best = None
    for linkage in ("ward", "average", "complete"):
        for k in range(2, 8):
            model = AgglomerativeClustering(
                n_clusters=k,
                linkage=linkage,
            )
            labels = model.fit_predict(X)
            silhouette, db, ch = clustering_metrics(X, labels)
            if np.isnan(silhouette):
                continue
            candidate = (silhouette, linkage, k, labels)
            if agglomerative_best is None or candidate[0] > agglomerative_best[0]:
                agglomerative_best = candidate
            log(
                f"linkage={linkage:7s}, k={k}: silhouette={silhouette:.4f}, "
                f"Davies-Bouldin={db:.4f}, CH={ch:.2f}"
            )

    _, ag_linkage, ag_k, ag_labels = agglomerative_best
    ag_metrics = clustering_metrics(X, ag_labels)
    comparison.append(("Agglomerative", ag_k, ag_metrics))
    log(
        f"Лучшая конфигурация: linkage={ag_linkage}, k={ag_k}, "
        f"silhouette={ag_metrics[0]:.4f}"
    )
    plot_pca(
        X,
        ag_labels,
        f"Agglomerative ({ag_linkage}, k={ag_k})",
        "agglomerative_pca.png",
    )

    # 3. DBSCAN: eps и min_samples.
    log("\n=== Алгоритм 3: DBSCAN ===")
    dbscan_best = None
    for eps in (1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 7.0):
        for min_samples in (2, 5, 10, 15):
            model = DBSCAN(eps=eps, min_samples=min_samples)
            labels = model.fit_predict(X)
            clusters = len(set(labels)) - (1 if -1 in labels else 0)
            noise = int(np.sum(labels == -1))
            silhouette, db, ch = clustering_metrics(X, labels)
            if np.isnan(silhouette):
                continue
            candidate = (silhouette, eps, min_samples, labels)
            if dbscan_best is None or candidate[0] > dbscan_best[0]:
                dbscan_best = candidate
            log(
                f"eps={eps:.1f}, min_samples={min_samples}: "
                f"clusters={clusters}, noise={noise}, "
                f"silhouette={silhouette:.4f}"
            )

    if dbscan_best is None:
        raise RuntimeError("Для всех проверенных параметров DBSCAN нет 2 кластеров.")

    _, db_eps, db_min_samples, db_labels = dbscan_best
    db_metrics = clustering_metrics(X, db_labels)
    db_clusters = len(set(db_labels)) - (1 if -1 in db_labels else 0)
    comparison.append(("DBSCAN", db_clusters, db_metrics))
    log(
        f"Лучшая конфигурация: eps={db_eps:.1f}, "
        f"min_samples={db_min_samples}, clusters={db_clusters}, "
        f"noise={int(np.sum(db_labels == -1))}"
    )
    plot_pca(
        X,
        db_labels,
        f"DBSCAN (eps={db_eps:.1f}, min_samples={db_min_samples})",
        "dbscan_pca.png",
    )

    log("\n=== Сравнение алгоритмов ===")
    for name, clusters, metrics in comparison:
        silhouette, db, ch = metrics
        log(
            f"{name}: clusters={clusters}, silhouette={silhouette:.4f}, "
            f"Davies-Bouldin={db:.4f}, CH={ch:.2f}"
        )

    best_method = max(comparison, key=lambda item: item[2][0])
    log(
        f"\nНаилучший алгоритм по silhouette: {best_method[0]} "
        f"(значение {best_method[2][0]:.4f})."
    )
    log(
        "Для итогового вывода silhouette следует рассматривать вместе с "
        "Davies-Bouldin (меньше лучше) и Calinski-Harabasz (больше лучше)."
    )

    with open(
        os.path.join(BASE, "report.txt"),
        "w",
        encoding="utf-8",
    ) as report:
        report.write("\n".join(report_lines) + "\n")
    log("\nОтчёт сохранён: report.txt")


if __name__ == "__main__":
    main()

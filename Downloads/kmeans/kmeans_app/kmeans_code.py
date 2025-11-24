from __future__ import print_function
import io
import base64
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.spatial.distance import cdist


# --- Data generation helper ---
def generate_data(seed=11, N=100):
    np.random.seed(seed)
    means = [[2, 2], [8, 3], [3, 6]]
    cov = [[1, 0], [0, 1]]
    X0 = np.random.multivariate_normal(means[0], cov, N)
    X1 = np.random.multivariate_normal(means[1], cov, N)
    X2 = np.random.multivariate_normal(means[2], cov, N)
    X = np.concatenate((X0, X1, X2), axis=0)
    K = 3
    original_label = np.asarray([0]*N + [1]*N + [2]*N).T
    return X, original_label, K


def _plot_to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight')
    plt.close(fig)
    buf.seek(0)
    img_base64 = base64.b64encode(buf.getvalue()).decode('ascii')
    return img_base64


def plot_base64(X, label):
    fig, ax = plt.subplots(figsize=(6, 4))
    K_val = int(np.amax(label) + 1) if label.size > 0 else 0
    if K_val > 0:
        X0_plot = X[label == 0, :]
        if X0_plot.size:
            ax.plot(X0_plot[:, 0], X0_plot[:, 1], 'b^', markersize=4, label='Cluster 1', alpha=.8)
    if K_val > 1:
        X1_plot = X[label == 1, :]
        if X1_plot.size:
            ax.plot(X1_plot[:, 0], X1_plot[:, 1], 'go', markersize=4, label='Cluster 2', alpha=.8)
    if K_val > 2:
        X2_plot = X[label == 2, :]
        if X2_plot.size:
            ax.plot(X2_plot[:, 0], X2_plot[:, 1], 'rs', markersize=4, label='Cluster 3', alpha=.8)

    ax.set_aspect('equal', 'box')
    ax.set_ylabel('Truc Y')
    ax.set_xlabel('Truc X')
    ax.set_title('Bang hien thi chi so')
    ax.legend()
    return _plot_to_base64(fig)


def kmeans_init_centers(X, K):
    return X[np.random.choice(X.shape[0], K, replace=False)]


def kmeans_assign_labels(X, centers):
    D = cdist(X, centers)
    return np.argmin(D, axis=1)


def kmeans_update_centers(X, labels, K):
    centers = np.zeros((K, X.shape[1]))
    for k in range(K):
        Xk = X[labels == k, :]
        if len(Xk) > 0:
            centers[k, :] = np.mean(Xk, axis=0)
    return centers


def has_converged(centers, new_centers, tol=1e-6):
    return np.allclose(centers, new_centers, atol=tol)


def kmeans(X, K, max_iters=100):
    centers = kmeans_init_centers(X, K)
    it = 0
    while True:
        labels = kmeans_assign_labels(X, centers)
        new_centers = kmeans_update_centers(X, labels, K)
        if has_converged(centers, new_centers) or it >= max_iters:
            break
        centers = new_centers
        it += 1
    return centers, labels, it
import matplotlib
matplotlib.use('Agg')  # fix GUI warning
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import io, base64
import os
from django.shortcuts import render

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def PCA(df, fn=2):
    X = df.values
    mu = X.mean(axis=0)
    f = X - mu
    A = np.dot(f.T, f)
    w, v = np.linalg.eig(A)
    idx = np.argsort(w)[::-1]
    w = w[idx]
    v = v[:, idx]
    if fn != 0:
        v = v[:, :fn]  # lấy fn components đầu
    B = np.dot(f, v)
    return B, w, v, mu

def upload_file(request):
    result_list = None
    img = None

    # Đường dẫn file mặc định
    data_path = os.path.join(BASE_DIR, 'pca_app', 'data', 'data_train.txt')

    # Chỉ cần mở file, không cần upload
    df = pd.read_csv(data_path, sep='\t', index_col=0)
    B, w, v, mu = PCA(df, 2)

    # Chỉ lấy phần thực để tránh ComplexWarning
    B = np.real(B)

    result_list = B.tolist()

    # Vẽ scatter plot 2D
    plt.figure()
    plt.scatter(B[:,0], B[:,1])
    plt.xlabel('PC1')
    plt.ylabel('PC2')
    plt.title('PCA 2D')

    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    img = base64.b64encode(buf.getvalue()).decode()
    plt.close()

    return render(request, 'pca_app/upload.html', {'form': None, 'result': result_list, 'img': img})

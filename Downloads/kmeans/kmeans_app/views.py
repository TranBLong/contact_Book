from django.shortcuts import render
from .kmeans_code import generate_data, kmeans, plot_base64

def home(request):
    X, original_label, K = generate_data()

    # Vẽ dữ liệu gốc
    original_chart = plot_base64(X, original_label)

    clustered_chart = None
    centers = None
    it = None

    if request.method == 'POST':
        centers, labels, it = kmeans(X, K)
        clustered_chart = plot_base64(X, labels)

    return render(request, 'index.html', {
        'original_chart': original_chart,
        'clustered_chart': clustered_chart,
        'centers': centers,
        'it': it,
    })

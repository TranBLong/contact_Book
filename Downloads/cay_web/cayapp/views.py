from django.shortcuts import render
import pandas as pd
import numpy as np
import os

# --- Cây quyết định ID3 từ code bạn ---
class Node:
    def __init__(self):
        self.children = []
        self.value = ''
        self.isLeaf = False
        self.pred = None

def entropy(examples):
    pos = 0.0
    neg = 0.0
    for _, row in examples.iterrows():
        if row['train'] == 'yes':
            pos += 1
        else:
            neg += 1
    if pos == 0.0 or neg == 0.0:
        return 0.0
    else:
        p = pos / (pos + neg)
        n = neg / (pos + neg)
        return -(p * np.log2(p) + n * np.log2(n))

def info_gain(examples, attr):
    uniq = np.unique(examples[attr])
    gain = entropy(examples)
    for u in uniq:
        subdata = examples[examples[attr] == u]
        gain -= (len(subdata) / len(examples)) * entropy(subdata)
    return gain

def ID3(examples, attrs):
    root = Node()
    labels = examples['train'].unique()
    if len(labels) == 1:
        root.isLeaf = True
        root.pred = labels[0]
        return root
    if not attrs:
        root.isLeaf = True
        root.pred = examples['train'].mode().iloc[0]
        return root
    max_gain = -1
    max_feat = None
    for feature in attrs:
        gain = info_gain(examples, feature)
        if gain > max_gain:
            max_gain = gain
            max_feat = feature
    root.value = max_feat
    uniq_vals = np.unique(examples[max_feat])
    for val in uniq_vals:
        subdata = examples[examples[max_feat] == val]
        if entropy(subdata) == 0.0:
            newNode = Node()
            newNode.isLeaf = True
            newNode.value = val
            newNode.pred = subdata['train'].iloc[0]
            root.children.append(newNode)
        else:
            dummyNode = Node()
            dummyNode.value = val
            new_attrs = attrs.copy()
            new_attrs.remove(max_feat)
            child = ID3(subdata, new_attrs)
            dummyNode.children.append(child)
            root.children.append(dummyNode)
    return root

def classify(root: Node, new):
    if root.isLeaf:
        return root.pred
    attr = root.value
    val = new.get(attr)
    for child in root.children:
        if child.value == val:
            if child.isLeaf:
                return child.pred
            if child.children:
                return classify(child.children[0], new)
    return None

# --- Load dataset ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # thư mục cayapp
CSV_FILE = os.path.join(BASE_DIR, '73-dataset.csv')

try:
    data = pd.read_csv(CSV_FILE)
except FileNotFoundError:
    print(f"Không tìm thấy file CSV: {CSV_FILE}")
    data = pd.DataFrame()

features = [f for f in data.columns if f != 'train']
root = ID3(data, features)

# --- View ---
def index(request):
    prediction = None
    if request.method == 'POST':
        input_data = {feat: request.POST.get(feat) for feat in features}
        prediction = classify(root, input_data)
    return render(request, 'cayapp/index.html', {'features': features, 'prediction': prediction})
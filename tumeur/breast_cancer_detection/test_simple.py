# test_simple.py
import pandas as pd
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# Charger des données de test
data = load_breast_cancer()
X, y = data.data, data.target

# Split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)

# Testez les modèles
from src.models import BreastCancerModels

models = BreastCancerModels(input_dim=X_train.shape[1])
print(f"Modèles créés: {list(models.models.keys())}")

# Testez un modèle
from sklearn.linear_model import SGDClassifier
clf = SGDClassifier(max_iter=1000, random_state=42)
clf.fit(X_train, y_train)
print(f"Test accuracy: {clf.score(X_test, y_test):.4f}")
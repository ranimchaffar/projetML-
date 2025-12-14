"""
Script pour entraîner le modèle avec les vraies données WDBC
Exécutez ce script avant de lancer l'application web
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib

def train_and_save_model():
    """Entraîner le modèle avec les vraies données WDBC"""
    
    print("="*60)
    print("ENTRAÎNEMENT DU MODÈLE AVEC DONNÉES RÉELLES")
    print("="*60)
    
    # Chemins
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data', 'raw', 'data.csv')
    models_dir = os.path.join(base_dir, 'models', 'saved_models')
    
    # Créer le dossier models si nécessaire
    os.makedirs(models_dir, exist_ok=True)
    
    # 1. Charger les données
    print("\n[1] Chargement des données...")
    if not os.path.exists(data_path):
        print(f"❌ Fichier non trouvé: {data_path}")
        return False
    
    df = pd.read_csv(data_path)
    print(f"✅ Données chargées: {df.shape[0]} échantillons")
    
    # 2. Nettoyer les données
    print("\n[2] Nettoyage des données...")
    
    # Supprimer colonnes inutiles
    if 'id' in df.columns:
        df = df.drop(columns=['id'])
    
    # Supprimer colonnes vides
    df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
    
    # Encoder le diagnostic (M=1, B=0)
    le = LabelEncoder()
    df['diagnosis'] = le.fit_transform(df['diagnosis'])
    print(f"✅ Encodage: B=0 (Bénin), M=1 (Malin)")
    
    # 3. Séparer features et target
    X = df.drop(columns=['diagnosis'])
    y = df['diagnosis']
    
    print(f"✅ Features: {X.shape[1]} colonnes")
    print(f"✅ Distribution: Bénin={sum(y==0)} ({sum(y==0)/len(y)*100:.1f}%), Malin={sum(y==1)} ({sum(y==1)/len(y)*100:.1f}%)")
    
    # 4. Split train/test
    print("\n[3] Split train/test...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"✅ Train: {len(X_train)}, Test: {len(X_test)}")
    
    # 5. Standardisation
    print("\n[4] Standardisation...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    print("✅ Scaler entraîné")
    
    # 6. Entraîner le modèle
    print("\n[5] Entraînement du modèle Logistic Regression...")
    model = LogisticRegression(
        random_state=42,
        max_iter=1000,
        C=1.0,
        solver='lbfgs'
    )
    model.fit(X_train_scaled, y_train)
    print("✅ Modèle entraîné")
    
    # 7. Évaluation
    print("\n[6] Évaluation...")
    y_pred_train = model.predict(X_train_scaled)
    y_pred_test = model.predict(X_test_scaled)
    
    train_acc = accuracy_score(y_train, y_pred_train)
    test_acc = accuracy_score(y_test, y_pred_test)
    
    print(f"✅ Accuracy Train: {train_acc*100:.2f}%")
    print(f"✅ Accuracy Test:  {test_acc*100:.2f}%")
    
    print("\nRapport de classification (Test):")
    print(classification_report(y_test, y_pred_test, target_names=['Bénin', 'Malin']))
    
    # 8. Sauvegarder
    print("\n[7] Sauvegarde...")
    
    model_path = os.path.join(models_dir, 'logistic_regression.joblib')
    scaler_path = os.path.join(models_dir, 'scaler_30.joblib')
    
    joblib.dump(model, model_path)
    joblib.dump(scaler, scaler_path)
    
    print(f"✅ Modèle sauvegardé: {model_path}")
    print(f"✅ Scaler sauvegardé: {scaler_path}")
    
    # 9. Test rapide
    print("\n[8] Test de prédiction...")
    test_sample = X_test_scaled[0:1]
    pred = model.predict(test_sample)[0]
    proba = model.predict_proba(test_sample)[0]
    
    print(f"✅ Prédiction: {'MALIN' if pred == 1 else 'BÉNIN'}")
    print(f"✅ Confiance: {max(proba)*100:.1f}%")
    print(f"✅ Probabilités: Bénin={proba[0]*100:.1f}%, Malin={proba[1]*100:.1f}%")
    
    print("\n" + "="*60)
    print("✅ ENTRAÎNEMENT TERMINÉ AVEC SUCCÈS!")
    print("="*60)
    print("\nVous pouvez maintenant lancer l'application:")
    print("  python app.py")
    
    return True

if __name__ == "__main__":
    train_and_save_model()

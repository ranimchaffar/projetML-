"""
Module de prétraitement des données pour le cancer du sein
Version simplifiée et corrigée
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import joblib
import os


class DataPreprocessor:
    """Classe pour le prétraitement des données WDBC"""
    
    def __init__(self):
        """Initialisation simple"""
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
    
    def load_and_clean(self, filepath='data/raw/wdbc.csv'):
        """
        Charger et nettoyer les données
        
        Args:
            filepath: Chemin du fichier CSV
        
        Returns:
            DataFrame nettoyé
        """
        print(f"📥 Chargement des données depuis {filepath}")
        
        # Chargement
        df = pd.read_csv(filepath)
        
        # Nettoyage basique
        if 'id' in df.columns:
            df = df.drop(columns=['id'])
            print("✅ Colonne 'id' supprimée")
        
        # Encodage de la cible
        if 'diagnosis' in df.columns:
            df['diagnosis'] = self.label_encoder.fit_transform(df['diagnosis'])
            print(f"✅ Diagnostic encodé: B=0, M=1")
        
        print(f"📊 Données: {df.shape[0]} échantillons, {df.shape[1]} colonnes")
        return df
    
    def preprocess(self, df):
        """
        Prétraitement complet
        
        Args:
            df: DataFrame nettoyé
        
        Returns:
            X_train, X_test, y_train, y_test
        """
        # Séparation features/target
        X = df.drop(columns=['diagnosis'])
        y = df['diagnosis']
        
        # Normalisation
        X_scaled = self.scaler.fit_transform(X)
        
        # Split train/test
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, 
            test_size=0.2, 
            random_state=42,
            stratify=y
        )
        
        print(f"\n✅ Données prétraitées:")
        print(f"   X_train: {X_train.shape}")
        print(f"   X_test: {X_test.shape}")
        print(f"   Distribution: {np.bincount(y_train)[0]}/{(np.bincount(y_train)[0]/len(y_train)*100):.1f}% Bénin, "
              f"{np.bincount(y_train)[1]}/{(np.bincount(y_train)[1]/len(y_train)*100):.1f}% Malin")
        
        return X_train, X_test, y_train, y_test
    
    def save_data(self, X_train, X_test, y_train, y_test):
        """Sauvegarde des données traitées"""
        # Créez les dossiers si nécessaire
        os.makedirs('data/processed', exist_ok=True)
        os.makedirs('models/saved_models', exist_ok=True)
        
        # Sauvegarde CSV
        train_df = pd.DataFrame(X_train)
        train_df['diagnosis'] = y_train
        train_df.to_csv('data/processed/train_data.csv', index=False)
        
        test_df = pd.DataFrame(X_test)
        test_df['diagnosis'] = y_test
        test_df.to_csv('data/processed/test_data.csv', index=False)
        
        # Sauvegarde du scaler
        joblib.dump(self.scaler, 'models/saved_models/scaler.joblib')
        
        print("\n💾 Données sauvegardées:")
        print("   data/processed/train_data.csv")
        print("   data/processed/test_data.csv")
        print("   models/saved_models/scaler.joblib")


# Fonctions utilitaires simples
def load_data(filepath='data/raw/wdbc.csv'):
    """Charger les données brutes"""
    return pd.read_csv(filepath)


def save_results(results_df, filename='reports/results.csv'):
    """Sauvegarder les résultats"""
    os.makedirs('reports', exist_ok=True)
    results_df.to_csv(filename, index=False)
    print(f"✅ Résultats sauvegardés: {filename}")


def create_directories():
    """Créer tous les dossiers nécessaires"""
    dirs = [
        'data/raw',
        'data/processed',
        'models/saved_models',
        'reports/figures',
        'notebooks',
        'src',
        'config'
    ]
    
    for d in dirs:
        os.makedirs(d, exist_ok=True)
    
    print("✅ Tous les dossiers créés")
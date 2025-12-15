"""
Entraînement du modèle de prévention des risques
Basé sur cancer-risk-factors.csv
"""
import pandas as pd
import numpy as np
import pickle
import json
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score
import warnings
warnings.filterwarnings('ignore')

class RiskModelTrainer:
    def __init__(self, data_path='data/cancer-risk-factors.csv'):
        self.data_path = data_path
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = []
        
    def load_and_preprocess(self):
        """Charge et prépare les données"""
        print("📂 Chargement des données de risque...")
        df = pd.read_csv(self.data_path)
        
        # Nettoyage des noms de colonnes
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
        
        # Supprimer les colonnes non pertinentes
        if 'patient_id' in df.columns:
            df = df.drop(['patient_id'], axis=1)
        
        # Gestion des valeurs manquantes
        for col in df.columns:
            if df[col].dtype == 'object':
                df[col] = df[col].fillna(df[col].mode()[0] if not df[col].mode().empty else 'Unknown')
            else:
                df[col] = df[col].fillna(df[col].median())
        
        # Encodage des variables catégorielles
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            self.label_encoders[col] = le
        
        # Vérifier si la colonne cible existe
        target_col = None
        for col in ['risk_level', 'risk', 'overall_risk_score', 'risk_score']:
            if col in df.columns:
                target_col = col
                break
        
        if not target_col:
            raise ValueError("Colonne cible 'risk_level' non trouvée")
        
        # Séparer features et target
        X = df.drop([target_col], axis=1)
        y = df[target_col]
        
        self.feature_columns = X.columns.tolist()
        
        # Normalisation des features
        X_scaled = self.scaler.fit_transform(X)
        
        return X_scaled, y, df
    
    def train_model(self, test_size=0.2, random_state=42):
        """Entraîne le modèle Gradient Boosting"""
        print("🚀 Entraînement du modèle de risque...")
        
        X, y, df = self.load_and_preprocess()
        
        # Split train/test
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        # Entraînement Gradient Boosting
        self.model = GradientBoostingClassifier(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=5,
            random_state=random_state
        )
        
        self.model.fit(X_train, y_train)
        
        # Évaluation
        y_pred = self.model.predict(X_test)
        y_prob = self.model.predict_proba(X_test)[:, 1] if len(np.unique(y)) == 2 else None
        
        print(f"✅ Modèle entraîné avec succès!")
        print(f"   Accuracy: {accuracy_score(y_test, y_pred):.2%}")
        print(f"   Rapport de classification:\n{classification_report(y_test, y_pred)}")
        
        if y_prob is not None:
            print(f"   AUC-ROC: {roc_auc_score(y_test, y_prob):.2%}")
        
        return X_test, y_test, y_pred
    
    def save_model(self, model_path='models/risk_gradient_boosting.pkl'):
        """Sauvegarde le modèle et les préprocesseurs"""
        import os
        os.makedirs('models', exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_columns': self.feature_columns
        }
        
        with open(model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"💾 Modèle sauvegardé dans {model_path}")
        
        # Sauvegarder également les métadonnées
        metadata = {
            'feature_columns': self.feature_columns,
            'model_type': 'GradientBoostingClassifier',
            'n_estimators': 100,
            'learning_rate': 0.1,
            'max_depth': 5
        }
        
        with open('models/risk_model_metadata.json', 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def predict_risk(self, patient_data):
        """Prédit le risque pour un nouveau patient"""
        if self.model is None:
            raise ValueError("Le modèle n'est pas encore entraîné")
        
        # Convertir les données en DataFrame
        df_input = pd.DataFrame([patient_data])
        
        # Préparation des features
        for col in self.feature_columns:
            if col not in df_input.columns:
                df_input[col] = 0  # Valeur par défaut
        
        # Réorganiser les colonnes
        df_input = df_input[self.feature_columns]
        
        # Encodage des variables catégorielles
        for col, le in self.label_encoders.items():
            if col in df_input.columns:
                # Gérer les nouvelles catégories
                df_input[col] = df_input[col].apply(
                    lambda x: x if str(x) in le.classes_ else le.classes_[0]
                )
                df_input[col] = le.transform(df_input[col].astype(str))
        
        # Normalisation
        X_scaled = self.scaler.transform(df_input)
        
        # Prédiction
        prediction = self.model.predict(X_scaled)[0]
        probability = self.model.predict_proba(X_scaled)[0]
        
        # Décodage si nécessaire
        if 'risk_level' in self.label_encoders:
            le = self.label_encoders['risk_level']
            prediction = le.inverse_transform([prediction])[0]
        
        return {
            'risk_level': str(prediction),
            'probabilities': probability.tolist(),
            'risk_score': float(np.max(probability)) * 100
        }

# Script d'entraînement
if __name__ == "__main__":
    print("=" * 60)
    print("🤖 ENTRAÎNEMENT DU MODÈLE DE PRÉVENTION")
    print("=" * 60)
    
    trainer = RiskModelTrainer()
    trainer.train_model()
    trainer.save_model()
    
    print("\n" + "=" * 60)
    print("✅ ENTRÎNEMENT TERMINÉ AVEC SUCCÈS")
    print("=" * 60)
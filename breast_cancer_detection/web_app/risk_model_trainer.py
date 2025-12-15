"""
Entraînement du modèle de prévention des risques
Basé sur cancer-risk-factors.csv
Version améliorée avec pipeline complet de traitement
"""
import pandas as pd
import numpy as np
import pickle
import json
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder, RobustScaler
from sklearn.metrics import accuracy_score, classification_report
from sklearn.feature_selection import SelectKBest, f_classif
import warnings
import os
warnings.filterwarnings('ignore')

class RiskModelTrainer:
    def __init__(self, data_path='../data/raw/cancer-risk-factors.csv'):
        self.data_path = data_path
        self.model = None
        self.scaler = RobustScaler()
        self.label_encoders = {}
        self.feature_columns = []
        self.categorical_cols = []
        self.numerical_cols = []
        self.feature_selector = None
        
    def load_and_preprocess(self):
        """Charge et prépare les données avec pipeline complet"""
        print(f"📂 Chargement des données de risque depuis: {self.data_path}")
        
        # Vérifier si le fichier existe
        if not os.path.exists(self.data_path):
            possible_paths = [
                'data/raw/cancer-risk-factors.csv',
                '../data/cancer-risk-factors.csv',
                'cancer-risk-factors.csv',
                '../cancer-risk-factors.csv',
                '../../data/raw/cancer-risk-factors.csv'
            ]
            
            for alt_path in possible_paths:
                if os.path.exists(alt_path):
                    self.data_path = alt_path
                    print(f"   Utilisation du chemin alternatif: {alt_path}")
                    break
            else:
                print(f"❌ Fichier non trouvé: {self.data_path}")
                print("💡 Solutions possibles:")
                print("   1. Copiez le fichier: copy ..\\..\\data\\raw\\cancer-risk-factors.csv .")
                print("   2. Téléchargez depuis le dossier parent")
                print("   3. Modifiez data_path dans le code")
                raise FileNotFoundError(f"Fichier non trouvé: {self.data_path}")
        
        df = pd.read_csv(self.data_path)
        print(f"✅ Fichier chargé: {len(df)} lignes, {len(df.columns)} colonnes")
        print(f"   Colonnes disponibles: {list(df.columns)}")
        
        # === ÉTAPE 1: NETTOYAGE ===
        print("\n🔧 Étape 1: Nettoyage des données...")
        
        # Nettoyage des noms de colonnes
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('-', '_')
        print(f"   Colonnes après nettoyage: {list(df.columns)[:10]}{'...' if len(df.columns) > 10 else ''}")
        
        # Supprimer colonnes non informatives
        cols_to_drop = ['patient_id', 'id', 'record_id', 'timestamp', 'date']
        cols_to_drop = [col for col in cols_to_drop if col in df.columns]
        if cols_to_drop:
            df = df.drop(cols_to_drop, axis=1)
            print(f"   Colonnes supprimées: {cols_to_drop}")
        
        # === ÉTAPE 2: VALEURS MANQUANTES ===
        print("\n🔧 Étape 2: Gestion des valeurs manquantes...")
        missing_report = df.isnull().sum()
        missing_cols = missing_report[missing_report > 0]
        
        if len(missing_cols) > 0:
            print(f"   {len(missing_cols)} colonnes avec valeurs manquantes")
            for col, count in missing_cols.items():
                percentage = (count / len(df)) * 100
                print(f"   - {col}: {count} valeurs ({percentage:.1f}%)")
            
            # Imputation intelligente
            for col in df.columns:
                if df[col].isnull().any():
                    if df[col].dtype == 'object':
                        # Pour les catégorielles: mode
                        mode_val = df[col].mode()[0] if not df[col].mode().empty else 'Unknown'
                        df[col] = df[col].fillna(mode_val)
                    else:
                        # Pour les numériques: médiane (plus robuste)
                        median_val = df[col].median()
                        df[col] = df[col].fillna(median_val)
            print("   ✅ Imputation terminée")
        
        # === ÉTAPE 3: GESTION DES VALEURS EXTRÊMES ===
        print("\n🔧 Étape 3: Gestion des valeurs extrêmes...")
        self.numerical_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
        
        if self.numerical_cols:
            outlier_count = 0
            for col in self.numerical_cols:
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
                outlier_count += len(outliers)
                
                # Limiter les valeurs extrêmes (winsorization manuelle)
                lower_percentile = df[col].quantile(0.01)
                upper_percentile = df[col].quantile(0.99)
                df[col] = np.clip(df[col], lower_percentile, upper_percentile)
            
            print(f"   {outlier_count} valeurs extrêmes traitées")
        
        # === ÉTAPE 4: ENCODAGE INTELLIGENT ===
        print("\n🔧 Étape 4: Encodage des variables catégorielles...")
        self.categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        if self.categorical_cols:
            print(f"   {len(self.categorical_cols)} colonnes catégorielles à encoder")
            
            for col in self.categorical_cols:
                # Vérifier les valeurs uniques
                unique_vals = df[col].unique()
                print(f"   - {col}: {len(unique_vals)} valeurs uniques")
                
                # Encodage selon le type de variable
                if col in ['smoking', 'alcohol_use', 'physical_activity', 'family_history']:
                    # Variables ordinales - mapping manuel
                    if col == 'smoking':
                        mapping = {'never': 0, 'former': 1, 'occasional': 2, 'daily': 3}
                    elif col == 'alcohol_use':
                        mapping = {'never': 0, 'occasional': 1, 'weekly': 2, 'daily': 3}
                    elif col == 'physical_activity':
                        mapping = {'sedentary': 0, 'light': 1, 'moderate': 2, 'high': 3}
                    elif col == 'family_history':
                        mapping = {'none': 0, 'distant': 1, 'second': 2, 'first': 3, 'multiple': 4}
                    else:
                        mapping = {}
                    
                    # Appliquer le mapping
                    if mapping:
                        df[col] = df[col].map(mapping).fillna(0)
                        # Créer un encodeur pour l'inversion
                        le = LabelEncoder()
                        le.classes_ = np.array(list(mapping.keys()))
                        self.label_encoders[col] = le
                    else:
                        # LabelEncoder standard
                        le = LabelEncoder()
                        df[col] = le.fit_transform(df[col].astype(str))
                        self.label_encoders[col] = le
                else:
                    # LabelEncoder pour les autres variables
                    le = LabelEncoder()
                    df[col] = le.fit_transform(df[col].astype(str))
                    self.label_encoders[col] = le
        
        # === ÉTAPE 5: FEATURE ENGINEERING AVANCÉ ===
        print("\n🔧 Étape 5: Feature engineering...")
        
        # 1. Interaction age-bmi
        if 'age' in df.columns and 'bmi' in df.columns:
            df['age_bmi_interaction'] = df['age'] * df['bmi'] / 100
            print("   ✓ Feature créée: age_bmi_interaction")
        
        # 2. Score de mode de vie
        if 'smoking' in df.columns and 'alcohol_use' in df.columns:
            df['lifestyle_score'] = (df['smoking'] * 0.6 + df['alcohol_use'] * 0.4)
            print("   ✓ Feature créée: lifestyle_score")
        
        # 3. Score de risque global
        risk_factors = []
        weights = {'age': 0.3, 'bmi': 0.2, 'family_history': 0.3, 'lifestyle_score': 0.2}
        
        for factor, weight in weights.items():
            if factor in df.columns:
                if factor == 'age':
                    risk_factors.append((df['age'] - 30).clip(lower=0) / 50 * weight)
                elif factor == 'bmi':
                    risk_factors.append((df['bmi'] - 25).clip(lower=0) / 20 * weight)
                elif factor in df.columns:
                    # Normaliser entre 0 et 1
                    normalized = (df[factor] - df[factor].min()) / (df[factor].max() - df[factor].min())
                    risk_factors.append(normalized * weight)
        
        if risk_factors:
            df['overall_risk_score'] = sum(risk_factors)
            print("   ✓ Feature créée: overall_risk_score")
        
        # 4. Catégories d'IMC
        if 'bmi' in df.columns:
            df['bmi_category'] = pd.cut(df['bmi'], 
                                       bins=[0, 18.5, 25, 30, 40, 100],
                                       labels=['underweight', 'normal', 'overweight', 'obese', 'morbid_obese'])
            # Encoder la catégorie
            le_bmi = LabelEncoder()
            df['bmi_category_encoded'] = le_bmi.fit_transform(df['bmi_category'])
            self.label_encoders['bmi_category'] = le_bmi
            print("   ✓ Feature créée: bmi_category")
        
        # === ÉTAPE 6: IDENTIFICATION DE LA CIBLE ===
        print("\n🔧 Étape 6: Préparation de la cible...")
        target_col = None
        possible_targets = ['risk_level', 'risk', 'overall_risk_score', 'risk_score', 
                           'diagnosis', 'target', 'cancer_status']
        
        for col in possible_targets:
            if col in df.columns:
                target_col = col
                break
        
        if not target_col:
            print("⚠️  Pas de colonne cible, création d'une synthétique...")
            df['risk_level'] = self._create_synthetic_target(df)
            target_col = 'risk_level'
        
        print(f"   Colonne cible: {target_col}")
        
        # Encodage de la cible si nécessaire
        if df[target_col].dtype == 'object':
            le_target = LabelEncoder()
            df[target_col] = le_target.fit_transform(df[target_col])
            self.label_encoders[target_col] = le_target
            print(f"   Cible encodée: {list(le_target.classes_)}")
        
        # Séparation features/target
        X = df.drop([target_col], axis=1)
        y = df[target_col]
        
        self.feature_columns = X.columns.tolist()
        print(f"   {len(self.feature_columns)} features identifiées")
        
        # === ÉTAPE 7: SÉLECTION DE FEATURES ===
        print("\n🔧 Étape 7: Sélection des meilleures features...")
        if len(self.feature_columns) > 20:
            k = min(20, len(self.feature_columns))
            self.feature_selector = SelectKBest(score_func=f_classif, k=k)
            X_selected = self.feature_selector.fit_transform(X, y)
            selected_mask = self.feature_selector.get_support()
            self.feature_columns = [col for col, selected in zip(self.feature_columns, selected_mask) if selected]
            X = pd.DataFrame(X_selected, columns=self.feature_columns)
            print(f"   {len(self.feature_columns)} features sélectionnées (meilleures {k})")
        
        # === ÉTAPE 8: NORMALISATION ===
        print("\n🔧 Étape 8: Normalisation...")
        X_scaled = self.scaler.fit_transform(X)
        
        return X_scaled, y, df
    
    def _create_synthetic_target(self, df):
        """Crée une cible synthétique basée sur les facteurs de risque"""
        print("   Création de cible synthétique...")
        
        risk_score = np.zeros(len(df))
        
        # Facteurs de risque pondérés
        factors = {
            'age': lambda x: (x - 30).clip(lower=0) / 50 * 0.3,
            'bmi': lambda x: (x - 25).clip(lower=0) / 20 * 0.2,
            'family_history': lambda x: x / 4 * 0.3 if x.max() > 0 else 0,
            'smoking': lambda x: x / 3 * 0.1,
            'alcohol_use': lambda x: x / 3 * 0.05,
            'obesity': lambda x: x * 0.05 if 'obesity' in df.columns else 0
        }
        
        for factor, func in factors.items():
            if factor in df.columns:
                risk_score += func(df[factor])
        
        # Catégories équilibrées (Low, Medium, High)
        percentiles = np.percentile(risk_score, [33, 66])
        if percentiles[0] == percentiles[1]:
            # Éviter les divisions par zéro
            percentiles = [np.median(risk_score) * 0.5, np.median(risk_score) * 1.5]
        
        bins = [-0.1, percentiles[0], percentiles[1], risk_score.max() + 0.1]
        labels = ['Low', 'Medium', 'High']
        
        return pd.cut(risk_score, bins=bins, labels=labels)
    
    def train_model(self, test_size=0.2, random_state=42):
        """Entraîne le modèle avec optimisation"""
        print("\n🚀 Entraînement du modèle de risque...")
        
        X, y, df = self.load_and_preprocess()
        
        # Split stratifié
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        print(f"   Données d'entraînement: {X_train.shape[0]} échantillons")
        print(f"   Données de test: {X_test.shape[0]} échantillons")
        
        # Configuration du modèle
        print("\n🔍 Configuration du modèle...")
        
        self.model = GradientBoostingClassifier(
            n_estimators=150,
            learning_rate=0.1,
            max_depth=5,
            min_samples_split=10,
            min_samples_leaf=5,
            random_state=random_state,
            subsample=0.8
        )
        
        # Validation croisée
        try:
            cv_scores = cross_val_score(self.model, X_train, y_train, cv=5, scoring='accuracy')
            print(f"   Score validation croisée: {cv_scores.mean():.3f} (+/- {cv_scores.std():.3f})")
        except Exception as e:
            print(f"   ⚠️  Validation croisée non disponible: {e}")
        
        # Entraînement
        print("   Entraînement en cours...")
        self.model.fit(X_train, y_train)
        
        # Évaluation
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)
        
        print(f"\n✅ Modèle entraîné avec succès!")
        print(f"   Accuracy: {accuracy_score(y_test, y_pred):.2%}")
        
        print("\n   Rapport de classification:")
        print(classification_report(y_test, y_pred, target_names=['Low', 'Medium', 'High']))
        
        # Importance des features
        if hasattr(self.model, 'feature_importances_'):
            feature_importance = pd.DataFrame({
                'feature': self.feature_columns,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            print("\n📊 Top 15 features importantes:")
            print("   " + "-" * 50)
            for idx, row in feature_importance.head(15).iterrows():
                importance_percent = row['importance'] * 100
                bars = "█" * int(importance_percent / 2)
                print(f"   {row['feature']:25s} {importance_percent:5.1f}% {bars}")
        
        return X_test, y_test, y_pred
    
    def save_model(self, model_path='models/risk_gradient_boosting.pkl'):
        """Sauvegarde le modèle et toutes les métadonnées"""
        os.makedirs('models', exist_ok=True)
        
        # Préparation des données du modèle
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_columns': self.feature_columns,
            'categorical_cols': self.categorical_cols,
            'numerical_cols': self.numerical_cols,
            'feature_selector': self.feature_selector
        }
        
        # Sauvegarde du modèle
        with open(model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"\n💾 Modèle sauvegardé: {model_path}")
        
        # Métadonnées détaillées
        metadata = {
            'feature_columns': self.feature_columns,
            'categorical_columns': self.categorical_cols,
            'numerical_columns': self.numerical_cols,
            'n_features': len(self.feature_columns),
            'n_samples_trained': 'variable',
            'model_type': 'GradientBoostingClassifier',
            'model_parameters': {
                'n_estimators': 150,
                'learning_rate': 0.1,
                'max_depth': 5,
                'min_samples_split': 10,
                'min_samples_leaf': 5
            },
            'label_encoders': {k: list(v.classes_) for k, v in self.label_encoders.items()},
            'training_date': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'),
            'data_source': self.data_path,
            'feature_selection_applied': self.feature_selector is not None,
            'feature_count_before_selection': 'variable',
            'feature_count_after_selection': len(self.feature_columns)
        }
        
        metadata_path = 'models/risk_model_metadata.json'
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        print("💾 Métadonnées sauvegardées:", metadata_path)
        
        # Fichier de mapping pour l'interface
        mapping_info = {
            'field_mapping': {
                'form_field': 'model_feature',
                'age': 'age',
                'bmi': 'bmi',
                'family_history': 'family_history',
                'smoking': 'smoking',
                'alcohol_use': 'alcohol_use',
                'physical_activity': 'physical_activity',
                'diet_red_meat': 'diet_red_meat',
                'obesity': 'obesity',
                'hormone_therapy': 'hormone_therapy',
                'breast_density': 'breast_density'
            },
            'value_mapping': {
                'family_history': {'none': 0, 'distant': 1, 'second': 2, 'first': 3, 'multiple': 4},
                'smoking': {'never': 0, 'former': 1, 'occasional': 2, 'daily': 3},
                'alcohol_use': {'never': 0, 'occasional': 1, 'weekly': 2, 'daily': 3},
                'physical_activity': {'sedentary': 0, 'light': 1, 'moderate': 2, 'high': 3},
                'risk_levels': ['Low', 'Medium', 'High']
            }
        }
        
        mapping_path = 'models/feature_mapping.json'
        with open(mapping_path, 'w', encoding='utf-8') as f:
            json.dump(mapping_info, f, indent=2, ensure_ascii=False)
        
        print("💾 Mapping des features sauvegardé:", mapping_path)
    
    def predict_sample(self, custom_data=None):
        """Teste une prédiction d'exemple"""
        if self.model is None:
            print("❌ Modèle non entraîné")
            return
        
        # Données d'exemple par défaut
        if custom_data is None:
            example_data = {
                'age': 52,
                'bmi': 31.5,
                'family_history': 3,  # first degree
                'alcohol_use': 2,     # weekly
                'physical_activity': 1, # light
                'smoking': 1,         # former
                'hormone_therapy': 0,
                'diet_red_meat': 1,
                'breast_density': 2,
                'obesity': 2,
                'fruit_veg_intake': 3,
                'air_pollution': 1,
                'occupational_hazards': 0,
                'radiation_exposure': 0
            }
        else:
            example_data = custom_data
        
        print("\n🧪 Test de prédiction (exemple patient):")
        for key, value in example_data.items():
            print(f"   {key}: {value}")
        
        try:
            # Créer un DataFrame
            df_input = pd.DataFrame([example_data])
            
            # Ajouter les features manquantes
            for feat in self.feature_columns:
                if feat not in df_input.columns:
                    # Valeurs par défaut
                    if 'age' in feat:
                        df_input[feat] = 45
                    elif 'bmi' in feat:
                        df_input[feat] = 25
                    elif 'lifestyle_score' in feat:
                        # Calculer lifestyle_score
                        if 'smoking' in example_data and 'alcohol_use' in example_data:
                            df_input[feat] = example_data.get('smoking', 0) * 0.6 + example_data.get('alcohol_use', 0) * 0.4
                        else:
                            df_input[feat] = 1.0
                    elif 'overall_risk_score' in feat:
                        # Calculer score global
                        risk = 0
                        if 'age' in example_data:
                            risk += (example_data['age'] - 30) / 50 * 0.3
                        if 'bmi' in example_data:
                            risk += (example_data['bmi'] - 25) / 20 * 0.2
                        if 'family_history' in example_data:
                            risk += example_data['family_history'] / 4 * 0.3
                        if 'lifestyle_score' in df_input.columns:
                            risk += df_input['lifestyle_score'].iloc[0] / 3 * 0.2
                        df_input[feat] = risk
                    elif 'age_bmi_interaction' in feat:
                        if 'age' in example_data and 'bmi' in example_data:
                            df_input[feat] = example_data['age'] * example_data['bmi'] / 100
                        else:
                            df_input[feat] = 45 * 25 / 100
                    else:
                        df_input[feat] = 0
            
            df_input = df_input[self.feature_columns]
            
            # Conversion des types
            for col in df_input.columns:
                df_input[col] = pd.to_numeric(df_input[col], errors='coerce').fillna(0)
            
            # Normalisation
            X_scaled = self.scaler.transform(df_input)
            
            # Prédiction
            pred = self.model.predict(X_scaled)[0]
            proba = self.model.predict_proba(X_scaled)[0]
            
            # Décodage
            if 'risk_level' in self.label_encoders:
                le = self.label_encoders['risk_level']
                pred_label = le.inverse_transform([pred])[0]
                print(f"\n   📊 Résultat de la prédiction:")
                print(f"   ➡️  Niveau de risque: {pred_label}")
                
                # Afficher les probabilités
                print(f"   📈 Probabilités par classe:")
                for i, class_name in enumerate(le.classes_):
                    print(f"   - {class_name}: {proba[i]*100:.1f}%")
                
                # Score de confiance
                confidence = max(proba) * 100
                print(f"   🎯 Confiance: {confidence:.1f}%")
                
                # Interprétation
                if pred_label == 'High':
                    print("   ⚠️  Recommandation: Consultation médicale recommandée")
                elif pred_label == 'Medium':
                    print("   📋 Recommandation: Améliorations du mode de vie conseillées")
                else:
                    print("   ✅ Recommandation: Continuez vos bonnes habitudes")
                
                return pred_label, proba
            else:
                print(f"   ⚠️  Aucun encodeur pour la cible")
                return None, None
            
        except Exception as e:
            print(f"   ❌ Erreur lors de la prédiction: {e}")
            return None, None

# Script principal
if __name__ == "__main__":
    print("="*60)
    print("🤖 ENTRAÎNEMENT MODÈLE DE PRÉVENTION - VERSION AMÉLIORÉE")
    print("="*60)
    
    try:
        # Créer le dossier models s'il n'existe pas
        os.makedirs('models', exist_ok=True)
        
        # Initialiser et entraîner le modèle
        trainer = RiskModelTrainer()
        
        print("\n📊 CONFIGURATION:")
        print(f"   Chemin des données: {trainer.data_path}")
        print(f"   Dossier de sortie: models/")
        print(f"   Type de modèle: Gradient Boosting")
        
        # Entraînement
        trainer.train_model()
        
        # Sauvegarde
        trainer.save_model()
        
        # Test avec données d'exemple
        print("\n🧪 TESTS DE PRÉDICTION:")
        
        # Test 1: Patient à faible risque
        print("\n1. Patient à faible risque:")
        low_risk_data = {
            'age': 35,
            'bmi': 22,
            'family_history': 0,
            'alcohol_use': 0,
            'physical_activity': 3,
            'smoking': 0,
            'hormone_therapy': 0,
            'diet_red_meat': 1,
            'breast_density': 0,
            'obesity': 0
        }
        trainer.predict_sample(low_risk_data)
        
        # Test 2: Patient à risque modéré
        print("\n2. Patient à risque modéré:")
        medium_risk_data = {
            'age': 55,
            'bmi': 28,
            'family_history': 2,
            'alcohol_use': 1,
            'physical_activity': 1,
            'smoking': 1,
            'hormone_therapy': 0,
            'diet_red_meat': 2,
            'breast_density': 1,
            'obesity': 1
        }
        trainer.predict_sample(medium_risk_data)
        
        # Test 3: Patient à haut risque
        print("\n3. Patient à haut risque:")
        high_risk_data = {
            'age': 65,
            'bmi': 32,
            'family_history': 4,
            'alcohol_use': 2,
            'physical_activity': 0,
            'smoking': 3,
            'hormone_therapy': 1,
            'diet_red_meat': 3,
            'breast_density': 2,
            'obesity': 2
        }
        trainer.predict_sample(high_risk_data)
        
        print("\n" + "="*60)
        print("✅ SUCCÈS - Modèle prêt pour l'interface web!")
        print("="*60)
        
        print("\n📋 PROCHAINES ÉTAPES:")
        print("1. Lancez l'application: python app.py")
        print("2. Allez sur: http://localhost:5000/patient")
        print("3. Remplissez le formulaire de prévention")
        print("4. Obtenez votre évaluation personnalisée")
        
        print("\n📁 FICHIERS CRÉÉS:")
        print("   - models/risk_gradient_boosting.pkl (modèle principal)")
        print("   - models/risk_model_metadata.json (métadonnées)")
        print("   - models/feature_mapping.json (mapping pour l'interface)")
        
        print("\n🔧 CONFIGURATION DE L'INTERFACE:")
        print("   Le modèle attend les features suivantes:")
        for i, feat in enumerate(trainer.feature_columns[:10], 1):
            print(f"   {i:2}. {feat}")
        if len(trainer.feature_columns) > 10:
            print(f"   ... et {len(trainer.feature_columns) - 10} autres")
        
    except FileNotFoundError as e:
        print(f"\n❌ ERREUR: {e}")
        print("\n💡 SOLUTIONS:")
        print("Option 1 - Copier le fichier:")
        print("   cd web_app")
        print("   copy ..\\data\\raw\\cancer-risk-factors.csv .")
        print("\nOption 2 - Vérifier le chemin:")
        print("   Vérifiez que le fichier existe dans:")
        print("   C:\\Users\\ranni\\Desktop\\dossier-timeur\\tumeur\\data\\raw\\")
        print("\nOption 3 - Modifier le code:")
        print("   Changez data_path dans risk_model_trainer.py ligne 33")
        
    except Exception as e:
        print(f"\n❌ ERREUR: {e}")
        import traceback
        traceback.print_exc()
        print("\n💡 CONSEIL: Vérifiez les dépendances:")
        print("   pip install scikit-learn pandas numpy")
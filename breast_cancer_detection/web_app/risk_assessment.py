"""
Module d'évaluation des facteurs de risque pour la prévention du cancer
Calcule les scores de risque personnalisés basés sur les facteurs individuels
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import os

class RiskAssessment:
    """Classe pour évaluer les risques de cancer basés sur les facteurs individuels"""
    
    def __init__(self, data_path=None):
        """
        Initialiser avec le dataset de facteurs de risque
        
        Args:
            data_path: Chemin vers le fichier CSV des facteurs de risque
        """
        self.data_path = data_path or os.path.join(
            os.path.dirname(os.path.dirname(__file__)), 
            'data', 'raw', 'cancer-risk-factors.csv'
        )
        self.df = None
        self.load_data()
        
        # Poids des facteurs de risque (0-1, somme = 1)
        self.risk_weights = {
            'age': 0.15,
            'smoking': 0.20,
            'alcohol_use': 0.10,
            'obesity': 0.12,
            'family_history': 0.15,
            'diet_red_meat': 0.05,
            'diet_salted_processed': 0.05,
            'fruit_veg_intake': 0.05,
            'physical_activity': 0.08,
            'air_pollution': 0.03,
            'occupational_hazards': 0.02
        }
    
    def load_data(self):
        """Charger le dataset des facteurs de risque"""
        try:
            if os.path.exists(self.data_path):
                self.df = pd.read_csv(self.data_path)
                print(f"[OK] Dataset charge: {len(self.df)} patients")
            else:
                print(f"[WARNING] Dataset non trouve: {self.data_path}")
                self.df = pd.DataFrame()
        except Exception as e:
            print(f"[ERROR] Erreur chargement dataset: {e}")
            self.df = pd.DataFrame()
    
    def normalize_factor(self, value: float, min_val: float, max_val: float, reverse: bool = False) -> float:
        """
        Normaliser un facteur entre 0 et 1
        
        Args:
            value: Valeur à normaliser
            min_val: Valeur minimale
            max_val: Valeur maximale
            reverse: Si True, inverser (plus bas = plus risqué)
        
        Returns:
            Valeur normalisée 0-1
        """
        if max_val == min_val:
            return 0.5
        
        normalized = (value - min_val) / (max_val - min_val)
        normalized = max(0, min(1, normalized))  # Clamp entre 0 et 1
        
        if reverse:
            normalized = 1 - normalized
        
        return normalized
    
    def calculate_risk_score(self, patient_data: Dict) -> Dict:
        """
        Calculer le score de risque global pour un patient
        
        Args:
            patient_data: Dictionnaire avec les facteurs de risque du patient
        
        Returns:
            Dictionnaire avec score, niveau, détails
        """
        # Extraire les valeurs (échelle 0-10 pour la plupart)
        age = patient_data.get('age', 50)
        smoking = patient_data.get('smoking', 0)  # 0-10
        alcohol_use = patient_data.get('alcohol_use', 0)  # 0-10
        obesity = patient_data.get('obesity', 0)  # 0-10
        family_history = patient_data.get('family_history', 0)  # 0 ou 1
        diet_red_meat = patient_data.get('diet_red_meat', 5)  # 0-10
        diet_salted_processed = patient_data.get('diet_salted_processed', 5)  # 0-10
        fruit_veg_intake = patient_data.get('fruit_veg_intake', 5)  # 0-10
        physical_activity = patient_data.get('physical_activity', 5)  # 0-10
        air_pollution = patient_data.get('air_pollution', 5)  # 0-10
        occupational_hazards = patient_data.get('occupational_hazards', 0)  # 0-10
        bmi = patient_data.get('bmi', 25)
        brca_mutation = patient_data.get('brca_mutation', 0)  # 0 ou 1
        
        # Normaliser chaque facteur (0-1, où 1 = plus risqué)
        factors = {
            'age': self.normalize_factor(age, 20, 90),  # Plus âgé = plus risqué
            'smoking': self.normalize_factor(smoking, 0, 10),
            'alcohol_use': self.normalize_factor(alcohol_use, 0, 10),
            'obesity': self.normalize_factor(obesity, 0, 10),
            'family_history': float(family_history),  # Déjà 0 ou 1
            'diet_red_meat': self.normalize_factor(diet_red_meat, 0, 10),
            'diet_salted_processed': self.normalize_factor(diet_salted_processed, 0, 10),
            'fruit_veg_intake': self.normalize_factor(fruit_veg_intake, 0, 10, reverse=True),  # Plus = moins risqué
            'physical_activity': self.normalize_factor(physical_activity, 0, 10, reverse=True),  # Plus = moins risqué
            'air_pollution': self.normalize_factor(air_pollution, 0, 10),
            'occupational_hazards': self.normalize_factor(occupational_hazards, 0, 10)
        }
        
        # Calculer le score pondéré
        risk_score = sum(factors[key] * self.risk_weights[key] for key in factors.keys())
        
        # Ajuster pour BMI
        if bmi < 18.5:
            risk_score += 0.05  # Sous-poids
        elif bmi > 30:
            risk_score += 0.15  # Obésité
        elif bmi > 25:
            risk_score += 0.08  # Surpoids
        
        # Ajuster pour mutation BRCA (facteur majeur)
        if brca_mutation == 1:
            risk_score += 0.20
        
        # Clamp entre 0 et 1
        risk_score = max(0, min(1, risk_score))
        
        # Convertir en score 0-100
        risk_score_100 = risk_score * 100
        
        # Déterminer le niveau de risque
        if risk_score_100 < 30:
            risk_level = "Faible"
            risk_color = "green"
        elif risk_score_100 < 60:
            risk_level = "Moyen"
            risk_color = "orange"
        else:
            risk_level = "Élevé"
            risk_color = "red"
        
        # Identifier les facteurs modifiables
        modifiable_factors = {
            'smoking': {'value': smoking, 'normalized': factors['smoking'], 'modifiable': True},
            'alcohol_use': {'value': alcohol_use, 'normalized': factors['alcohol_use'], 'modifiable': True},
            'obesity': {'value': obesity, 'normalized': factors['obesity'], 'modifiable': True},
            'diet_red_meat': {'value': diet_red_meat, 'normalized': factors['diet_red_meat'], 'modifiable': True},
            'diet_salted_processed': {'value': diet_salted_processed, 'normalized': factors['diet_salted_processed'], 'modifiable': True},
            'fruit_veg_intake': {'value': fruit_veg_intake, 'normalized': factors['fruit_veg_intake'], 'modifiable': True},
            'physical_activity': {'value': physical_activity, 'normalized': factors['physical_activity'], 'modifiable': True}
        }
        
        # Facteurs non modifiables
        non_modifiable_factors = {
            'age': {'value': age, 'normalized': factors['age'], 'modifiable': False},
            'family_history': {'value': family_history, 'normalized': factors['family_history'], 'modifiable': False},
            'air_pollution': {'value': air_pollution, 'normalized': factors['air_pollution'], 'modifiable': False},
            'occupational_hazards': {'value': occupational_hazards, 'normalized': factors['occupational_hazards'], 'modifiable': False},
            'brca_mutation': {'value': brca_mutation, 'normalized': float(brca_mutation), 'modifiable': False}
        }
        
        return {
            'risk_score': round(risk_score_100, 2),
            'risk_level': risk_level,
            'risk_color': risk_color,
            'risk_percentage': round(risk_score * 100, 1),
            'modifiable_factors': modifiable_factors,
            'non_modifiable_factors': non_modifiable_factors,
            'factors_detail': {**factors, 'bmi': bmi, 'brca_mutation': brca_mutation},
            'top_risks': self._identify_top_risks(factors, modifiable_factors, non_modifiable_factors)
        }
    
    def _identify_top_risks(self, factors: Dict, modifiable: Dict, non_modifiable: Dict) -> List[Dict]:
        """Identifier les 5 principaux facteurs de risque"""
        all_risks = []
        
        # Facteurs modifiables avec leur contribution
        for key, data in modifiable.items():
            weight = self.risk_weights.get(key, 0.05)
            contribution = data['normalized'] * weight * 100
            all_risks.append({
                'factor': key,
                'contribution': round(contribution, 2),
                'modifiable': True,
                'value': data['value']
            })
        
        # Facteurs non modifiables
        for key, data in non_modifiable.items():
            weight = self.risk_weights.get(key, 0.05)
            contribution = data['normalized'] * weight * 100
            all_risks.append({
                'factor': key,
                'contribution': round(contribution, 2),
                'modifiable': False,
                'value': data['value']
            })
        
        # Trier par contribution décroissante
        all_risks.sort(key=lambda x: x['contribution'], reverse=True)
        
        return all_risks[:5]
    
    def compare_with_population(self, patient_score: float) -> Dict:
        """
        Comparer le score du patient avec la population générale
        
        Args:
            patient_score: Score de risque du patient (0-100)
        
        Returns:
            Statistiques comparatives
        """
        if self.df.empty or 'Overall_Risk_Score' not in self.df.columns:
            return {
                'population_mean': 50,
                'population_median': 50,
                'percentile': 50,
                'comparison': "Données de référence non disponibles"
            }
        
        # Convertir les scores en 0-100 si nécessaire
        scores = self.df['Overall_Risk_Score'].values * 100
        
        mean_score = np.mean(scores)
        median_score = np.median(scores)
        std_score = np.std(scores)
        
        # Calculer le percentile
        percentile = (scores < patient_score).sum() / len(scores) * 100
        
        # Déterminer la comparaison
        if patient_score < mean_score - std_score:
            comparison = "Votre risque est inférieur à la moyenne de la population"
        elif patient_score > mean_score + std_score:
            comparison = "Votre risque est supérieur à la moyenne de la population"
        else:
            comparison = "Votre risque est proche de la moyenne de la population"
        
        return {
            'population_mean': round(mean_score, 2),
            'population_median': round(median_score, 2),
            'population_std': round(std_score, 2),
            'patient_score': round(patient_score, 2),
            'percentile': round(percentile, 1),
            'comparison': comparison,
            'above_average': patient_score > mean_score
        }
    
    def get_patient_by_id(self, patient_id: str) -> Dict:
        """Récupérer les données d'un patient par son ID"""
        if self.df.empty:
            return None
        
        patient = self.df[self.df['Patient_ID'] == patient_id]
        if patient.empty:
            return None
        
        return patient.iloc[0].to_dict()
    
    def get_risk_trend(self, patient_id: str, historical_data: List[Dict] = None) -> Dict:
        """
        Analyser l'évolution du risque dans le temps
        
        Args:
            patient_id: ID du patient
            historical_data: Liste de dicts avec données historiques
        
        Returns:
            Analyse de tendance
        """
        if not historical_data:
            return {
                'trend': 'stable',
                'change': 0,
                'message': 'Pas de données historiques disponibles'
            }
        
        scores = [d.get('risk_score', 0) for d in historical_data]
        
        if len(scores) < 2:
            return {
                'trend': 'stable',
                'change': 0,
                'message': 'Données insuffisantes pour analyser la tendance'
            }
        
        # Calculer la tendance
        first_score = scores[0]
        last_score = scores[-1]
        change = last_score - first_score
        
        if change > 5:
            trend = 'increasing'
            message = f'Votre risque a augmenté de {change:.1f} points'
        elif change < -5:
            trend = 'decreasing'
            message = f'Votre risque a diminué de {abs(change):.1f} points - Excellent !'
        else:
            trend = 'stable'
            message = 'Votre risque est resté stable'
        
        return {
            'trend': trend,
            'change': round(change, 2),
            'first_score': round(first_score, 2),
            'last_score': round(last_score, 2),
            'message': message,
            'scores_history': scores
        }

# Instance globale
risk_assessor = RiskAssessment()

# ============================================================================
# MODULE DE PRÉVENTION - FACTEURS DE RISQUE
# ============================================================================

class RiskPreventionPredictor:
    def __init__(self, model_path='models/risk_gradient_boosting.pkl'):
        self.model_path = model_path
        self.model = None
        self.scaler = None
        self.label_encoders = None
        self.feature_columns = None
        self.load_model()
    
    def load_model(self):
        """Charge le modèle ML"""
        try:
            import pickle
            import os
            
            if not os.path.exists(self.model_path):
                print(f"⚠️  Modèle non trouvé: {self.model_path}")
                print("   Utilisation du mode estimation basique")
                return False
            
            with open(self.model_path, 'rb') as f:
                model_data = pickle.load(f)
            
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.label_encoders = model_data.get('label_encoders', {})
            self.feature_columns = model_data.get('feature_columns', [])
            
            print(f"✅ Modèle prévention chargé: {len(self.feature_columns)} features")
            return True
            
        except Exception as e:
            print(f"❌ Erreur chargement modèle prévention: {e}")
            return False
    
    def calculate_prevention_score(self, form_data):
        """
        Calcule le score de prévention
        form_data: dict avec age, bmi, family_history, etc.
        """
        try:
            # Si modèle ML disponible, l'utiliser
            if self.model is not None:
                return self._predict_with_model(form_data)
            else:
                # Mode estimation basique
                return self._estimate_basic_score(form_data)
                
        except Exception as e:
            print(f"Erreur calcul score: {e}")
            return self._estimate_basic_score(form_data)
    
    def _predict_with_model(self, form_data):
        """Prédiction avec modèle ML"""
        import pandas as pd
        import numpy as np
        
        # Préparer les features
        features = {}
        
        # Mapper les données du formulaire aux features du modèle
        mapping = {
            'age': 'age',
            'bmi': 'bmi',
            'family_history': 'family_history',
            'alcohol': 'alcohol_use',
            'physical_activity': 'physical_activity',
            'smoking': 'smoking',
            'hormone_therapy': 'hormone_therapy',
            'breast_density': 'breast_density'
        }
        
        for form_key, model_key in mapping.items():
            if form_key in form_data:
                features[model_key] = form_data[form_key]
        
        # Remplir les features manquantes
        for feat in self.feature_columns:
            if feat not in features:
                features[feat] = 0  # Valeur par défaut
        
        # Créer DataFrame
        df = pd.DataFrame([features])
        
        # Réorganiser colonnes
        missing_cols = set(self.feature_columns) - set(df.columns)
        for col in missing_cols:
            df[col] = 0
        
        df = df[self.feature_columns]
        
        # Encodage
        for col, encoder in self.label_encoders.items():
            if col in df.columns:
                # Gérer nouvelles valeurs
                df[col] = df[col].apply(
                    lambda x: x if str(x) in encoder.classes_ else encoder.classes_[0]
                )
                df[col] = encoder.transform(df[col].astype(str))
        
        # Normalisation
        X = self.scaler.transform(df)
        
        # Prédiction
        prediction = self.model.predict(X)[0]
        probabilities = self.model.predict_proba(X)[0]
        
        # Décodage
        if 'risk_level' in self.label_encoders:
            le = self.label_encoders['risk_level']
            prediction = le.inverse_transform([prediction])[0]
        
        # Score 0-100
        risk_score = float(np.max(probabilities)) * 100
        
        return self._format_result(form_data, risk_score, str(prediction))
    
    def _estimate_basic_score(self, form_data):
        """Estimation basique sans modèle ML"""
        score = 50  # Base
        
        # Facteurs de risque
        age = int(form_data.get('age', 40))
        if age > 60: score += 25
        elif age > 50: score += 15
        elif age > 40: score += 5
        
        bmi = float(form_data.get('bmi', 25))
        if bmi > 35: score += 20
        elif bmi > 30: score += 15
        elif bmi > 25: score += 5
        
        family = form_data.get('family_history', 'none')
        if family == 'multiple': score += 25
        elif family == 'first': score += 20
        elif family == 'second': score += 10
        
        alcohol = form_data.get('alcohol', 'never')
        if alcohol == 'daily': score += 15
        elif alcohol == 'weekly': score += 10
        elif alcohol == 'occasional': score += 5
        
        activity = form_data.get('physical_activity', 'moderate')
        if activity == 'sedentary': score += 15
        elif activity == 'light': score += 5
        
        smoking = form_data.get('smoking', 'never')
        if smoking == 'current': score += 20
        elif smoking == 'former': score += 10
        
        # Limiter score
        score = max(0, min(100, score))
        
        # Niveau de risque
        if score < 30: risk_level = 'Faible'
        elif score < 50: risk_level = 'Modéré'
        elif score < 70: risk_level = 'Élevé'
        else: risk_level = 'Très élevé'
        
        return self._format_result(form_data, score, risk_level)
    
    def _format_result(self, form_data, score, risk_level):
        """Formate le résultat"""
        # Facteurs principaux
        top_factors = []
        
        age = int(form_data.get('age', 40))
        if age > 50:
            top_factors.append({
                'name': f'Âge ({age} ans)',
                'impact': 'Élevé' if age > 60 else 'Moyen',
                'modifiable': False
            })
        
        bmi = float(form_data.get('bmi', 25))
        if bmi > 25:
            top_factors.append({
                'name': f'IMC ({bmi})',
                'impact': 'Élevé' if bmi > 30 else 'Moyen',
                'modifiable': True
            })
        
        family = form_data.get('family_history', 'none')
        if family != 'none':
            top_factors.append({
                'name': 'Antécédents familiaux',
                'impact': 'Élevé' if family in ['first', 'multiple'] else 'Moyen',
                'modifiable': False
            })
        
        # Recommandations
        recommendations = []
        
        if risk_level in ['Élevé', 'Très élevé']:
            recommendations.append({
                'priority': 'Haute',
                'title': 'Consultation spécialisée',
                'description': 'Prendre rendez-vous avec un oncologue',
                'action': 'Prendre RDV',
                'timeline': '1 mois'
            })
        
        if bmi > 25:
            recommendations.append({
                'priority': 'Moyenne',
                'title': 'Gestion du poids',
                'description': f'Objectif: IMC < 25 (actuel: {bmi})',
                'action': 'Suivi nutrition',
                'timeline': '3 mois'
            })
        
        if form_data.get('physical_activity') in ['sedentary', 'light']:
            recommendations.append({
                'priority': 'Moyenne',
                'title': 'Activité physique',
                'description': '150 min/semaine d\'exercice modéré',
                'action': 'Programmer séances',
                'timeline': '2 semaines'
            })
        
        if age >= 50 or risk_level in ['Élevé', 'Très élevé']:
            freq = 'annuel' if risk_level in ['Élevé', 'Très élevé'] else 'tous les 2 ans'
            recommendations.append({
                'priority': 'Haute' if age >= 50 else 'Moyenne',
                'title': 'Mammographie',
                'description': f'Dépistage {freq} recommandé',
                'action': 'Programmer examen',
                'timeline': '3 mois'
            })
        
        # Plan d'action 30 jours
        action_plan = [
            {'day': 1, 'task': 'Commencer journal alimentaire', 'completed': False},
            {'day': 3, 'task': 'Marcher 30 minutes', 'completed': False},
            {'day': 7, 'task': 'Réduire sucre et graisses', 'completed': False},
            {'day': 14, 'task': 'Faire séance sport', 'completed': False},
            {'day': 21, 'task': 'Mesurer IMC', 'completed': False},
            {'day': 30, 'task': 'Réévaluer objectifs', 'completed': False}
        ]
        
        # Prochain dépistage
        from datetime import datetime, timedelta
        next_screening = datetime.now() + timedelta(days=180 if age < 50 else 90)
        
        return {
            'success': True,
            'risk_score': round(score, 1),
            'risk_level': risk_level,
            'top_factors': top_factors[:3],
            'recommendations': recommendations,
            'action_plan': action_plan,
            'next_screening': next_screening.strftime('%d/%m/%Y'),
            'model_used': 'GradientBoosting' if self.model else 'BasicEstimation'
        }
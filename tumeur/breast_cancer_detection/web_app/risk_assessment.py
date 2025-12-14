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


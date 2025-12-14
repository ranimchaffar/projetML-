"""
Module de suivi longitudinal de la santé des patients
Gère l'historique, les tendances et l'évolution des facteurs de risque
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from risk_assessment import RiskAssessment
from recommendation_engine import RecommendationEngine

class PatientHealthTracker:
    """Suivi de l'évolution de la santé des patients dans le temps"""
    
    def __init__(self, storage_path=None):
        """
        Initialiser le tracker
        
        Args:
            storage_path: Chemin pour stocker les données (JSON ou DB)
        """
        self.storage_path = storage_path or os.path.join(
            os.path.dirname(__file__), 'data', 'patient_history.json'
        )
        self.risk_assessor = RiskAssessment()
        self.recommendation_engine = RecommendationEngine()
        self.patient_history = self._load_history()
    
    def _load_history(self) -> Dict:
        """Charger l'historique des patients"""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError, OSError):
                return {}
        return {}
    
    def _save_history(self):
        """Sauvegarder l'historique"""
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        with open(self.storage_path, 'w', encoding='utf-8') as f:
            json.dump(self.patient_history, f, indent=2, ensure_ascii=False)
    
    def add_health_record(self, patient_id: str, patient_data: Dict) -> Dict:
        """
        Ajouter un enregistrement de santé pour un patient
        
        Args:
            patient_id: ID du patient
            patient_data: Données actuelles du patient
        
        Returns:
            Enregistrement créé avec évaluation
        """
        # Calculer le score de risque
        risk_assessment = self.risk_assessor.calculate_risk_score(patient_data)
        
        # Générer les recommandations
        recommendations = self.recommendation_engine.generate_recommendations(
            patient_data, risk_assessment
        )
        
        # Créer l'enregistrement
        record = {
            'patient_id': patient_id,
            'timestamp': datetime.now().isoformat(),
            'date': datetime.now().strftime('%Y-%m-%d'),
            'patient_data': patient_data,
            'risk_assessment': risk_assessment,
            'recommendations': recommendations,
            'action_plan_30d': self.recommendation_engine.get_action_plan(recommendations, '30_days'),
            'action_plan_90d': self.recommendation_engine.get_action_plan(recommendations, '90_days')
        }
        
        # Ajouter à l'historique
        if patient_id not in self.patient_history:
            self.patient_history[patient_id] = {
                'patient_id': patient_id,
                'created_at': datetime.now().isoformat(),
                'records': []
            }
        
        self.patient_history[patient_id]['records'].append(record)
        self.patient_history[patient_id]['updated_at'] = datetime.now().isoformat()
        
        # Garder seulement les 50 derniers enregistrements
        if len(self.patient_history[patient_id]['records']) > 50:
            self.patient_history[patient_id]['records'] = \
                self.patient_history[patient_id]['records'][-50:]
        
        self._save_history()
        
        return record
    
    def get_patient_history(self, patient_id: str, limit: int = 10) -> List[Dict]:
        """
        Récupérer l'historique d'un patient
        
        Args:
            patient_id: ID du patient
            limit: Nombre maximum d'enregistrements à retourner
        
        Returns:
            Liste des enregistrements (plus récents en premier)
        """
        if patient_id not in self.patient_history:
            return []
        
        records = self.patient_history[patient_id]['records']
        return sorted(records, key=lambda x: x['timestamp'], reverse=True)[:limit]
    
    def get_risk_trend(self, patient_id: str) -> Dict:
        """
        Analyser la tendance du risque pour un patient
        
        Args:
            patient_id: ID du patient
        
        Returns:
            Analyse de tendance
        """
        history = self.get_patient_history(patient_id, limit=20)
        
        if len(history) < 2:
            return {
                'trend': 'insufficient_data',
                'message': 'Données insuffisantes pour analyser la tendance'
            }
        
        # Extraire les scores de risque
        scores = [r['risk_assessment']['risk_score'] for r in history]
        dates = [r['date'] for r in history]
        
        # Calculer la tendance
        first_score = scores[-1]  # Plus ancien
        last_score = scores[0]    # Plus récent
        change = last_score - first_score
        
        # Calculer la pente (tendance)
        if len(scores) >= 3:
            recent_scores = scores[:3]
            older_scores = scores[-3:]
            recent_avg = sum(recent_scores) / len(recent_scores)
            older_avg = sum(older_scores) / len(older_scores)
            slope = recent_avg - older_avg
        else:
            slope = change
        
        # Déterminer la tendance
        if slope > 3:
            trend = 'increasing'
            trend_message = 'Votre risque augmente'
            recommendation = 'Consultez votre médecin et suivez les recommandations prioritaires'
        elif slope < -3:
            trend = 'decreasing'
            trend_message = 'Excellent ! Votre risque diminue'
            recommendation = 'Continuez vos efforts, vous êtes sur la bonne voie !'
        else:
            trend = 'stable'
            trend_message = 'Votre risque est stable'
            recommendation = 'Maintenez vos bonnes habitudes et continuez à suivre les recommandations'
        
        return {
            'trend': trend,
            'trend_message': trend_message,
            'change': round(change, 2),
            'slope': round(slope, 2),
            'first_score': round(first_score, 2),
            'last_score': round(last_score, 2),
            'recommendation': recommendation,
            'scores': scores,
            'dates': dates,
            'data_points': len(scores)
        }
    
    def get_factor_evolution(self, patient_id: str, factor_name: str) -> Dict:
        """
        Analyser l'évolution d'un facteur spécifique
        
        Args:
            patient_id: ID du patient
            factor_name: Nom du facteur à analyser
        
        Returns:
            Évolution du facteur
        """
        history = self.get_patient_history(patient_id, limit=20)
        
        if not history:
            return {'error': 'Aucune donnée disponible'}
        
        # Extraire les valeurs du facteur
        values = []
        dates = []
        
        for record in reversed(history):  # Plus ancien au plus récent
            patient_data = record.get('patient_data', {})
            if factor_name in patient_data:
                values.append(patient_data[factor_name])
                dates.append(record['date'])
        
        if not values:
            return {'error': f'Facteur {factor_name} non trouvé dans les données'}
        
        # Calculer l'évolution
        first_value = values[0]
        last_value = values[-1]
        change = last_value - first_value
        
        # Déterminer si c'est une amélioration (selon le facteur)
        is_improvement = False
        if factor_name in ['fruit_veg_intake', 'physical_activity', 'calcium_intake']:
            is_improvement = change > 0  # Plus = mieux
        elif factor_name in ['smoking', 'alcohol_use', 'obesity', 'diet_red_meat', 'diet_salted_processed']:
            is_improvement = change < 0  # Moins = mieux
        
        return {
            'factor_name': factor_name,
            'first_value': first_value,
            'last_value': last_value,
            'change': round(change, 2),
            'is_improvement': is_improvement,
            'values': values,
            'dates': dates,
            'data_points': len(values)
        }
    
    def get_improvement_summary(self, patient_id: str) -> Dict:
        """
        Résumé des améliorations du patient
        
        Args:
            patient_id: ID du patient
        
        Returns:
            Résumé des améliorations
        """
        history = self.get_patient_history(patient_id, limit=10)
        
        if len(history) < 2:
            return {
                'total_improvements': 0,
                'improved_factors': [],
                'message': 'Données insuffisantes pour évaluer les améliorations'
            }
        
        # Comparer les facteurs modifiables
        first_record = history[-1]  # Plus ancien
        last_record = history[0]    # Plus récent
        
        first_data = first_record.get('patient_data', {})
        last_data = last_record.get('patient_data', {})
        
        modifiable_factors = [
            'smoking', 'alcohol_use', 'obesity', 'diet_red_meat',
            'diet_salted_processed', 'fruit_veg_intake', 'physical_activity'
        ]
        
        improved_factors = []
        
        for factor in modifiable_factors:
            if factor in first_data and factor in last_data:
                first_val = first_data[factor]
                last_val = last_data[factor]
                
                # Déterminer si amélioration
                if factor in ['fruit_veg_intake', 'physical_activity']:
                    improved = last_val > first_val
                else:
                    improved = last_val < first_val
                
                if improved:
                    change = abs(last_val - first_val)
                    if change >= 1:  # Amélioration significative
                        improved_factors.append({
                            'factor': factor,
                            'change': round(change, 1),
                            'direction': 'increase' if factor in ['fruit_veg_intake', 'physical_activity'] else 'decrease'
                        })
        
        return {
            'total_improvements': len(improved_factors),
            'improved_factors': improved_factors,
            'message': f'{len(improved_factors)} facteur(s) amélioré(s) depuis le dernier enregistrement',
            'first_date': first_record['date'],
            'last_date': last_record['date']
        }
    
    def get_next_screening_date(self, patient_id: str) -> Optional[Dict]:
        """
        Calculer la date du prochain dépistage recommandé
        
        Args:
            patient_id: ID du patient
        
        Returns:
            Informations sur le prochain dépistage
        """
        history = self.get_patient_history(patient_id, limit=1)
        
        if not history:
            return None
        
        last_record = history[0]
        recommendations = last_record.get('recommendations', [])
        
        # Chercher la recommandation de dépistage
        screening_rec = next(
            (r for r in recommendations if r.get('id') == 'screening_schedule'),
            None
        )
        
        if not screening_rec:
            return None
        
        # Calculer la date
        last_date = datetime.fromisoformat(last_record['timestamp'])
        
        if screening_rec.get('frequency') == 'annuel':
            next_date = last_date + timedelta(days=365)
        elif screening_rec.get('frequency') == 'tous les 2 ans':
            next_date = last_date + timedelta(days=730)
        else:
            next_date = last_date + timedelta(days=548)  # 18 mois
        
        days_until = (next_date - datetime.now()).days
        
        return {
            'next_screening_date': next_date.strftime('%Y-%m-%d'),
            'days_until': days_until,
            'frequency': screening_rec.get('frequency'),
            'is_due': days_until <= 30,
            'recommendation': screening_rec
        }

# Instance globale
health_tracker = PatientHealthTracker()


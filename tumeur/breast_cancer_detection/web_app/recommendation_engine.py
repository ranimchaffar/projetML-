"""
Moteur de recommandations personnalisées pour la prévention du cancer
Génère des recommandations basées sur les facteurs de risque individuels
"""

from typing import Dict, List
from risk_assessment import RiskAssessment

class RecommendationEngine:
    """Génère des recommandations personnalisées pour réduire les risques"""
    
    def __init__(self):
        self.risk_assessor = RiskAssessment()
        
        # Seuils pour déclencher des recommandations
        self.thresholds = {
            'smoking': 3,  # Si > 3/10, recommandation arrêt tabac
            'alcohol_use': 5,  # Si > 5/10, recommandation réduction alcool
            'obesity': 6,  # Si > 6/10, recommandation perte de poids
            'bmi': 25,  # Si BMI > 25, recommandation
            'diet_red_meat': 6,  # Si > 6/10, réduire viande rouge
            'diet_salted_processed': 6,  # Si > 6/10, réduire transformés
            'fruit_veg_intake': 5,  # Si < 5/10, augmenter fruits/légumes
            'physical_activity': 5,  # Si < 5/10, augmenter activité
        }
    
    def generate_recommendations(self, patient_data: Dict, risk_assessment: Dict = None) -> List[Dict]:
        """
        Générer des recommandations personnalisées pour un patient
        
        Args:
            patient_data: Données du patient
            risk_assessment: Résultat de l'évaluation des risques (optionnel)
        
        Returns:
            Liste de recommandations priorisées
        """
        if risk_assessment is None:
            risk_assessment = self.risk_assessor.calculate_risk_score(patient_data)
        
        recommendations = []
        
        # 1. Recommandations tabagisme
        if patient_data.get('smoking', 0) >= self.thresholds['smoking']:
            priority = 'high' if patient_data.get('smoking', 0) >= 7 else 'medium'
            recommendations.append({
                'id': 'smoking_cessation',
                'type': 'lifestyle',
                'category': 'tabagisme',
                'priority': priority,
                'title': 'Arrêter le tabac',
                'description': f'Votre consommation de tabac ({patient_data.get("smoking", 0)}/10) augmente significativement votre risque.',
                'action': 'Programme de sevrage tabagique',
                'impact': 'Réduction du risque de 20-40%',
                'difficulty': 'high',
                'estimated_time': '3-6 mois',
                'resources': [
                    'Consultation avec un tabacologue',
                    'Support en ligne pour arrêter',
                    'Groupes de soutien'
                ],
                'milestones': [
                    'Réduire de 50% en 1 mois',
                    'Arrêt complet en 3 mois',
                    'Maintenir l\'abstinence 6 mois'
                ]
            })
        
        # 2. Recommandations alcool
        if patient_data.get('alcohol_use', 0) >= self.thresholds['alcohol_use']:
            recommendations.append({
                'id': 'alcohol_reduction',
                'type': 'lifestyle',
                'category': 'alcool',
                'priority': 'medium',
                'title': 'Réduire la consommation d\'alcool',
                'description': f'Limiter à 1-2 verres par jour maximum (actuellement {patient_data.get("alcohol_use", 0)}/10).',
                'action': 'Plan de réduction progressive',
                'impact': 'Réduction du risque de 5-10%',
                'difficulty': 'medium',
                'estimated_time': '1-2 mois',
                'resources': [
                    'Journal de consommation',
                    'Alternatives sans alcool',
                    'Support professionnel si nécessaire'
                ],
                'milestones': [
                    'Réduire de 30% en 2 semaines',
                    'Atteindre objectif en 1 mois',
                    'Maintenir consommation modérée'
                ]
            })
        
        # 3. Recommandations poids/BMI
        bmi = patient_data.get('bmi', 25)
        obesity = patient_data.get('obesity', 0)
        
        if bmi > self.thresholds['bmi'] or obesity >= self.thresholds['obesity']:
            target_bmi = 25 if bmi > 30 else bmi - 2
            weight_to_lose = ((bmi - target_bmi) * (patient_data.get('height', 1.70) ** 2)) if 'height' in patient_data else None
            
            recommendations.append({
                'id': 'weight_management',
                'type': 'lifestyle',
                'category': 'poids',
                'priority': 'high' if bmi > 30 else 'medium',
                'title': 'Gérer son poids',
                'description': f'Votre BMI ({bmi:.1f}) est au-dessus de la normale. Objectif: BMI {target_bmi:.1f}',
                'action': f'Perdre {weight_to_lose:.1f} kg' if weight_to_lose else 'Perdre du poids progressivement',
                'impact': 'Réduction du risque de 10-15%',
                'difficulty': 'high',
                'estimated_time': '3-6 mois',
                'resources': [
                    'Consultation nutritionniste',
                    'Programme d\'exercice personnalisé',
                    'Suivi régulier du poids'
                ],
                'milestones': [
                    'Perdre 2-3 kg en 1 mois',
                    'Atteindre 50% de l\'objectif en 3 mois',
                    'Maintenir le poids cible'
                ]
            })
        
        # 4. Recommandations nutrition - Viande rouge
        if patient_data.get('diet_red_meat', 5) >= self.thresholds['diet_red_meat']:
            recommendations.append({
                'id': 'reduce_red_meat',
                'type': 'nutrition',
                'category': 'alimentation',
                'priority': 'medium',
                'title': 'Réduire la consommation de viande rouge',
                'description': f'Limiter à moins de 500g par semaine (actuellement {patient_data.get("diet_red_meat", 5)}/10).',
                'action': 'Remplacer par poisson, volaille, légumineuses',
                'impact': 'Réduction du risque de 5-8%',
                'difficulty': 'low',
                'estimated_time': '1 mois',
                'resources': [
                    'Recettes alternatives',
                    'Guide des portions',
                    'Plan de repas hebdomadaire'
                ],
                'milestones': [
                    'Réduire de 50% en 2 semaines',
                    'Atteindre objectif en 1 mois',
                    'Maintenir nouvelle habitude'
                ]
            })
        
        # 5. Recommandations nutrition - Fruits et légumes
        if patient_data.get('fruit_veg_intake', 5) < self.thresholds['fruit_veg_intake']:
            recommendations.append({
                'id': 'increase_fruits_vegetables',
                'type': 'nutrition',
                'category': 'alimentation',
                'priority': 'high',
                'title': 'Augmenter la consommation de fruits et légumes',
                'description': f'Objectif: 5 portions par jour minimum (actuellement {patient_data.get("fruit_veg_intake", 5)}/10).',
                'action': 'Ajouter 2-3 portions par jour',
                'impact': 'Réduction du risque de 8-12%',
                'difficulty': 'low',
                'estimated_time': '2-3 semaines',
                'resources': [
                    'Guide des portions',
                    'Recettes simples et rapides',
                    'Liste de courses optimisée'
                ],
                'milestones': [
                    'Atteindre 3 portions/jour en 1 semaine',
                    'Atteindre 5 portions/jour en 2 semaines',
                    'Maintenir 5+ portions/jour'
                ]
            })
        
        # 6. Recommandations activité physique
        if patient_data.get('physical_activity', 5) < self.thresholds['physical_activity']:
            recommendations.append({
                'id': 'increase_physical_activity',
                'type': 'lifestyle',
                'category': 'activité',
                'priority': 'high',
                'title': 'Augmenter l\'activité physique',
                'description': f'Objectif: 150 minutes d\'activité modérée par semaine (actuellement {patient_data.get("physical_activity", 5)}/10).',
                'action': 'Programme d\'exercice progressif',
                'impact': 'Réduction du risque de 15-20%',
                'difficulty': 'medium',
                'estimated_time': '2-3 mois',
                'resources': [
                    'Programme d\'exercices adapté',
                    'Application de suivi',
                    'Coaching en ligne'
                ],
                'milestones': [
                    '30 minutes, 3x/semaine en 2 semaines',
                    '150 minutes/semaine en 1 mois',
                    'Maintenir routine régulière'
                ]
            })
        
        # 7. Recommandations aliments transformés
        if patient_data.get('diet_salted_processed', 5) >= self.thresholds['diet_salted_processed']:
            recommendations.append({
                'id': 'reduce_processed_foods',
                'type': 'nutrition',
                'category': 'alimentation',
                'priority': 'medium',
                'title': 'Réduire les aliments transformés et salés',
                'description': f'Privilégier les aliments frais et peu transformés (actuellement {patient_data.get("diet_salted_processed", 5)}/10).',
                'action': 'Cuisiner plus souvent avec des ingrédients frais',
                'impact': 'Réduction du risque de 5-7%',
                'difficulty': 'medium',
                'estimated_time': '1-2 mois',
                'resources': [
                    'Recettes simples et rapides',
                    'Guide de lecture des étiquettes',
                    'Alternatives saines'
                ],
                'milestones': [
                    'Réduire de 30% en 2 semaines',
                    'Atteindre objectif en 1 mois',
                    'Maintenir nouvelles habitudes'
                ]
            })
        
        # 8. Recommandations dépistage (basé sur l'âge et le risque)
        age = patient_data.get('age', 50)
        risk_level = risk_assessment.get('risk_level', 'Medium')
        family_history = patient_data.get('family_history', 0)
        
        screening_rec = self._generate_screening_recommendations(age, risk_level, family_history)
        if screening_rec:
            recommendations.append(screening_rec)
        
        # 9. Recommandations génétiques (si antécédents familiaux)
        if family_history == 1 or patient_data.get('brca_mutation', 0) == 1:
            recommendations.append({
                'id': 'genetic_counseling',
                'type': 'medical',
                'category': 'génétique',
                'priority': 'high',
                'title': 'Consultation génétique',
                'description': 'Antécédents familiaux ou mutation BRCA détectés. Consultation recommandée.',
                'action': 'Prendre rendez-vous avec un généticien',
                'impact': 'Évaluation précise du risque génétique',
                'difficulty': 'low',
                'estimated_time': '1-2 semaines',
                'resources': [
                    'Liste de centres de génétique',
                    'Informations sur les tests génétiques',
                    'Support psychologique si nécessaire'
                ],
                'milestones': [
                    'Rendez-vous pris sous 2 semaines',
                    'Consultation effectuée',
                    'Suivi des recommandations'
                ]
            })
        
        # Trier par priorité et impact
        priority_order = {'high': 3, 'medium': 2, 'low': 1}
        recommendations.sort(key=lambda x: (
            priority_order.get(x.get('priority', 'low'), 1),
            -x.get('impact_value', 0) if 'impact_value' in x else 0
        ), reverse=True)
        
        # Ajouter un numéro d'ordre
        for i, rec in enumerate(recommendations, 1):
            rec['order'] = i
        
        return recommendations
    
    def _generate_screening_recommendations(self, age: int, risk_level: str, family_history: int) -> Dict:
        """Générer des recommandations de dépistage"""
        if age < 40:
            return None
        
        # Fréquence basée sur le niveau de risque
        if risk_level == 'Élevé' or family_history == 1:
            frequency = 'annuel'
            next_screening = 'dans 6 mois'
        elif risk_level == 'Moyen':
            frequency = 'tous les 2 ans'
            next_screening = 'dans 12 mois'
        else:
            frequency = 'tous les 2-3 ans'
            next_screening = 'dans 18-24 mois'
        
        return {
            'id': 'screening_schedule',
            'type': 'medical',
            'category': 'dépistage',
            'priority': 'high' if risk_level == 'Élevé' else 'medium',
            'title': 'Plan de dépistage personnalisé',
            'description': f'Dépistage recommandé: {frequency} (prochain: {next_screening})',
            'action': f'Programmer {frequency}',
            'impact': 'Détection précoce = meilleur pronostic',
            'difficulty': 'low',
            'estimated_time': '1 semaine',
            'resources': [
                'Calendrier de dépistage',
                'Centres de dépistage près de chez vous',
                'Rappels automatiques'
            ],
            'milestones': [
                'Rendez-vous pris',
                'Examen effectué',
                'Résultats reçus et discutés'
            ],
            'frequency': frequency,
            'next_screening': next_screening
        }
    
    def get_action_plan(self, recommendations: List[Dict], timeframe: str = '30_days') -> Dict:
        """
        Créer un plan d'action structuré
        
        Args:
            recommendations: Liste de recommandations
            timeframe: Période cible ('30_days', '90_days', '1_year')
        
        Returns:
            Plan d'action structuré
        """
        if timeframe == '30_days':
            # Prioriser les actions rapides et à fort impact
            priority_recs = [r for r in recommendations if r.get('priority') == 'high' and r.get('difficulty') != 'high']
        elif timeframe == '90_days':
            priority_recs = [r for r in recommendations if r.get('priority') in ['high', 'medium']]
        else:
            priority_recs = recommendations
        
        return {
            'timeframe': timeframe,
            'total_recommendations': len(priority_recs),
            'high_priority': len([r for r in priority_recs if r.get('priority') == 'high']),
            'medium_priority': len([r for r in priority_recs if r.get('priority') == 'medium']),
            'low_priority': len([r for r in priority_recs if r.get('priority') == 'low']),
            'recommendations': priority_recs,
            'estimated_impact': self._calculate_total_impact(priority_recs),
            'success_criteria': self._define_success_criteria(priority_recs)
        }
    
    def _calculate_total_impact(self, recommendations: List[Dict]) -> str:
        """Calculer l'impact total estimé"""
        # Estimation simplifiée
        total_reduction = len(recommendations) * 5  # ~5% par recommandation suivie
        return f'Réduction estimée du risque de {total_reduction}% si toutes les recommandations sont suivies'
    
    def _define_success_criteria(self, recommendations: List[Dict]) -> List[str]:
        """Définir les critères de succès"""
        criteria = []
        for rec in recommendations[:5]:  # Top 5
            if 'milestones' in rec and rec['milestones']:
                criteria.append(f"{rec['title']}: {rec['milestones'][0]}")
        return criteria

# Instance globale
recommendation_engine = RecommendationEngine()


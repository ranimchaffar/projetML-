# 🛡️ Système de Prévention Personnalisé - Documentation

## 📋 Vue d'ensemble

Le système de prévention personnalisé transforme l'application d'un simple outil de détection en une **plateforme complète de prévention et suivi** du cancer du sein.

## 🎯 Fonctionnalités Principales

### 1. **Évaluation des Risques** (`risk_assessment.py`)

Calcule un score de risque personnalisé (0-100) basé sur :
- **Facteurs modifiables** : Tabagisme, alcool, obésité, alimentation, activité physique
- **Facteurs non modifiables** : Âge, antécédents familiaux, mutations génétiques, exposition environnementale

**Utilisation :**
```python
from risk_assessment import risk_assessor

patient_data = {
    'age': 55,
    'smoking': 7,
    'alcohol_use': 5,
    'bmi': 28.5,
    'family_history': 0,
    # ... autres facteurs
}

risk_assessment = risk_assessor.calculate_risk_score(patient_data)
# Retourne: score, niveau, facteurs détaillés, top risques
```

### 2. **Moteur de Recommandations** (`recommendation_engine.py`)

Génère des recommandations personnalisées priorisées :
- **Nutrition** : Réduction viande rouge, augmentation fruits/légumes
- **Mode de vie** : Arrêt tabac, réduction alcool, gestion poids
- **Activité physique** : Programmes personnalisés
- **Dépistage** : Calendrier adapté au niveau de risque
- **Génétique** : Orientation vers consultation si nécessaire

**Utilisation :**
```python
from recommendation_engine import recommendation_engine

recommendations = recommendation_engine.generate_recommendations(patient_data, risk_assessment)
action_plan = recommendation_engine.get_action_plan(recommendations, '30_days')
```

### 3. **Suivi Longitudinal** (`patient_health_tracker.py`)

Gère l'historique et l'évolution des patients :
- Enregistrement des données de santé dans le temps
- Analyse des tendances (amélioration/détérioration)
- Suivi de l'évolution des facteurs modifiables
- Calcul du prochain dépistage recommandé

**Utilisation :**
```python
from patient_health_tracker import health_tracker

# Enregistrer une nouvelle mesure
record = health_tracker.add_health_record(patient_id, patient_data)

# Analyser la tendance
trend = health_tracker.get_risk_trend(patient_id)

# Voir les améliorations
improvements = health_tracker.get_improvement_summary(patient_id)
```

## 🔌 API Endpoints

### Évaluation des Risques

**POST** `/api/risk/assess`
```json
{
  "age": 55,
  "smoking": 7,
  "alcohol_use": 5,
  "bmi": 28.5,
  ...
}
```

**Réponse :**
```json
{
  "risk_assessment": {
    "risk_score": 65.5,
    "risk_level": "Élevé",
    "risk_color": "red",
    "modifiable_factors": {...},
    "top_risks": [...]
  },
  "population_comparison": {
    "percentile": 75.2,
    "comparison": "Votre risque est supérieur à la moyenne"
  }
}
```

### Recommandations

**POST** `/api/risk/recommendations`
```json
{
  "age": 55,
  "smoking": 7,
  ...
}
```

**Réponse :**
```json
{
  "recommendations": [
    {
      "id": "smoking_cessation",
      "type": "lifestyle",
      "priority": "high",
      "title": "Arrêter le tabac",
      "action": "Programme de sevrage",
      "impact": "Réduction du risque de 20-40%",
      "milestones": [...]
    },
    ...
  ],
  "action_plan_30d": {...},
  "action_plan_90d": {...}
}
```

### Suivi Patient

**POST** `/api/patient/record`
Enregistre les données de santé d'un patient

**GET** `/api/patient/<patient_id>/history`
Récupère l'historique

**GET** `/api/patient/<patient_id>/trend`
Analyse la tendance du risque

**GET** `/api/patient/<patient_id>/improvements`
Résumé des améliorations

**GET** `/api/patient/<patient_id>/screening`
Prochain dépistage recommandé

## 📊 Interface Patient Enrichie

### Nouvel Onglet "Prévention"

1. **Score de Risque**
   - Cercle visuel avec score 0-100
   - Niveau de risque (Faible/Moyen/Élevé)
   - Comparaison avec la population
   - Top 3 facteurs de risque

2. **Recommandations Prioritaires**
   - Liste des 5 recommandations principales
   - Priorité (haute/moyenne/basse)
   - Impact estimé
   - Objectifs et jalons

3. **Facteurs Modifiables**
   - Grille visuelle des facteurs
   - État actuel (bon/à améliorer)
   - Barres de progression

4. **Plan d'Action 30 jours**
   - Actions concrètes pour le mois
   - Timeline et objectifs

5. **Prochain Dépistage**
   - Date recommandée
   - Jours restants
   - Fréquence adaptée

## 🤖 Chatbot Enrichi

Nouvelles capacités :
- "Quels sont mes principaux facteurs de risque ?"
- "Que puis-je améliorer dans mon alimentation ?"
- "Quand dois-je faire mon prochain dépistage ?"
- "Comment réduire mon score de risque ?"
- "Comment évolue mon risque ?"

## 📁 Structure des Données

### Dataset `cancer-risk-factors.csv`

**Colonnes :**
- `Patient_ID` : Identifiant unique
- `Cancer_Type` : Type de cancer (Breast, Lung, etc.)
- `Age` : Âge du patient
- `Gender` : 0 = Femme, 1 = Homme
- `Smoking` : 0-10 (échelle de risque)
- `Alcohol_Use` : 0-10
- `Obesity` : 0-10
- `Family_History` : 0 ou 1
- `Diet_Red_Meat` : 0-10
- `Diet_Salted_Processed` : 0-10
- `Fruit_Veg_Intake` : 0-10
- `Physical_Activity` : 0-10
- `Air_Pollution` : 0-10
- `Occupational_Hazards` : 0-10
- `BRCA_Mutation` : 0 ou 1
- `H_Pylori_Infection` : 0 ou 1
- `Calcium_Intake` : 0-10
- `Overall_Risk_Score` : Score calculé
- `BMI` : Indice de masse corporelle
- `Physical_Activity_Level` : 0-10
- `Risk_Level` : Low/Medium/High

### Format Patient Data (API)

```json
{
  "patient_id": "PAT-001",
  "age": 55,
  "gender": 0,
  "smoking": 7,
  "alcohol_use": 5,
  "obesity": 6,
  "family_history": 0,
  "diet_red_meat": 6,
  "diet_salted_processed": 5,
  "fruit_veg_intake": 4,
  "physical_activity": 3,
  "air_pollution": 5,
  "occupational_hazards": 2,
  "bmi": 28.5,
  "brca_mutation": 0
}
```

## 🎨 Visualisations

### Score de Risque
- Cercle avec score 0-100
- Couleur selon niveau (vert/orange/rouge)
- Comparaison percentile

### Facteurs Modifiables
- Grille de cartes
- Barres de progression
- Indicateurs visuels (✅/⚠️)

### Tendances
- Graphiques d'évolution dans le temps
- Comparaison avant/après
- Indicateurs d'amélioration

## 🔒 Sécurité et Confidentialité

⚠️ **Important pour la production :**

1. **Chiffrement** : Toutes les données patient doivent être chiffrées
2. **Authentification** : Système robuste d'authentification
3. **Autorisation** : Contrôle d'accès aux données patient
4. **Audit** : Journalisation de tous les accès
5. **RGPD/HIPAA** : Conformité réglementaire
6. **Anonymisation** : Pour les analyses statistiques

## 📈 Métriques de Succès

1. **Réduction du score de risque** moyen des patients
2. **Adhérence aux recommandations** (% suivies)
3. **Amélioration des facteurs modifiables** (BMI, activité...)
4. **Taux de dépistage** dans les délais recommandés
5. **Satisfaction patient** avec le suivi

## 🚀 Utilisation Rapide

### Pour un Patient

1. Se connecter à l'interface patient
2. Aller dans l'onglet "Prévention"
3. Voir son score de risque et recommandations
4. Suivre son plan d'action
5. Enregistrer régulièrement ses données pour suivre l'évolution

### Pour un Développeur

```python
# 1. Évaluer les risques
from risk_assessment import risk_assessor
risk = risk_assessor.calculate_risk_score(patient_data)

# 2. Générer recommandations
from recommendation_engine import recommendation_engine
recs = recommendation_engine.generate_recommendations(patient_data, risk)

# 3. Enregistrer pour suivi
from patient_health_tracker import health_tracker
record = health_tracker.add_health_record(patient_id, patient_data)
```

## 📝 Notes Importantes

- **Ce n'est pas un diagnostic médical** : Le système est un outil d'aide à la décision
- **Consultation professionnelle requise** : Toujours consulter un médecin
- **Données de démo** : Les données utilisées sont des exemples
- **Amélioration continue** : Le système peut être affiné avec plus de données

## 🔄 Prochaines Étapes

1. Intégrer une vraie base de données (PostgreSQL/SQLite)
2. Ajouter l'authentification utilisateur
3. Implémenter les notifications/rappels
4. Créer des rapports PDF personnalisés
5. Ajouter des graphiques d'évolution avancés
6. Intégrer avec des wearables (fitness trackers)
7. Ajouter un module de messagerie patient-médecin

---

**Système développé pour améliorer la prévention et le suivi du cancer du sein** 🎯


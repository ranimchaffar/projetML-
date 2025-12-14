# OncoAssistant Pro - Application Web

Application web complète pour la détection du cancer du sein avec interfaces médecin, patient et chatbot médical.

## 🚀 Installation

### 1. Installer les dépendances

```bash
pip install -r requirements_web.txt
```

### 2. Préparer les modèles ML

Assurez-vous que les modèles sont entraînés et sauvegardés dans :
- `web_app/saved_models/` ou
- `models/saved_models/`

Les modèles doivent être nommés : `mlp.joblib`, `svm.joblib`, `softmax.joblib`, etc.

### 3. Lancer l'application

```bash
cd web_app
python app.py
```

L'application sera accessible sur : `http://localhost:5000`

## 📁 Structure du Projet

```
web_app/
├── app.py                 # Application Flask principale
├── medical_api.py         # API pour les prédictions ML
├── chatbot_engine.py      # Moteur du chatbot médical
├── static/
│   ├── css/
│   │   └── style.css      # Styles CSS
│   └── js/
│       ├── app.js         # JavaScript commun
│       ├── doctor.js      # Interface médecin
│       ├── patient.js     # Interface patient
│       └── chatbot.js     # Chatbot
└── templates/
    ├── index.html         # Page d'accueil
    ├── doctor.html        # Interface médecin
    ├── patient.html       # Interface patient
    ├── chatbot.html       # Interface chatbot
    └── stats.html         # Statistiques
```

## 🎯 Fonctionnalités

### Interface Médecin 👨‍⚕️

- **Dashboard** : Statistiques et vue d'ensemble
- **Upload CSV** : Analyse de fichiers CSV avec données patient
- **Saisie manuelle** : Entrée manuelle des 30 caractéristiques
- **Comparaison de modèles** : Visualisation des performances
- **Historique** : Consultation des analyses précédentes

### Interface Patient 👩‍⚕️

- **Connexion sécurisée** : Accès avec identifiants
- **Résultats** : Visualisation des résultats d'analyse
- **Historique** : Timeline des analyses précédentes
- **Éducation** : Ressources sur la prévention
- **Messagerie** : Communication avec le médecin

### Chatbot Médical 🤖

- **Questions/Réponses** : Réponses aux questions médicales
- **Évaluation des risques** : Calcul basique du niveau de risque
- **Support multilingue** : Interface en français
- **Base de connaissances** : Informations sur :
  - Symptômes
  - BI-RADS
  - Prévention
  - Facteurs de risque
  - Traitements

## 🔌 API Endpoints

### Statut et Informations

- `GET /api/status` - Statut de l'API et modèles chargés
- `GET /api/models` - Liste des modèles disponibles
- `GET /api/features` - Liste des 30 features attendues

### Prédictions

- `POST /api/predict` - Faire une prédiction
  ```json
  {
    "features": [30 valeurs numériques],
    "model": "all" ou nom du modèle
  }
  ```

- `GET /api/predict/sample` - Prédiction avec données d'exemple

- `POST /api/analyze` - Analyser un fichier CSV
  - Form-data avec champ `file` (fichier CSV)

### Chatbot

- `POST /api/chatbot` - Envoyer un message au chatbot
  ```json
  {
    "message": "Votre question"
  }
  ```

- `POST /api/chatbot/risk` - Évaluer les risques
  ```json
  {
    "age": 45,
    "family_history": false,
    "previous_cancer": false
  }
  ```

## 📊 Format des Données

### Features (30 caractéristiques)

Le système attend exactement 30 valeurs numériques correspondant aux caractéristiques du dataset WDBC :

1. radius_mean
2. texture_mean
3. perimeter_mean
4. area_mean
5. smoothness_mean
6. compactness_mean
7. concavity_mean
8. concave_points_mean
9. symmetry_mean
10. fractal_dimension_mean
11. radius_se
12. texture_se
13. perimeter_se
14. area_se
15. smoothness_se
16. compactness_se
17. concavity_se
18. concave_points_se
19. symmetry_se
20. fractal_dimension_se
21. radius_worst
22. texture_worst
23. perimeter_worst
24. area_worst
25. smoothness_worst
26. compactness_worst
27. concavity_worst
28. concave_points_worst
29. symmetry_worst
30. fractal_dimension_worst

### Format CSV

Le fichier CSV doit contenir exactement 30 colonnes (une par feature), sans en-tête ou avec en-têtes correspondant aux noms des features.

## ⚠️ Avertissements Importants

1. **Ce n'est pas un diagnostic médical** : Le système est un outil d'aide à la décision, pas un diagnostic définitif.

2. **Consultation professionnelle requise** : Toujours consulter un professionnel de santé pour interpréter les résultats.

3. **Données sensibles** : En production, implémenter :
   - Authentification robuste
   - Chiffrement des données
   - Conformité RGPD/HIPAA
   - Journal d'audit

## 🛠️ Développement

### Mode Debug

L'application est lancée en mode debug par défaut. Pour la production :

```python
app.run(debug=False, host='0.0.0.0', port=5000)
```

### Variables d'Environnement

- `PORT` : Port d'écoute (défaut: 5000)

## 📝 Notes

- Les modèles doivent être entraînés avec les mêmes features dans le même ordre
- Le scaler utilisé à l'entraînement devrait être sauvegardé et chargé pour une meilleure précision
- En production, utiliser une base de données pour stocker les résultats et l'historique

## 🔒 Sécurité

Pour un déploiement en production :

1. Implémenter l'authentification (JWT, sessions)
2. Chiffrer les données sensibles
3. Utiliser HTTPS
4. Mettre en place un système de logs
5. Ajouter des limites de taux (rate limiting)
6. Valider et sanitizer toutes les entrées

## 📞 Support

Pour toute question ou problème, consultez la documentation principale du projet.


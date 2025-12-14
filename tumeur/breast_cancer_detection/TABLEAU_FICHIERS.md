# 📋 TABLEAU RÉCAPITULATIF - FICHIERS UTILISÉS

## ⚡ RÉSUMÉ RAPIDE

| # | Catégorie | Fichier | Rôle | Critique? |
|---|-----------|---------|------|-----------|
| 1 | **Backend** | `web_app/app.py` | Application Flask principale | ⭐⭐⭐ |
| 2 | **Backend** | `web_app/medical_api.py` | Logique prédictions & endpoints API | ⭐⭐⭐ |
| 3 | **Frontend** | `web_app/templates/doctor.html` | Template HTML dashboard | ⭐⭐ |
| 4 | **Frontend** | `web_app/static/js/doctor.js` | JavaScript interactif (upload, affichage) | ⭐⭐⭐ |
| 5 | **Frontend** | `web_app/static/css/style.css` | Styling UI | ⭐ |
| 6 | **ML** | `src/data_preprocessing.py` | Nettoyage & normalisation données | ⭐⭐ |
| 7 | **ML** | `src/models.py` | Définition des 6 modèles | ⭐⭐ |
| 8 | **Modèles** | `models/saved_models/mlp.joblib` | Modèle entraîné MLP | ⭐⭐⭐ |
| 9 | **Modèles** | `models/saved_models/svm.joblib` | Modèle entraîné SVM | ⭐⭐⭐ |
| 10 | **Modèles** | `models/saved_models/softmax.joblib` | Modèle entraîné Softmax | ⭐⭐⭐ |
| 11 | **Modèles** | `models/saved_models/linear_regression.joblib` | Modèle entraîné Régression Linéaire | ⭐⭐⭐ |
| 12 | **Modèles** | `models/saved_models/nn_l1.joblib` | Modèle entraîné KNN L1 | ⭐⭐⭐ |
| 13 | **Modèles** | `models/saved_models/nn_l2.joblib` | Modèle entraîné KNN L2 | ⭐⭐⭐ |
| 14 | **Modèles** | `models/saved_models/scaler.joblib` | StandardScaler (normalisation) | ⭐⭐ |
| 15 | **Config** | `config/hyperparameters.yaml` | Hyperparamètres des modèles | ⭐ |
| 16 | **Données** | `data/raw/data.csv` | Données brutes WDBC | ⭐ |
| 17 | **Données** | `data/processed/wdbc_cleaned.csv` | Données nettoyées | ⭐ |
| 18 | **Données** | `data/processed/X_train.npy` | Features entraînement (numpy) | ⭐ |
| 19 | **Données** | `data/processed/X_test.npy` | Features test (numpy) | ⭐ |
| 20 | **Données** | `data/processed/y_train.npy` | Labels entraînement (numpy) | ⭐ |
| 21 | **Données** | `data/processed/y_test.npy` | Labels test (numpy) | ⭐ |
| 22 | **Utilitaires** | `main.py` | Script entraînement principal | ⭐ |
| 23 | **Tests** | `test_simple.py` | Tests unitaires | ⭐ |
| 24 | **Dépendances** | `requirements.txt` | Dépendances Python ML | ⭐⭐ |
| 25 | **Dépendances** | `requirements_web.txt` | Dépendances Flask/Web | ⭐⭐ |

---

## 📍 LOCALISATION EXACTE

### 🎨 Frontend (Web Interface)
```
web_app/
├── templates/
│   └── doctor.html                          (Ligne: 1-189)
├── static/
│   ├── css/
│   │   └── style.css                        (À consulter)
│   └── js/
│       └── doctor.js                        (Ligne: 1-571)
└── (Serve via Flask)
```

### 🔧 Backend (Serveur)
```
web_app/
├── app.py                                   (Ligne: 1-566)
├── medical_api.py                           (Ligne: 1-234)
└── autres modules
   ├── database.py
   ├── auth.py
   ├── chatbot_engine.py
   ├── risk_assessment.py
   ├── recommendation_engine.py
   ├── patient_health_tracker.py
   ├── notifications.py
   ├── pdf_reports.py
   └── diagnostic.py
```

### 🧠 Logique ML
```
src/
├── __init__.py
├── data_preprocessing.py                    (Ligne: 1-135)
└── models.py                                (Ligne: 1-236)
```

### 💾 Modèles Entraînés
```
models/saved_models/
├── linear_regression.joblib                 (~50-200 KB)
├── mlp.joblib                               (~200-500 KB)
├── nn_l1.joblib                             (~50 KB)
├── nn_l2.joblib                             (~50 KB)
├── softmax.joblib                           (~50 KB)
├── svm.joblib                               (~100 KB)
└── scaler.joblib                            (~5 KB)
```

### ⚙️ Configuration
```
config/
└── hyperparameters.yaml                     (À consulter)
```

### 📊 Données
```
data/
├── raw/
│   ├── data.csv                             (569 lignes, 31 colonnes)
│   └── cancer-risk-factors.csv
│
└── processed/
    ├── wdbc_cleaned.csv
    ├── train_data.csv
    ├── test_data.csv
    ├── X_train.npy                          (455, 30)
    ├── X_test.npy                           (114, 30)
    ├── y_train.npy                          (455,)
    └── y_test.npy                           (114,)
```

---

## 🔀 FLUX FICHIERS PAR ÉTAPE

### Étape 1: Démarrage Serveur
```
⬅ Démarrage Flask
   app.py
   ├─ Initialise Flask
   ├─ Charge medical_api
   │  ├─ Charge 6 modèles depuis models/saved_models/*.joblib
   │  └─ Charge scaler depuis models/saved_models/scaler.joblib
   ├─ Configure base de données (database.py)
   ├─ Configure authentification (auth.py)
   └─ Démarre serveur http://localhost:5000
```

### Étape 2: Affichage Interface
```
Browser → GET /doctor
   app.py (route)
   └─ render_template('doctor.html')
      ├─ doctor.html
      │  ├─ Charge style.css
      │  └─ Charge doctor.js
      └─ Retourne HTML rendu
```

### Étape 3: Upload & Traitement CSV
```
User upload CSV
   ↓
doctor.js → analyzeCsvViaAPI(file)
   ↓
fetch() POST /api/analyze
   ↓
app.py → route /api/analyze
   ↓
medical_api.py → analyze_endpoint(file)
   ↓
medical_api.py → analyze_csv(file_path)
   ├─ pd.read_csv(file_path)
   ├─ Validation 30 colonnes
   └─ Pour chaque ligne:
      ├─ predict_single(features)
      │  ├─ Charge modèles (*.joblib)
      │  ├─ Appel predict() + predict_proba()
      │  └─ Retourne {prediction, confidence, probabilities}
      └─ Accumule résultats
   ↓
Retourne JSON avec statistiques + predictions
   ↓
doctor.js → processAPIResults(data)
   ├─ Traite chaque prédiction
   ├─ Génère texte "Détails" via getDetailsFromPrediction()
   └─ displayResultsInUploadTab()
      ├─ Crée HTML tableau dynamiquement
      ├─ Applique styling (style.css)
      └─ Affiche dans le navigateur
```

### Étape 4: Saisie Manuelle (Alternative)
```
User remplit 30 champs
   ↓
doctor.js → predictManual()
   ├─ Récupère 30 valeurs des inputs
   └─ getPrediction(features)
      ↓
      fetch() POST /api/predict
         ↓
         app.py → route /api/predict
            ↓
            medical_api.py → predict_endpoint(data)
               ├─ Extrait features de JSON
               └─ predict_single(features)
         ↓
         Retourne JSON résultats
      ↓
      processAPIResults() + displayResultsInManualTab()
```

---

## 🔗 DÉPENDANCES CRITIQUES

### Pour le Frontend de fonctionner :
- ✅ `app.py` doit servir `/doctor` route
- ✅ `doctor.html` doit être accessible
- ✅ `doctor.js` doit être chargé dans le navigateur
- ✅ `style.css` doit être appliqué

### Pour les prédictions de fonctionner :
- ✅ `medical_api.py` doit être importé dans `app.py`
- ✅ 6 fichiers `.joblib` doivent exister dans `models/saved_models/`
- ✅ Chaque `.joblib` doit être un modèle sklearn entraîné
- ✅ `scaler.joblib` doit être un `StandardScaler` entraîné

### Pour les données de fonctionner :
- ✅ CSV doit avoir exactement 30 colonnes
- ✅ Colonnes doivent correspondre à FEATURE_NAMES (ordre important!)
- ✅ Valeurs doivent être numériques

---

## 💻 COMMANDES DÉMARRAGE

```bash
# 1. Environnement virtuel
cd c:\Users\ranni\breast_cancer_detection\breast_cancer_detection
python -m venv venv
venv\Scripts\activate

# 2. Installer dépendances
pip install -r requirements_web.txt

# 3. Lancer serveur
cd web_app
python app.py

# 4. Accéder à l'application
# Navigateur: http://localhost:5000/doctor

# 5. Uploader un CSV ou tester manuellement
# Fichier CSV doit avoir 30 colonnes numériques
```

---

## 🎯 QUE FAIRE SI...

| Problème | Fichier à vérifier | Solution |
|----------|-------------------|----------|
| "Modèle non trouvé" | `medical_api.py` | Vérifier chemin `MODELS_DIR` |
| "30 colonnes attendu" | `medical_api.py` | Vérifier `analyze_csv()` validation |
| "API /predict 404" | `app.py` | Vérifier route est mountée |
| Tableau vide | `doctor.js` | Vérifier `processAPIResults()` |
| Style cassé | `style.css` | Vérifier chemin CSS dans `doctor.html` |
| JavaScript erreur | `doctor.js` | Vérifier console navigateur |
| Modèles ne chargent pas | `models/saved_models/` | Vérifier fichiers `.joblib` existent |
| Les % de confiance bizarres | `medical_api.py` | Vérifier `predict_proba()` retour |
| "Tissu sain" toujours |  `doctor.js` | Vérifier `getDetailsFromPrediction()` logique |

---

## 📊 MATRICE FICHIERS x FONCTIONNALITÉS

| Fonctionnalité | Fichiers |
|---|---|
| **Upload CSV** | `doctor.html` + `doctor.js` + `app.py` + `medical_api.py` |
| **Saisie Manuelle** | `doctor.html` + `doctor.js` + `app.py` + `medical_api.py` |
| **Prédictions** | `medical_api.py` + `models/saved_models/*.joblib` |
| **Affichage Résultats** | `doctor.js` + `doctor.html` + `style.css` |
| **Génération "Détails"** | `doctor.js` (getDetailsFromPrediction) |
| **Calcul Confiance %** | `medical_api.py` (predict_proba) + `doctor.js` (formatting) |
| **Statistiques** | `medical_api.py` (analyze_csv) + `doctor.js` |
| **Authentification** | `auth.py` + `database.py` + `app.py` |
| **Chatbot** | `chatbot_engine.py` + `chatbot.html` + `chatbot.js` |
| **PDF Export** | `pdf_reports.py` + `doctor.js` |

---

## 🔐 FICHIERS SENSIBLES (Ne pas modifier sans backup)

```
⚠️  TRÈS IMPORTANTS:
   • models/saved_models/*.joblib  (Modèles entraînés)
   • data/processed/*.npy          (Données nettoyées)

⚠️  IMPORTANTS:
   • medical_api.py                (Logique prédictions)
   • app.py                        (Application Flask)
   • doctor.js                     (Frontend logique)
   
⚠️  MODÉRÉS:
   • doctor.html                   (Structure)
   • style.css                     (Styling)
   • data_preprocessing.py         (Nettoyage)
   • models.py                     (Définition modèles)
```

---

**Document généré le**: 12 Décembre 2025
**Dernière révision**: v1.0


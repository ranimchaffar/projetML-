# 📋 Fichiers Utilisés dans le Processus Complet

## Vue d'ensemble de l'architecture

```
┌────────────────────────────────────────────────────────────────┐
│                   FRONTEND (Client Web)                         │
│                    web_app/                                     │
└────────────────────────────────────────────────────────────────┘
                           ↓ HTTP/JSON
┌────────────────────────────────────────────────────────────────┐
│                   BACKEND (Serveur Flask)                       │
│                    web_app/app.py                               │
└────────────────────────────────────────────────────────────────┘
                           ↓
┌────────────────────────────────────────────────────────────────┐
│              LOGIQUE PRÉDICTION & DONNÉES                       │
│         src/ + web_app/                                         │
└────────────────────────────────────────────────────────────────┘
                           ↓
┌────────────────────────────────────────────────────────────────┐
│         MODÈLES ENTRAÎNÉS & CONFIGURATION                       │
│     models/saved_models/ + config/                             │
└────────────────────────────────────────────────────────────────┘
```

---

## 🎨 **FRONTEND (Interface Web)**

### **Templates HTML**
```
web_app/templates/
├── doctor.html           ← Dashboard médecin (interface principale)
├── patient.html          ← Interface patient
├── chatbot.html          ← Interface chatbot
├── index.html            ← Page d'accueil
└── stats.html            ← Statistiques
```

**Fichier clé : `web_app/templates/doctor.html`**
- Structure HTML du dashboard médecin
- Contient les onglets : Upload, Saisie Manuelle, Résultats, Comparaison
- Contient le formulaire pour les 30 features
- Définit la zone d'affichage des résultats

### **Fichiers CSS**
```
web_app/static/css/
└── style.css             ← Feuilles de style (UI du dashboard)
```
- Design du tableau de résultats
- Styling des barres de confiance (%)
- Mise en forme des badges (MALIN/BÉNIN)

### **Fichiers JavaScript**
```
web_app/static/js/
├── doctor.js             ← Logique frontend principal (CRÍTICO)
├── chatbot.js            ← Interaction chatbot
├── patient.js            ← Interface patient
└── app.js                ← Utilitaires généraux
```

**Fichier critique : `web_app/static/js/doctor.js`**
- **Fonctions principales** :
  - `analyzeCsvViaAPI(file)` → Upload CSV vers API
  - `getPrediction(features)` → Envoi features pour prédiction
  - `processAPIResults(apiResults)` → Traite réponse API
  - `getDetailsFromPrediction(pred)` → Génère texte "Détails"
  - `displayResultsInUploadTab()` → Affiche résultats dans onglet
  - `displayResultsInManualTab()` → Affiche résultats saisie manuelle

---

## 🔧 **BACKEND (Serveur Flask)**

### **Application Principale**
```
web_app/app.py           ← Application Flask (CRÍTICO)
```

**Responsabilités** :
- Initialisation Flask + CORS
- Configuration base de données
- Routes HTTP principales
- Montage des blueprints (medical_api, chatbot, auth, etc.)
- Gestion des erreurs

**Import clé** :
```python
from medical_api import medical_api, predict_endpoint, analyze_endpoint
```

### **API Médicale**
```
web_app/medical_api.py   ← Logique prédictions (CRÍTICO)
```

**Classe principale : `MedicalAPI`**
- `__init__()` → Charge tous les 6 modèles + scaler
- `load_models()` → Charge `.joblib` depuis `models/saved_models/`
- `load_scaler()` → Charge le StandardScaler
- `predict_single(features, model_name)` → Prédiction unique ou multi-modèles
- `predict_batch(data_list)` → Prédictions batch
- `analyze_csv(file_path)` → Traite fichier CSV

**Fonctions Flask** :
- `predict_endpoint(data)` → Route `/api/predict` (POST)
- `analyze_endpoint(file)` → Route `/api/analyze` (POST)
- `get_models_list()` → Retourne modèles disponibles

### **Modules Support Backend**
```
web_app/
├── database.py           ← SQLAlchemy, gestion BDD
├── auth.py               ← Authentification users
├── chatbot_engine.py     ← Logique chatbot
├── risk_assessment.py    ← Évaluation risques
├── recommendation_engine.py ← Recommandations médicales
├── patient_health_tracker.py ← Suivi patient
├── notifications.py      ← Notifications
├── pdf_reports.py        ← Génération PDF
└── diagnostic.py         ← Script diagnostic
```

---

## 📊 **LOGIQUE DE DONNÉES & MODÈLES**

### **Prétraitement Données**
```
src/data_preprocessing.py ← Nettoyage & normalisation (CRÍTICO)
```

**Classe : `DataPreprocessor`**
- `load_and_clean(filepath)` → Charge CSV + supprime ID
- `preprocess(df)` → Normalise avec StandardScaler
  - Sépare X/y
  - Split train/test (80/20)
  - Applique `StandardScaler()`

**Étapes** :
1. Chargement CSV (ex: `data/raw/wdbc.csv`)
2. Suppression colonne 'id'
3. Encodage diagnosis (B=0, M=1)
4. Normalisation features avec `StandardScaler()`
5. Split train/test stratifié

### **Définition Modèles ML**
```
src/models.py            ← Configuration 6 modèles (CRÍTICO)
```

**Classe : `BreastCancerModels`**
```python
# Les 6 modèles définis
self.models = {
    'linear_regression': SGDClassifier(loss='squared_error'),
    'mlp': MLPClassifier(hidden_layer_sizes=(500,500,500)),
    'nn_l1': KNeighborsClassifier(metric='manhattan'),
    'nn_l2': KNeighborsClassifier(metric='euclidean'),
    'softmax': SGDClassifier(loss='log_loss'),
    'svm': SVC(kernel='rbf', probability=True)
}
```

---

## 💾 **MODÈLES ENTRAÎNÉS (Joblib)**

```
models/saved_models/
├── linear_regression.joblib  ← Modèle 1 (SGDClassifier)
├── mlp.joblib                ← Modèle 2 (MLPClassifier)
├── nn_l1.joblib              ← Modèle 3 (KNN Manhattan)
├── nn_l2.joblib              ← Modèle 4 (KNN Euclidienne)
├── softmax.joblib            ← Modèle 5 (SGDClassifier log_loss)
├── svm.joblib                ← Modèle 6 (Support Vector Machine)
└── scaler.joblib             ← StandardScaler pour normalisation
```

**Chargement dans `medical_api.py`** :
```python
model_path = os.path.join(MODELS_DIR, f'{model_name}.joblib')
self.models[model_name] = joblib.load(model_path)
```

---

## ⚙️ **CONFIGURATION**

```
config/
└── hyperparameters.yaml  ← Hyperparamètres des modèles
```

**Contient** (exemple) :
```yaml
linear_regression:
  learning_rate: 0.001
  max_iter: 3000
  loss: 'squared_error'

mlp:
  hidden_layers: [500, 500, 500]
  learning_rate: 0.01
  max_iter: 3000

svm:
  kernel: 'rbf'
  C: 1.0
```

---

## 📈 **DONNÉES BRUTES**

```
data/
├── raw/
│   ├── cancer-risk-factors.csv    ← Facteurs de risque
│   └── data.csv                    ← Données brutes WDBC
│
└── processed/
    ├── train_data.csv              ← Données entraînement
    ├── test_data.csv               ← Données test
    ├── wdbc_cleaned.csv            ← CSV nettoyé
    │
    ├── X_train.npy                 ← Features entraînement (numpy)
    ├── X_test.npy                  ← Features test (numpy)
    ├── y_train.npy                 ← Labels entraînement (numpy)
    └── y_test.npy                  ← Labels test (numpy)
```

---

## 📝 **FICHIERS SCRIPTS**

```
Racine/
├── main.py               ← Script principal (entraînement)
├── test_simple.py        ← Tests simples
├── correction_cell.py    ← Correction cellules
│
└── web_app/
    ├── app.py            ← Serveur Flask (lancer avec python app.py)
    ├── start.py          ← Alternative démarrage
    └── test_app.py       ← Tests application
```

**Pour démarrer l'app** :
```bash
cd web_app
python app.py
# Accès : http://localhost:5000/doctor
```

---

## 📊 **FICHIERS RAPPORTS**

```
reports/
├── final_report.md                ← Rapport final
├── model_performance.csv          ← Performances modèles
├── results.csv                    ← Résultats
├── comparison_with_article.csv    ← Comparaison articles
│
└── figures/                       ← Graphiques (matplotlib)
    ├── confusion_matrices.png
    ├── roc_curves.png
    ├── accuracy_comparison.png
    └── ...
```

---

## 📓 **NOTEBOOKS JUPYTER**

```
notebooks/
├── 01_data_cleaning.ipynb          ← Nettoyage données
├── 02_simple_analysis.ipynb        ← Analyse simple
├── 02_simple_analysis_fixed.ipynb  ← Version corrigée
└── 02_results_analysis.ipynb       ← Analyse résultats
```

---

## 📖 **DOCUMENTATION**

```
documentation/
├── breastCancerproject.md  ← Description projet
└── objectifs.md            ← Objectifs du projet
```

---

## 🔄 **FLUX COMPLET : FICHIERS IMPLIQUÉS**

### **1️⃣ Utilisateur Upload CSV**
```
Frontend:
  doctor.html           ← Affiche zone upload
  doctor.js             ← Intercepte fichier
                           (analyzeCsvViaAPI)
        ↓
Backend:
  app.py                ← Route @app.route('/api/analyze', POST)
  medical_api.py        ← analyze_endpoint(file)
```

### **2️⃣ Traitement CSV**
```
medical_api.py:
  - analyze_csv(file_path)
  - Lit avec pandas
  - Valide 30 colonnes
  - Pour chaque ligne → predict_single(features)
```

### **3️⃣ Prédiction avec Modèles**
```
medical_api.py:
  - predict_single(features)
  - Charge modèles depuis joblib:
    ├── models/saved_models/mlp.joblib
    ├── models/saved_models/svm.joblib
    ├── models/saved_models/softmax.joblib
    ├── models/saved_models/linear_regression.joblib
    ├── models/saved_models/nn_l1.joblib
    ├── models/saved_models/nn_l2.joblib
    └── models/saved_models/scaler.joblib
  - Appel predict() + predict_proba() pour chaque modèle
  - Retourne : {prediction, confidence, probabilities}
```

### **4️⃣ Construction Réponse API**
```
medical_api.py:
  - Construit JSON :
    {
      "statistics": {...},
      "predictions": [
        {prediction, confidence, label, probabilities},
        ...
      ]
    }
  - Retourne au Frontend via Flask
```

### **5️⃣ Affichage Résultats**
```
Frontend:
  doctor.js:
    - processAPIResults(apiResults)
    - getDetailsFromPrediction(pred)  ← Génère texte descriptif
    - displayResultsInUploadTab()     ← Affiche tableau
  
  HTML (dynamique):
    - Crée rows <tr>
    - Badge "MALIN" / "BÉNIN"
    - Barre de confiance (%)
    - Texte détails
```

---

## 📦 **DÉPENDANCES PYTHON**

```
requirements.txt:
  - numpy>=1.24.0          ← Calculs numériques
  - pandas>=2.0.0          ← Manipulation CSV
  - scikit-learn>=1.3.0    ← Modèles ML + métriques
  - matplotlib>=3.7.0      ← Graphiques
  - seaborn>=0.13.0        ← Graphiques stats
  - jupyter>=1.0.0         ← Notebooks
  - pyyaml>=6.0            ← Fichiers YAML

requirements_web.txt:
  - flask                  ← Framework web
  - flask-cors             ← Cross-origin requests
  - flask-sqlalchemy       ← ORM
  - flask-login            ← Authentification
  - reportlab              ← Génération PDF
  - joblib                 ← Sérialisation modèles
  - (+ tous requirements.txt)
```

---

## 🎯 **RÉSUMÉ PAR CATÉGORIE**

### **Fichiers CRÍTICOS (ne pas modifier sans raison)**
- ✅ `web_app/app.py` - Application Flask
- ✅ `web_app/medical_api.py` - Logique prédictions
- ✅ `web_app/static/js/doctor.js` - Frontend interactif
- ✅ `src/data_preprocessing.py` - Prétraitement
- ✅ `src/models.py` - Définition modèles
- ✅ `models/saved_models/*.joblib` - Modèles entraînés

### **Fichiers de Configuration**
- ⚙️ `config/hyperparameters.yaml` - Hyperparamètres
- ⚙️ `requirements.txt` - Dépendances Python
- ⚙️ `requirements_web.txt` - Dépendances Flask

### **Fichiers de Données**
- 📊 `data/raw/*.csv` - Données brutes
- 📊 `data/processed/*.csv` - Données nettoyées
- 📊 `data/processed/*.npy` - Arrays numpy

### **Fichiers de Documentation**
- 📖 `README.md` - Guide d'utilisation
- 📖 `documentation/*.md` - Objectifs du projet
- 📖 `reports/*.md` - Résultats analyses

---

## 🚀 **DÉMARRAGE COMPLET**

```bash
# 1. Environnement virtuel
python -m venv venv
venv\Scripts\activate

# 2. Installer dépendances
pip install -r requirements_web.txt

# 3. Lancer serveur Flask
cd web_app
python app.py

# 4. Accès
http://localhost:5000/doctor
```

---

## 📊 **STRUCTURE FINALE**

```
breast_cancer_detection/
│
├── 📁 web_app/                 ← Application web Flask
│   ├── app.py                  ← Serveur principal
│   ├── medical_api.py          ← API prédictions
│   ├── templates/              ← Pages HTML
│   │   └── doctor.html
│   └── static/                 ← CSS + JavaScript
│       ├── css/style.css
│       └── js/doctor.js
│
├── 📁 src/                     ← Logique ML
│   ├── data_preprocessing.py   ← Nettoyage
│   └── models.py               ← Modèles
│
├── 📁 models/saved_models/    ← Modèles entraînés
│   ├── mlp.joblib
│   ├── svm.joblib
│   ├── softmax.joblib
│   ├── linear_regression.joblib
│   ├── nn_l1.joblib
│   ├── nn_l2.joblib
│   └── scaler.joblib
│
├── 📁 config/
│   └── hyperparameters.yaml    ← Config modèles
│
├── 📁 data/
│   ├── raw/                    ← Données brutes
│   └── processed/              ← Données nettoyées
│
├── 📁 reports/                 ← Résultats
│   └── figures/
│
├── 📁 notebooks/               ← Analyses
│   ├── 01_data_cleaning.ipynb
│   └── 02_results_analysis.ipynb
│
├── 📁 documentation/
│   ├── objectifs.md
│   └── breastCancerproject.md
│
├── requirements.txt            ← Dépendances
├── requirements_web.txt        ← Dépendances web
└── README.md                   ← Guide
```

---

## 📋 **CHECKLIST FICHIERS POUR MODIFICATION**

- [ ] Ajouter feature ? → `FEATURE_NAMES` dans `doctor.js` + `medical_api.py`
- [ ] Changer modèle ? → `src/models.py` + retrainer + sauver dans `models/saved_models/`
- [ ] Modifier UI résultats ? → `web_app/templates/doctor.html` + `doctor.js`
- [ ] Ajouter métrique ? → `src/models.py` + `reports/model_performance.csv`
- [ ] Changer hyperparamètres ? → `config/hyperparameters.yaml`

---

**Généré le**: 12 Décembre 2025
**Version**: 1.0


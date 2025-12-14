# 🔗 DIAGRAMME D'INTERACTIONS - Fichiers et Processus

## 📊 FLUX COMPLET EN DÉTAIL

```
╔════════════════════════════════════════════════════════════════════════════╗
║                         UTILISATEUR (MÉDECIN)                              ║
║                    http://localhost:5000/doctor                             ║
╚════════════════════════════════════════════════════════════════════════════╝
                                    ↓
┌────────────────────────────────────────────────────────────────────────────┐
│ 1️⃣  ÉTAPE 1: AFFICHAGE DU TABLEAU DE BORD                                  │
├────────────────────────────────────────────────────────────────────────────┤
│ Fichiers impliqués:                                                        │
│  • web_app/app.py                    ← Route GET /doctor                   │
│  • web_app/templates/doctor.html     ← Template HTML                       │
│  • web_app/static/css/style.css      ← Styling                             │
│  • web_app/static/js/doctor.js       ← Initialisation JavaScript           │
│                                                                              │
│ Flux:                                                                      │
│  Browser → GET /doctor → Flask route → render_template(doctor.html)       │
│            ↓                                                                │
│            Retourne HTML + CSS + JS                                        │
│            ↓                                                                │
│            Affiche interface (zone upload + formulaire 30 features)       │
└────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌────────────────────────────────────────────────────────────────────────────┐
│ 2️⃣  ÉTAPE 2: UTILISATEUR UPLOAD UN CSV                                     │
├────────────────────────────────────────────────────────────────────────────┤
│ Fichiers impliqués:                                                        │
│  • web_app/templates/doctor.html     ← Zone d'upload                       │
│  • web_app/static/js/doctor.js       ← Event listener + FormData            │
│  • CSV de l'utilisateur              ← Données (30 colonnes)               │
│                                                                              │
│ Flux JavaScript:                                                           │
│  1. Utilisateur drop/select fichier CSV                                    │
│  2. doctor.js événement "change" ou "drop"                                │
│  3. analyzeCsvViaAPI(file):                                               │
│     - Crée FormData avec le fichier                                        │
│     - fetch() POST vers /api/analyze                                       │
│     - Headers: Content-Type: multipart/form-data                           │
└────────────────────────────────────────────────────────────────────────────┘
                                    ↓
                    📤 Envoi HTTP POST /api/analyze
                                    ↓
┌────────────────────────────────────────────────────────────────────────────┐
│ 3️⃣  ÉTAPE 3: RÉCEPTION & TRAITEMENT CSV (BACKEND)                          │
├────────────────────────────────────────────────────────────────────────────┤
│ Fichiers impliqués:                                                        │
│  • web_app/app.py                   ← Route @app.route('/api/analyze', POST)
│  • web_app/medical_api.py           ← analyze_endpoint()                   │
│                                                                              │
│ Flux Flask:                                                                │
│  1. @app.route('/api/analyze', methods=['POST'])                          │
│  2. Reçoit file dans request.files['file']                               │
│  3. Sauvegarde temp: temp_upload.csv                                       │
│  4. Appel medical_api.analyze_csv(temp_path)                              │
└────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌────────────────────────────────────────────────────────────────────────────┐
│ 4️⃣  ÉTAPE 4: ANALYSE LIGNE PAR LIGNE                                        │
├────────────────────────────────────────────────────────────────────────────┤
│ Fichiers impliqués:                                                        │
│  • web_app/medical_api.py           ← Classe MedicalAPI                    │
│                                                                              │
│ Code Python:                                                               │
│  def analyze_csv(self, file_path):                                        │
│      df = pd.read_csv(file_path)                                          │
│      for idx, row in df.iterrows():                                       │
│          features = row.values  # [f1, f2, ..., f30]                     │
│          pred_result = self.predict_single(features)                      │
│          predictions.append(pred_result)                                  │
│                                                                              │
│ ⚠️  Important:                                                             │
│  - Chaque ligne doit avoir EXACTEMENT 30 colonnes                         │
│  - Les colonnes doivent correspondre à FEATURE_NAMES                     │
│  - Pas de validation supplémentaire sur les valeurs (à implémenter!)      │
└────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌────────────────────────────────────────────────────────────────────────────┐
│ 5️⃣  ÉTAPE 5: PRÉDICTION AVEC LES 6 MODÈLES                                 │
├────────────────────────────────────────────────────────────────────────────┤
│ Fichiers impliqués:                                                        │
│  • web_app/medical_api.py           ← predict_single(features)            │
│  • models/saved_models/             ← 6 fichiers .joblib                  │
│                                                                              │
│ Modèles chargés au démarrage:                                             │
│  self.models = {                                                           │
│      'linear_regression': joblib.load('...linear_regression.joblib'),    │
│      'mlp': joblib.load('...mlp.joblib'),                                │
│      'nn_l1': joblib.load('...nn_l1.joblib'),                            │
│      'nn_l2': joblib.load('...nn_l2.joblib'),                            │
│      'softmax': joblib.load('...softmax.joblib'),                        │
│      'svm': joblib.load('...svm.joblib')                                 │
│  }                                                                          │
│                                                                              │
│ Pour chaque modèle:                                                        │
│  pred = model.predict(features_scaled)[0]      # 0 ou 1                   │
│  proba = model.predict_proba(features_scaled)[0] # [P(0), P(1)]           │
│  confidence = proba.max()                      # 0.87, 0.95, etc.         │
└────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌────────────────────────────────────────────────────────────────────────────┐
│ 6️⃣  ÉTAPE 6: CONSTRUCTION RÉSPONSE API                                      │
├────────────────────────────────────────────────────────────────────────────┤
│ Fichiers impliqués:                                                        │
│  • web_app/medical_api.py           ← Construit JSON response             │
│                                                                              │
│ Réponse JSON retournée:                                                    │
│  {                                                                          │
│    "statistics": {                                                         │
│      "total_samples": 5,            # Nombre total de lignes              │
│      "benin_count": 2,              # Combien BÉNIN                       │
│      "malin_count": 3,              # Combien MALIN                       │
│      "error_count": 0                # Erreurs                             │
│    },                                                                       │
│    "predictions": [                 # Array de résultats                  │
│      {                                                                      │
│        "prediction": 1,             # 0=Bénin, 1=Malin                   │
│        "confidence": 0.95,          # Confiance (0-1)                     │
│        "label": "Malin",            # Texte du label                      │
│        "probabilities": {                                                  │
│          "benin": 0.05,                                                    │
│          "malin": 0.95                                                     │
│        },                                                                   │
│        "row_index": 0                # Index de la ligne                   │
│      },                                                                     │
│      ...                                                                    │
│    ]                                                                        │
│  }                                                                          │
└────────────────────────────────────────────────────────────────────────────┘
                                    ↓
                        📥 Envoi JSON au Frontend
                                    ↓
┌────────────────────────────────────────────────────────────────────────────┐
│ 7️⃣  ÉTAPE 7: TRAITEMENT RÉSULTATS (FRONTEND)                               │
├────────────────────────────────────────────────────────────────────────────┤
│ Fichiers impliqués:                                                        │
│  • web_app/static/js/doctor.js     ← processAPIResults()                  │
│                                                                              │
│ JavaScript traitement:                                                     │
│  function processAPIResults(apiResults) {                                 │
│      apiResults.predictions.forEach((pred, index) => {                   │
│          currentResults.push({                                            │
│              id: index + 1,                                                │
│              result: pred.prediction === 1 ? "Malin" : "Bénin",          │
│              details: getDetailsFromPrediction(pred),                     │
│              confidence: `${Math.round(pred.confidence * 100)}%`          │
│          });                                                               │
│      });                                                                    │
│      displayResultsInUploadTab();  # Affiche le tableau                  │
│  }                                                                          │
│                                                                              │
│ Logique de génération des "Détails":                                      │
│  getDetailsFromPrediction(pred):                                          │
│    Si MALIN:                                                              │
│      95%+ → "Tumeur agressive détectée"                                  │
│      90%+ → "Cellules suspectes - Confirmation recommandée"              │
│      85%+ → "Anomalies détectées - Suivi nécessaire"                     │
│      ...                                                                    │
│    Si BÉNIN:                                                              │
│      95%+ → "Tissu sain - Aucune anomalie détectée"                      │
│      90%+ → "Probablement bénin - Suivi de routine"                      │
│      ...                                                                    │
└────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌────────────────────────────────────────────────────────────────────────────┐
│ 8️⃣  ÉTAPE 8: AFFICHAGE RÉSULTATS (HTML dynamique)                          │
├────────────────────────────────────────────────────────────────────────────┤
│ Fichiers impliqués:                                                        │
│  • web_app/static/js/doctor.js     ← displayResultsInUploadTab()         │
│  • web_app/templates/doctor.html   ← Structure tableau                    │
│  • web_app/static/css/style.css    ← Styling                              │
│                                                                              │
│ HTML généré dynamiquement:                                                │
│  <table class="results-table">                                             │
│    <tr>                                                                     │
│      <td>#</td>        ← 1, 2, 3...                                       │
│      <td>MALIN</td>    ← Badge rouge/rose                                  │
│      <td>Détails</td>  ← "Tumeur agressive détectée"                      │
│      <td>█████ 95%</td>← Barre confiance                                  │
│    </tr>                                                                    │
│    ...                                                                      │
│  </table>                                                                   │
│                                                                              │
│ CSS applique:                                                              │
│  • Couleur rouge pour "MALIN"                                              │
│  • Couleur verte pour "BÉNIN"                                              │
│  • Largeur barre = confiance (100% = 100% = 100% large)                   │
│  • Font-awesome icons                                                      │
└────────────────────────────────────────────────────────────────────────────┘
                                    ↓
                        ✅ Affichage sur navigateur
```

---

## 🔄 CAS D'UTILISATION ALTERNATIF: SAISIE MANUELLE

```
┌─────────────────────────────────────────────────────┐
│ Utilisateur remplit les 30 champs manuellement      │
│ (formulaire dans onglet "Saisie Manuelle")          │
└──────────────────┬──────────────────────────────────┘
                   ↓
          doctor.js:predictManual()
                   ↓
        Récupère 30 valeurs des inputs
                   ↓
        getPrediction(features_array)
                   ↓
      Envoi POST /api/predict {features: [...]}
                   ↓
    medical_api.py:predict_endpoint()
                   ↓
    medical_api.predict_single(features, model='all')
                   ↓
            Retour JSON résultats
                   ↓
    processAPIResults() + displayResultsInManualTab()
                   ↓
            Affichage tableau
```

---

## 📂 ARBORESCENCE FICHIERS DÉTAILLÉE

```
C:\Users\ranni\breast_cancer_detection\breast_cancer_detection\
│
├── 📄 FICHIERS_PROCESSUS.md              ← Ce fichier
├── 📄 INTERACTIONS_DIAGRAMME.md          ← Diagramme interactions
├── 📄 README.md                           ← Documentation
├── 📄 requirements.txt                    ← Dépendances ML
├── 📄 requirements_web.txt                ← Dépendances Flask
│
├── 🎨 web_app/                           ← APPLICATION WEB
│   ├── app.py                            ← ⭐ SERVEUR FLASK PRINCIPAL
│   ├── medical_api.py                    ← ⭐ API PRÉDICTIONS
│   ├── database.py                       ← Gestion BDD
│   ├── auth.py                           ← Authentification
│   ├── chatbot_engine.py                 ← Chatbot
│   ├── risk_assessment.py                ← Évaluation risque
│   ├── recommendation_engine.py          ← Recommandations
│   ├── patient_health_tracker.py         ← Suivi patient
│   ├── notifications.py                  ← Notifications
│   ├── pdf_reports.py                    ← Export PDF
│   ├── diagnostic.py                     ← Script diagnostic
│   ├── start.py                          ← Démarrage alternatif
│   ├── test_app.py                       ← Tests
│   │
│   ├── 🎨 templates/                     ← PAGES HTML
│   │   ├── doctor.html                   ← ⭐ Dashboard médecin
│   │   ├── patient.html                  ← Interface patient
│   │   ├── chatbot.html                  ← Chatbot
│   │   ├── index.html                    ← Accueil
│   │   └── stats.html                    ← Statistiques
│   │
│   └── 🎨 static/                        ← ASSETS STATIQUES
│       ├── css/
│       │   └── style.css                 ← ⭐ Styling UI
│       ├── js/
│       │   ├── doctor.js                 ← ⭐ Frontend principal
│       │   ├── chatbot.js                ← Chatbot JS
│       │   ├── patient.js                ← Patient JS
│       │   └── app.js                    ← Utilitaires
│       ├── images/
│       │   └── ...
│       └── uploads/
│           └── (fichiers uploadés)
│
├── 🧠 src/                               ← LOGIQUE ML
│   ├── __init__.py
│   ├── data_preprocessing.py             ← ⭐ Nettoyage données
│   ├── models.py                         ← ⭐ Définition modèles
│   └── __pycache__/
│       └── (cache Python)
│
├── 💾 models/                            ← MODÈLES ENTRAÎNÉS
│   └── saved_models/
│       ├── linear_regression.joblib      ← Modèle 1
│       ├── mlp.joblib                    ← Modèle 2
│       ├── nn_l1.joblib                  ← Modèle 3
│       ├── nn_l2.joblib                  ← Modèle 4
│       ├── softmax.joblib                ← Modèle 5
│       ├── svm.joblib                    ← Modèle 6
│       └── scaler.joblib                 ← StandardScaler
│
├── ⚙️ config/                            ← CONFIGURATION
│   └── hyperparameters.yaml              ← Hyperparamètres
│
├── 📊 data/                              ← DONNÉES
│   ├── raw/
│   │   ├── data.csv                      ← Données brutes WDBC
│   │   └── cancer-risk-factors.csv       ← Facteurs risque
│   │
│   └── processed/
│       ├── wdbc_cleaned.csv              ← CSV nettoyé
│       ├── train_data.csv                ← Train split
│       ├── test_data.csv                 ← Test split
│       ├── X_train.npy                   ← Features train (numpy)
│       ├── X_test.npy                    ← Features test (numpy)
│       ├── y_train.npy                   ← Labels train (numpy)
│       └── y_test.npy                    ← Labels test (numpy)
│
├── 📈 reports/                          ← RÉSULTATS & RAPPORTS
│   ├── final_report.md                  ← Rapport final
│   ├── model_performance.csv            ← Métriques modèles
│   ├── results.csv                      ← Résultats bruts
│   ├── comparison_with_article.csv      ← Comparaison
│   └── figures/                         ← Graphiques
│       ├── confusion_matrices.png
│       ├── roc_curves.png
│       ├── accuracy_comparison.png
│       └── ...
│
├── 📚 notebooks/                         ← JUPYTER NOTEBOOKS
│   ├── 01_data_cleaning.ipynb           ← Nettoyage données
│   ├── 02_simple_analysis.ipynb         ← Analyse
│   ├── 02_simple_analysis_fixed.ipynb   ← Analyse (corrigée)
│   └── 02_results_analysis.ipynb        ← Analyse résultats
│
├── 📖 documentation/                     ← DOCUMENTATION
│   ├── breastCancerproject.md           ← Description projet
│   └── objectifs.md                     ← Objectifs
│
├── 📄 main.py                            ← Script principal (ML)
├── 📄 test_simple.py                     ← Tests unitaires
├── 📄 correction_cell.py                 ← Correction données
│
└── 🗂️ venv_old/                         ← Ancien venv (à ignorer)
    └── Lib/site-packages/
        └── (dépendances)
```

---

## 🔗 DÉPENDANCES ENTRE FICHIERS

```
START: Browser
  ↓
  ├─→ web_app/app.py
  │     ├─→ web_app/medical_api.py
  │     │     ├─→ models/saved_models/*.joblib (charge modèles)
  │     │     └─→ pandas (lecture CSV)
  │     ├─→ web_app/templates/doctor.html
  │     │     ├─→ web_app/static/css/style.css
  │     │     └─→ web_app/static/js/doctor.js
  │     │           ├─→ API /predict ou /analyze
  │     │           └─→ JSON response processing
  │     └─→ Autres blueprints (auth, chatbot, etc.)
  │
  └─→ web_app/static/js/doctor.js
        ├─→ fetch() → /api/predict ou /api/analyze
        ├─→ processAPIResults()
        └─→ displayResults()

Initialisation Backend (au démarrage):
  app.py
  ├→ medical_api.py.__init__()
  │   ├→ MedicalAPI.load_models()
  │   │   ├→ models/saved_models/mlp.joblib
  │   │   ├→ models/saved_models/svm.joblib
  │   │   ├→ models/saved_models/softmax.joblib
  │   │   ├→ models/saved_models/linear_regression.joblib
  │   │   ├→ models/saved_models/nn_l1.joblib
  │   │   └→ models/saved_models/nn_l2.joblib
  │   └→ MedicalAPI.load_scaler()
  │       └→ models/saved_models/scaler.joblib
  │
  └─→ config/hyperparameters.yaml (lecture optionnelle)
```

---

## ⚡ POINTS CLÉS À RETENIR

| Composant | Fichier | Rôle |
|-----------|---------|------|
| **Frontend** | `doctor.js` | Intercepte upload, envoi API, affichage résultats |
| **Backend** | `app.py` | Routes Flask, mount blueprints |
| **API** | `medical_api.py` | Charge modèles, prédictions, formats JSON |
| **Modèles ML** | `*.joblib` | Prédictions actuelles (préentraînés) |
| **HTML/CSS** | `doctor.html` / `style.css` | Structure & design |
| **Config** | `hyperparameters.yaml` | Paramètres (pas encore utilisés à l'exécution) |
| **Données** | `data/processed/` | Données nettoyées pour test |

---

## 🎯 WHAT IF: Modification Future

| Besoin | Fichiers à modifier |
|--------|---------------------|
| Ajouter une 31ème feature | `doctor.js` (FEATURE_NAMES), `medical_api.py` (FEATURE_NAMES) |
| Changer modèle | Retrainer en Python → sauver joblib |
| Modifier UI tableau résultats | `doctor.html` + `doctor.js` (processAPIResults) + `style.css` |
| Améliorer logique "Détails" | `doctor.js` (getDetailsFromPrediction) |
| Sauvegarder résultats en BDD | `web_app/database.py` + `app.py` (ajouter route) |
| Exporter PDF | `web_app/pdf_reports.py` |

---

**Généré le**: 12 Décembre 2025
**Version**: 1.0 - Diagrammes Interactifs


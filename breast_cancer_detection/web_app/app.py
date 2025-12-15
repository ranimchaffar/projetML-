"""
Application Flask - Détection Cancer du Sein
VERSION FINALE - ZÉRO fichier temporaire
"""

import sys
import io
import os
import pickle
import pandas as pd
import numpy as np
import traceback

# UTF-8 Windows
if sys.platform == 'win32':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS

# Chemins
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, current_dir)

# Import API
from medical_api import medical_api

# ============================================================================
# CLASSE RISK PREVENTION PREDICTOR (AJOUTÉE)
# ============================================================================

class RiskPreventionPredictor:
    def __init__(self, model_path='models/risk_gradient_boosting.pkl'):
        """Charge le modèle de risque entraîné"""
        self.model_path = model_path
        self.model = None
        self.scaler = None
        self.label_encoders = {}
        self.feature_columns = []
        self.categorical_cols = []
        self.numerical_cols = []
        
        if os.path.exists(model_path):
            self.load_model()
        else:
            print(f"⚠️  Modèle de risque non trouvé: {model_path}")
            print("   Exécutez d'abord: python risk_model_trainer.py")
    
    def load_model(self):
        """Charge le modèle depuis le fichier pickle"""
        try:
            with open(self.model_path, 'rb') as f:
                model_data = pickle.load(f)
            
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.label_encoders = model_data.get('label_encoders', {})
            self.feature_columns = model_data.get('feature_columns', [])
            self.categorical_cols = model_data.get('categorical_cols', [])
            self.numerical_cols = model_data.get('numerical_cols', [])
            
            print(f"[OK] Modèle de risque chargé depuis {self.model_path}")
            print(f"[INFO] Features: {len(self.feature_columns)}")
            
        except Exception as e:
            print(f"❌ Erreur lors du chargement du modèle: {e}")
            self.model = None
    
    def calculate_prevention_score(self, patient_data):
        """Calcule le score de prévention (alias pour predict)"""
        return self.predict_risk(patient_data)
    
    def predict_risk(self, patient_data):
        """Prédit le niveau de risque pour un patient"""
        if self.model is None:
            return {"success": False, "error": "Modèle non chargé", "risk_level": "Unknown"}
        
        try:
            # Convertir les valeurs entrantes en format numérique
            processed_data = {}
            
            # Mapping des valeurs catégorielles
            value_mapping = {
                'none': 0, 'no': 0, 'never': 0, 'low': 0, 'sedentary': 0,
                'second': 2, 'distant': 1, 'occasional': 1, 'light': 1,
                'first': 3, 'weekly': 2, 'moderate': 2, 'medium': 1,
                'multiple': 4, 'daily': 3, 'high': 2, 'very_high': 3,
                'former': 1, 'current': 2, 'past': 1, 'yes': 1
            }
            
            # Traiter chaque champ
            for key, value in patient_data.items():
                if isinstance(value, str):
                    # Convertir les chaînes en minuscules et mapper
                    value_lower = value.lower()
                    if value_lower in value_mapping:
                        processed_data[key] = value_mapping[value_lower]
                    else:
                        # Essayer de convertir en numérique
                        try:
                            processed_data[key] = float(value)
                        except:
                            processed_data[key] = 0
                else:
                    # Déjà numérique
                    processed_data[key] = float(value)
            
            # Créer un DataFrame avec les données du patient
            df_input = pd.DataFrame([processed_data])
            
            # S'assurer que toutes les features sont présentes
            for feat in self.feature_columns:
                if feat not in df_input.columns:
                    # Valeurs par défaut intelligentes
                    if 'age' in feat:
                        df_input[feat] = 45
                    elif 'bmi' in feat:
                        df_input[feat] = 25
                    elif feat in self.categorical_cols:
                        df_input[feat] = 0
                    else:
                        df_input[feat] = 0
            
            df_input = df_input[self.feature_columns]
            
            # Conversion des types
            for col in df_input.columns:
                df_input[col] = pd.to_numeric(df_input[col], errors='coerce').fillna(0)
            
            # Normalisation
            X_scaled = self.scaler.transform(df_input)
            
            # Prédiction
            prediction = self.model.predict(X_scaled)[0]
            probabilities = self.model.predict_proba(X_scaled)[0]
            
            # Décodage
            if 'risk_level' in self.label_encoders:
                le = self.label_encoders['risk_level']
                risk_level = le.inverse_transform([prediction])[0]
            else:
                # Mapping manuel si pas d'encodeur
                risk_mapping = {0: 'Low', 1: 'Medium', 2: 'High'}
                risk_level = risk_mapping.get(prediction, f"Level_{prediction}")
            
            # Interprétation
            risk_interpretation = {
                'Low': '✅ Risque faible - Continuez vos bonnes habitudes de vie',
                'Medium': '⚠️ Risque modéré - Améliorations possibles recommandées',
                'High': '🚨 Risque élevé - Consultation médicale recommandée'
            }
            
            # Recommendations personnalisées
            recommendations = self.get_recommendations(risk_level, processed_data)
            
            # Score numérique (0-100)
            confidence = float(max(probabilities))
            risk_score = int(confidence * 100)
            
            # Niveau de risque basé sur le score
            if risk_score < 30:
                risk_category = 'Très faible'
            elif risk_score < 50:
                risk_category = 'Faible'
            elif risk_score < 70:
                risk_category = 'Modéré'
            elif risk_score < 85:
                risk_category = 'Élevé'
            else:
                risk_category = 'Très élevé'
            
            return {
                'success': True,
                'risk_level': risk_level,
                'risk_category': risk_category,
                'risk_score': risk_score,
                'confidence': confidence,
                'probabilities': {f"Class_{i}": float(prob) for i, prob in enumerate(probabilities)},
                'interpretation': risk_interpretation.get(risk_level, 'N/A'),
                'recommendations': recommendations,
                'factors_analyzed': list(patient_data.keys())
            }
            
        except Exception as e:
            print(f"❌ Erreur lors de la prédiction: {e}")
            traceback.print_exc()
            return {"success": False, "error": str(e), "risk_level": "Error"}
    
    def get_recommendations(self, risk_level, patient_data):
        """Génère des recommandations personnalisées"""
        recommendations = []
        
        # Recommandations basées sur le niveau de risque
        if risk_level == 'High':
            recommendations.append("🏥 **Consultez un médecin** pour un dépistage personnalisé")
            recommendations.append("📋 **Examen clinique** des seins recommandé")
        elif risk_level == 'Medium':
            recommendations.append("👩‍⚕️ **Parlez-en à votre médecin** lors de votre prochaine visite")
            recommendations.append("🔍 **Auto-examen** mensuel recommandé")
        
        # Recommandations basées sur les facteurs de risque
        if patient_data.get('age', 0) > 50:
            recommendations.append("🎗️ **Mammographie** annuelle recommandée après 50 ans")
        
        if patient_data.get('bmi', 25) > 30:
            recommendations.append("⚖️ **Perte de poids** - Objectif IMC < 30")
            recommendations.append("🏃‍♀️ **Activité physique** - 30 minutes par jour, 5 jours/semaine")
        
        if patient_data.get('smoking', 0) > 0:
            recommendations.append("🚭 **Arrêt du tabac** - Consultez un tabacologue")
        
        if patient_data.get('alcohol_use', 0) > 1:
            recommendations.append("🍷 **Réduction alcool** - Maximum 1 verre/jour")
        
        if patient_data.get('physical_activity', 0) < 2:
            recommendations.append("🏋️‍♀️ **Augmentez l'activité** - Marche, natation, vélo")
        
        if patient_data.get('family_history', 0) >= 3:
            recommendations.append("🧬 **Consultation génétique** possible selon antécédents")
        
        # Recommandations générales
        recommendations.append("🥦 **Alimentation équilibrée** - Fruits, légumes, fibres")
        recommendations.append("😴 **Sommeil de qualité** - 7-8 heures par nuit")
        recommendations.append("🧘‍♀️ **Gestion du stress** - Méditation, yoga, relaxation")
        
        return recommendations

# ============================================================================
# INITIALISATION FLASK
# ============================================================================

app = Flask(__name__)
CORS(app)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', os.urandom(24).hex())

# Initialiser le prédicteur de risque
risk_predictor = RiskPreventionPredictor()

# ============================================================================
# ROUTES HTML
# ============================================================================

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/doctor')
def doctor():
    return render_template('doctor.html')

@app.route('/patient')
def patient():
    return render_template('patient.html')

@app.route('/chatbot')
def chatbot():
    return render_template('chatbot.html')

@app.route('/stats')
def stats():
    return render_template('stats.html')

# ============================================================================
# API STATUS (MODIFIÉE)
# ============================================================================

@app.route('/api/status', methods=['GET'])
def api_status():
    """Statut de l'API"""
    try:
        # Version simplifiée du statut
        status = {
            'status': 'ready' if medical_api.model is not None else 'error',
            'model_loaded': medical_api.model is not None,
            'scaler_loaded': medical_api.scaler is not None,
            'model_name': getattr(medical_api, 'model_name', 'Unknown'),
            'best_model_name': getattr(medical_api, 'best_model_name', 'Unknown'),
            'risk_model_loaded': risk_predictor.model is not None  # AJOUTÉ
        }
        
        return jsonify(status)
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500

@app.route('/api/models')
def api_models():
    models_dir = os.path.join(parent_dir, 'models', 'saved_models')
    models = []
    if os.path.exists(models_dir):
        for f in os.listdir(models_dir):
            if f.endswith('.joblib'):
                models.append({'name': f, 'loaded': 'logistic' in f or 'softmax' in f})
    
    # Ajouter le modèle de risque (AJOUTÉ)
    if os.path.exists('models/risk_gradient_boosting.pkl'):
        models.append({'name': 'risk_gradient_boosting.pkl', 'loaded': True, 'type': 'risk'})
    
    return jsonify({'models': models})

# ============================================================================
# API PREDICT
# ============================================================================

@app.route('/api/predict', methods=['POST'])
def api_predict():
    try:
        data = request.get_json()
        if not data or 'features' not in data:
            return jsonify({'error': 'features manquant'}), 400
        
        features = data['features']
        if len(features) != 30:
            return jsonify({'error': f'30 features requis, {len(features)} fournis'}), 400
        
        result = medical_api.predict(features)
        return jsonify(result), 200
        
    except Exception as e:
        print(f"❌ {e}")
        return jsonify({'error': str(e)}), 500

# ============================================================================
# CSV ANALYSIS - 100% MÉMOIRE (RÉSOUT WINERROR 32)
# ============================================================================

@app.route('/api/analyze', methods=['POST'])
@app.route('/api/predict-csv', methods=['POST'])
@app.route('/api/analyze-best', methods=['POST'])
def api_analyze():
    """
    ✅ PAS DE file.save()
    ✅ PAS DE temp_path
    ✅ PAS DE os.remove()
    ✅ TOUT EN MÉMOIRE
    """
    try:
        print("\n[INFO] Analyse CSV")
        
        # Vérif
        if 'file' not in request.files:
            return jsonify({'error': 'Fichier manquant'}), 400
        
        file = request.files['file']
        if not file.filename or not file.filename.endswith('.csv'):
            return jsonify({'error': 'CSV requis'}), 400
        
        print(f"📤 {file.filename}")
        
        # ✅✅✅ LECTURE MÉMOIRE ✅✅✅
        content = file.read()
        
        try:
            text = content.decode('utf-8')
        except UnicodeDecodeError:
            text = content.decode('latin-1')
        
        buffer = io.StringIO(text)
        df = pd.read_csv(buffer)
        
        print(f"✅ {len(df)} lignes, {len(df.columns)} colonnes")
        
        # Vérif colonnes
        if len(df.columns) < 30:
            return jsonify({
                'error': f'{len(df.columns)} colonnes, 30 requises',
                'columns': list(df.columns)
            }), 400
        
        # 30 premières
        features_df = df.iloc[:, :30]
        
        # Prédictions
        predictions = []
        
        for idx, row in features_df.iterrows():
            try:
                features = row.values.tolist()
                result = medical_api.predict(features)
                
                if 'error' in result:
                    predictions.append({
                        'case_id': f'Case_{idx + 1}',
                        'row_index': int(idx),
                        'error': result['error']
                    })
                    continue
                
                label = result['label']
                conf = result['confidence']
                
                # Risque
                if label == 'Malin':
                    if conf > 0.95:
                        risk, msg = 'critical', '⚠️ AGRESSIVE - Urgent'
                    elif conf > 0.85:
                        risk, msg = 'high', '🔴 MALIGNITÉ - Biopsie'
                    else:
                        risk, msg = 'medium', '🟠 SUSPICION - Examens'
                else:
                    if conf > 0.95:
                        risk, msg = 'low', '🟢 BÉNIN - Contrôle'
                    elif conf > 0.85:
                        risk, msg = 'low', '🟡 ATYPIES - 6 mois'
                    else:
                        risk, msg = 'medium', '🟡 INCERTAIN - Réanalyse'
                
                predictions.append({
                    'case_id': f'Case_{idx + 1}',
                    'row_index': int(idx),
                    'prediction': result['prediction'],
                    'label': label,
                    'confidence': round(conf * 100, 2),
                    'risk_level': risk,
                    'message': msg,
                    'model_used': result.get('model_used', 'Unknown'),
                    'features': {
                        'radius_mean': float(row.iloc[0]),
                        'texture_mean': float(row.iloc[1]),
                        'perimeter_mean': float(row.iloc[2]),
                        'area_mean': float(row.iloc[3]),
                        'smoothness_mean': float(row.iloc[4])
                    }
                })
                
                if idx < 5 or idx % 100 == 0:
                    print(f"   {idx}: {label}")
                
            except Exception as e:
                predictions.append({
                    'case_id': f'Case_{idx + 1}',
                    'row_index': int(idx),
                    'error': str(e)
                })
        
        # Stats
        valid = [p for p in predictions if 'error' not in p]
        benign = sum(1 for p in valid if p['prediction'] == 0)
        malignant = sum(1 for p in valid if p['prediction'] == 1)
        
        valid_count = len(valid)
        stats = {
            'total_samples': len(predictions),
            'benign_count': benign,
            'malignant_count': malignant,
            'benign_percentage': round(benign / valid_count * 100, 2) if valid_count > 0 else 0,
            'malignant_percentage': round(malignant / valid_count * 100, 2) if valid_count > 0 else 0,
            'average_confidence': round(np.mean([p['confidence'] for p in valid]), 2) if valid_count > 0 else 0,
            'error_count': len(predictions) - valid_count
        }
        
        print(f"✅ Terminé: {len(valid)} OK\n")
        
        return jsonify({
            'success': True,
            'predictions': predictions,
            'statistics': stats,
            'model_used': result.get('model_used', 'Unknown') if valid else 'Unknown',
            'model_accuracy': 98.83
        }), 200
        
    except Exception as e:
        print(f"❌ {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

# ============================================================================
# API CHATBOT
# ============================================================================

# Import chatbot
try:
    from chatbot_engine import chatbot
    CHATBOT_AVAILABLE = True
except ImportError:
    CHATBOT_AVAILABLE = False
    chatbot = None

@app.route('/api/chat', methods=['POST'])
def api_chat():
    """API du chatbot médical"""
    try:
        if not CHATBOT_AVAILABLE:
            return jsonify({'error': 'Chatbot non disponible'}), 500
        
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({'error': 'Message manquant'}), 400
        
        user_message = data['message'].strip()
        if not user_message:
            return jsonify({'error': 'Message vide'}), 400
        
        # Obtenir la réponse du chatbot
        response = chatbot.get_response(user_message)
        
        return jsonify({
            'success': True,
            'response': response['response'],
            'intent': response.get('intent', 'unknown'),
            'confidence': response.get('confidence', 0),
            'suggestions': response.get('suggestions', []),
            'timestamp': response.get('timestamp')
        }), 200
        
    except Exception as e:
        print(f"❌ Chatbot error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat/analyze', methods=['POST'])
def api_chat_analyze():
    """Analyser un résultat de prédiction via le chatbot"""
    try:
        if not CHATBOT_AVAILABLE:
            return jsonify({'error': 'Chatbot non disponible'}), 500
        
        data = request.get_json()
        if not data or 'prediction' not in data:
            return jsonify({'error': 'Données de prédiction manquantes'}), 400
        
        # Analyser le résultat
        analysis = chatbot.analyze_prediction_result(data['prediction'])
        
        return jsonify({
            'success': True,
            'analysis': analysis
        }), 200
        
    except Exception as e:
        print(f"❌ Chat analyze error: {e}")
        return jsonify({'error': str(e)}), 500

# ============================================================================
# API PRÉVENTION - FACTEURS DE RISQUE (AJOUTÉE)
# ============================================================================

@app.route('/api/prevention/calculate', methods=['POST'])
def api_prevention_calculate():
    """Calcule le score de prévention"""
    try:
        data = request.get_json()
        print(f"📊 Calcul prévention: {data}")
        
        # Validation basique
        required = ['age', 'bmi']
        for field in required:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Champ requis manquant: {field}'
                }), 400
        
        # Calcul avec le prédicteur
        result = risk_predictor.calculate_prevention_score(data)
        
        return jsonify(result), 200
        
    except Exception as e:
        print(f"❌ Erreur prévention: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/prevention/form-fields', methods=['GET'])
def api_prevention_form_fields():
    """Retourne les champs du formulaire"""
    try:
        fields = [
            {
                'id': 'age',
                'label': 'Âge',
                'type': 'number',
                'min': 18,
                'max': 100,
                'required': True,
                'help': 'Votre âge actuel'
            },
            {
                'id': 'bmi',
                'label': 'IMC (Indice de Masse Corporelle)',
                'type': 'number',
                'step': '0.1',
                'min': 15,
                'max': 50,
                'required': True,
                'help': 'Poids(kg) / Taille(m)²'
            },
            {
                'id': 'family_history',
                'label': 'Antécédents familiaux',
                'type': 'select',
                'options': [
                    {'value': 'none', 'label': 'Aucun'},
                    {'value': 'second', 'label': 'Parent éloigné'},
                    {'value': 'first', 'label': 'Parent proche (mère, soeur)'},
                    {'value': 'multiple', 'label': 'Plusieurs cas familiaux'}
                ],
                'required': True
            },
            {
                'id': 'alcohol_use',
                'label': 'Consommation d\'alcool',
                'type': 'select',
                'options': [
                    {'value': 'never', 'label': 'Jamais'},
                    {'value': 'occasional', 'label': 'Occasionnelle (<1/semaine)'},
                    {'value': 'weekly', 'label': 'Hebdomadaire'},
                    {'value': 'daily', 'label': 'Quotidienne'}
                ]
            },
            {
                'id': 'physical_activity',
                'label': 'Activité physique',
                'type': 'select',
                'options': [
                    {'value': 'sedentary', 'label': 'Sédentaire'},
                    {'value': 'light', 'label': 'Légère (1-2/semaine)'},
                    {'value': 'moderate', 'label': 'Modérée (3-4/semaine)'},
                    {'value': 'high', 'label': 'Élevée (5+/semaine)'}
                ]
            },
            {
                'id': 'smoking',
                'label': 'Tabagisme',
                'type': 'select',
                'options': [
                    {'value': 'never', 'label': 'Jamais'},
                    {'value': 'former', 'label': 'Ancien fumeur'},
                    {'value': 'current', 'label': 'Fumeur actuel'}
                ]
            },
            {
                'id': 'hormone_therapy',
                'label': 'Traitement hormonal',
                'type': 'select',
                'options': [
                    {'value': 'never', 'label': 'Jamais'},
                    {'value': 'past', 'label': 'Dans le passé'},
                    {'value': 'current', 'label': 'Actuellement'}
                ]
            },
            {
                'id': 'breast_density',
                'label': 'Densité mammaire',
                'type': 'select',
                'options': [
                    {'value': 'low', 'label': 'Faible'},
                    {'value': 'medium', 'label': 'Moyenne'},
                    {'value': 'high', 'label': 'Élevée'},
                    {'value': 'very_high', 'label': 'Très élevée'}
                ]
            }
        ]
        
        return jsonify({
            'success': True,
            'fields': fields,
            'model_ready': risk_predictor.model is not None
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'fields': []
        })

@app.route('/api/prevention/train', methods=['POST'])
def api_prevention_train():
    """Réentraîne le modèle (admin seulement)"""
    try:
        from risk_model_trainer import RiskModelTrainer
        
        trainer = RiskModelTrainer()
        trainer.train_model()
        trainer.save_model()
        
        # Recharger le prédicteur
        risk_predictor.load_model()
        
        return jsonify({
            'success': True,
            'message': 'Modèle réentraîné avec succès'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/prevention/status', methods=['GET'])
def api_prevention_status():
    """Statut du module de prévention"""
    return jsonify({
        'success': True,
        'model_loaded': risk_predictor.model is not None,
        'ready': True
    })

# ============================================================================
# ERREURS
# ============================================================================

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Non trouvé'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Erreur serveur'}), 500

# ============================================================================
# MAIN (MODIFIÉ)
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🏥 ONCOASSISTANT PRO")
    print("="*70)
    
    # Afficher le modèle si disponible
    try:
        if hasattr(medical_api, 'model_name'):
            print(f"✅ Modèle médical: {medical_api.model_name}")
        elif hasattr(medical_api, 'best_model_name'):
            print(f"✅ Modèle médical: {medical_api.best_model_name}")
        else:
            print("✅ Modèle médical: Chargé")
    except Exception:
        print("✅ API médicale initialisée")
    
    # Afficher le module de prévention (AJOUTÉ)
    if risk_predictor.model is not None:
        print(f"✅ Module prévention: Chargé ({len(risk_predictor.feature_columns)} features)")
    else:
        print("⚠️  Module prévention: Modèle non chargé")
        print("   Exécutez: python risk_model_trainer.py")
    
    print("="*70)
    print("🌐 Serveur démarré: http://localhost:5000")
    print("📋 Routes disponibles:")
    print("   /              - Accueil")
    print("   /patient       - Interface patient")
    print("   /doctor        - Interface médecin")
    print("   /api/status    - Statut API")
    print("   /api/prevention/calculate - Calcul risque")  # AJOUTÉ
    print("="*70 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000)
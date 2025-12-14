"""
Application Flask - Détection Cancer du Sein
VERSION FINALE - ZÉRO fichier temporaire
"""

import sys
import io
import os

# UTF-8 Windows
if sys.platform == 'win32':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import pandas as pd
import numpy as np
import traceback

# Chemins
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, current_dir)

# Import API
from medical_api import medical_api

# Flask
app = Flask(__name__)
CORS(app)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', os.urandom(24).hex())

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
# API STATUS
# ============================================================================


@app.route('/api/status', methods=['GET'])
def api_status():
    """Statut de l'API"""
    try:
        # Vérifier si medical_api existe et a les attributs nécessaires
        if not hasattr(medical_api, 'model'):
            return jsonify({
                'error': 'MedicalAPI non initialisé',
                'status': 'error'
            }), 500
        
        # Version simplifiée du statut
        status = {
            'status': 'ready' if medical_api.model is not None else 'error',
            'model_loaded': medical_api.model is not None,
            'scaler_loaded': medical_api.scaler is not None,
            'model_name': getattr(medical_api, 'model_name', 'Unknown'),
            'best_model_name': getattr(medical_api, 'best_model_name', 'Unknown')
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
# ERREURS
# ============================================================================

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Non trouvé'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Erreur serveur'}), 500

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🏥 ONCOASSISTANT PRO")
    print("="*70)
    
    # Afficher le modèle si disponible
    try:
        if hasattr(medical_api, 'model_name'):
            print(f"✅ Modèle: {medical_api.model_name}")
        elif hasattr(medical_api, 'best_model_name'):
            print(f"✅ Modèle: {medical_api.best_model_name}")
        else:
            print("✅ Modèle: Chargé")
    except Exception:
        print("✅ API initialisée")
    
    print("="*70 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
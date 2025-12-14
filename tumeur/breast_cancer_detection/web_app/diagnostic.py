"""
Script de diagnostic pour identifier les erreurs
"""

import sys
import io

# Fixer l'encodage
if sys.platform == 'win32':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    else:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print("="*70)
print("DIAGNOSTIC DE L'APPLICATION")
print("="*70)

errors = []
warnings = []

# Test 1: Imports de base
print("\n[1] Test des imports de base...")
try:
    import flask
    print("  [OK] Flask")
except Exception as e:
    errors.append(f"Flask: {e}")
    print(f"  [ERROR] Flask: {e}")

try:
    import flask_cors
    print("  [OK] Flask-CORS")
except Exception as e:
    errors.append(f"Flask-CORS: {e}")
    print(f"  [ERROR] Flask-CORS: {e}")

try:
    import flask_sqlalchemy
    print("  [OK] Flask-SQLAlchemy")
except Exception as e:
    warnings.append(f"Flask-SQLAlchemy: {e}")
    print(f"  [WARNING] Flask-SQLAlchemy: {e}")

try:
    import flask_login
    print("  [OK] Flask-Login")
except Exception as e:
    warnings.append(f"Flask-Login: {e}")
    print(f"  [WARNING] Flask-Login: {e}")

try:
    import reportlab
    print("  [OK] ReportLab")
except Exception as e:
    warnings.append(f"ReportLab: {e}")
    print(f"  [WARNING] ReportLab: {e}")

# Test 2: Imports des modules de l'application
print("\n[2] Test des modules de l'application...")
try:
    from medical_api import medical_api
    print("  [OK] medical_api")
except Exception as e:
    errors.append(f"medical_api: {e}")
    print(f"  [ERROR] medical_api: {e}")

try:
    from chatbot_engine import chatbot
    print("  [OK] chatbot_engine")
except Exception as e:
    errors.append(f"chatbot_engine: {e}")
    print(f"  [ERROR] chatbot_engine: {e}")

try:
    from risk_assessment import risk_assessor
    print("  [OK] risk_assessment")
except Exception as e:
    errors.append(f"risk_assessment: {e}")
    print(f"  [ERROR] risk_assessment: {e}")

try:
    from recommendation_engine import recommendation_engine
    print("  [OK] recommendation_engine")
except Exception as e:
    errors.append(f"recommendation_engine: {e}")
    print(f"  [ERROR] recommendation_engine: {e}")

try:
    from patient_health_tracker import health_tracker
    print("  [OK] patient_health_tracker")
except Exception as e:
    errors.append(f"patient_health_tracker: {e}")
    print(f"  [ERROR] patient_health_tracker: {e}")

# Test 3: Base de données
print("\n[3] Test de la base de données...")
try:
    from database import db, init_db
    print("  [OK] database module")
except Exception as e:
    warnings.append(f"database: {e}")
    print(f"  [WARNING] database: {e}")

# Test 4: Application Flask
print("\n[4] Test de l'application Flask...")
try:
    from app import app
    print("  [OK] Application Flask creee")
    
    # Test des routes
    with app.test_client() as client:
        response = client.get('/api/status')
        if response.status_code == 200:
            print("  [OK] Route /api/status fonctionne")
        else:
            errors.append(f"Route /api/status retourne {response.status_code}")
            print(f"  [ERROR] Route /api/status retourne {response.status_code}")
        
        response = client.get('/')
        if response.status_code == 200:
            print("  [OK] Route / fonctionne")
        else:
            errors.append(f"Route / retourne {response.status_code}")
            print(f"  [ERROR] Route / retourne {response.status_code}")
            
except Exception as e:
    errors.append(f"app: {e}")
    print(f"  [ERROR] app: {e}")
    import traceback
    traceback.print_exc()

# Résumé
print("\n" + "="*70)
print("RESUME")
print("="*70)

if errors:
    print(f"\n[ERRORS] {len(errors)} erreur(s) critique(s):")
    for i, error in enumerate(errors, 1):
        print(f"  {i}. {error}")
else:
    print("\n[OK] Aucune erreur critique!")

if warnings:
    print(f"\n[WARNINGS] {len(warnings)} avertissement(s):")
    for i, warning in enumerate(warnings, 1):
        print(f"  {i}. {warning}")
else:
    print("\n[OK] Aucun avertissement!")

print("\n" + "="*70)

if errors:
    print("\n[ACTION REQUISE] Corrigez les erreurs ci-dessus avant de continuer.")
    sys.exit(1)
else:
    print("\n[SUCCESS] L'application peut etre demarree!")
    print("\nPour demarrer:")
    print("  python app.py")
    sys.exit(0)


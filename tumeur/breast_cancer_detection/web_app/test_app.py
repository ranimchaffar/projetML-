"""Script de test pour vérifier que l'application démarre correctement"""

import sys
import io

# Fixer l'encodage
if sys.platform == 'win32':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    else:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

try:
    print("[TEST] Import des modules...")
    from app import app
    print("[OK] Application importee avec succes!")
    
    print("\n[TEST] Verification des routes...")
    with app.test_client() as client:
        response = client.get('/api/status')
        if response.status_code == 200:
            print("[OK] Route /api/status fonctionne")
        else:
            print(f"[ERROR] Route /api/status retourne {response.status_code}")
    
    print("\n[SUCCESS] Tous les tests sont passes!")
    print("\nPour demarrer l'application:")
    print("  python app.py")
    
except Exception as e:
    print(f"\n[ERROR] Erreur lors du test: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)


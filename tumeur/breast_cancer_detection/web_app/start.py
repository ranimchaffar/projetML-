"""
Script de démarrage robuste avec gestion d'erreurs
"""

import sys
import io
import traceback

# Fixer l'encodage UTF-8
if sys.platform == 'win32':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    else:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

print("="*70)
print("DEMARRAGE DE ONCOASSISTANT PRO")
print("="*70)

try:
    print("\n[1] Import de l'application...")
    from app import app
    print("[OK] Application importee")
    
    print("\n[2] Verification de la configuration...")
    print(f"  - Debug mode: {app.debug}")
    print(f"  - Database URI: {app.config.get('SQLALCHEMY_DATABASE_URI', 'Non configure')}")
    
    print("\n[3] Test des routes principales...")
    with app.test_client() as client:
        # Test route principale
        response = client.get('/')
        print(f"  - Route / : {response.status_code}")
        
        # Test API
        response = client.get('/api/status')
        print(f"  - Route /api/status : {response.status_code}")
    
    print("\n[4] Demarrage du serveur...")
    print("="*70)
    print("Application accessible sur: http://localhost:5000")
    print("Appuyez sur Ctrl+C pour arreter")
    print("="*70 + "\n")
    
    # Démarrer l'application
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    app.run(debug=True, host='0.0.0.0', port=port, use_reloader=False)
    
except KeyboardInterrupt:
    print("\n\n[INFO] Arret demande par l'utilisateur")
    sys.exit(0)
    
except Exception as e:
    print("\n" + "="*70)
    print("[ERROR] Erreur lors du demarrage!")
    print("="*70)
    print(f"\nType d'erreur: {type(e).__name__}")
    print(f"Message: {str(e)}")
    print("\nTraceback complet:")
    print("-"*70)
    traceback.print_exc()
    print("-"*70)
    print("\n[ACTION] Verifiez les erreurs ci-dessus et corrigez-les")
    sys.exit(1)


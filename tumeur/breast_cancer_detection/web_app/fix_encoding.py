"""
Script pour configurer l'encodage UTF-8 dans l'environnement Windows
À exécuter au début de app.py pour éviter les erreurs d'encodage
"""

import sys
import io

def fix_encoding():
    """Configurer l'encodage UTF-8 pour stdout et stderr"""
    if sys.platform == 'win32':
        # Reconfigurer stdout et stderr pour UTF-8
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        else:
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        
        if hasattr(sys.stderr, 'reconfigure'):
            sys.stderr.reconfigure(encoding='utf-8', errors='replace')
        else:
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


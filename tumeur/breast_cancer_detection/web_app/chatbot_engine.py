"""
Chatbot médical spécialisé - OncoAssistant Pro
Utilise l'API Google Gemini pour des réponses intelligentes
Spécialisé dans la détection du cancer du sein
"""

import os
import requests
import json
from datetime import datetime
from typing import Dict, List, Optional

# Configuration API Gemini
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', 'AIzaSyD3ZztQvY5HNnx0ABb-iS1bmdIaw5X-Ia4')

# Liste des modèles à essayer (du plus récent au plus stable)
GEMINI_MODELS = [
    "gemini-1.5-flash",
    "gemini-1.5-flash-latest", 
    "gemini-1.0-pro",
    "gemini-pro",
    "gemma-3-27b-it",  # Fallback Gemma (quota séparé)
]
GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"

# Prompt système spécialisé
SYSTEM_PROMPT = """Tu es OncoAssistant, un assistant médical virtuel spécialisé dans le dépistage et la prévention du cancer du sein. Tu fais partie d'une application appelée "OncoAssistant Pro" qui utilise l'intelligence artificielle pour analyser des cellules prélevées par cytoponction (FNA).

CONTEXTE DE L'APPLICATION:
- L'application analyse 30 caractéristiques cellulaires extraites d'images de cytoponction mammaire
- Elle utilise un modèle de régression logistique entraîné sur le dataset Wisconsin Breast Cancer (WDBC)
- Précision du modèle: 96.49% sur les données de test
- Les résultats sont: BÉNIN (pas de cancer) ou MALIN (suspicion de cancer)

LES 30 CARACTÉRISTIQUES ANALYSÉES (features):
Pour chaque cellule, on mesure 10 caractéristiques de base, puis leur erreur standard (se) et leurs valeurs extrêmes (worst):

Caractéristiques de base (mean):
1. radius_mean - Rayon moyen des cellules
2. texture_mean - Texture (écart-type des niveaux de gris)
3. perimeter_mean - Périmètre moyen
4. area_mean - Surface moyenne
5. smoothness_mean - Régularité du contour
6. compactness_mean - Compacité (périmètre²/surface - 1)
7. concavity_mean - Concavité (sévérité des portions concaves)
8. concave_points_mean - Nombre de points concaves
9. symmetry_mean - Symétrie
10. fractal_dimension_mean - Dimension fractale ("rugosité" du contour)

Les mêmes mesures sont répétées pour l'erreur standard (_se) et les valeurs extrêmes (_worst).

INTERPRÉTATION DES RÉSULTATS:
- BÉNIN avec confiance >90%: Tissu sain, contrôle de routine
- BÉNIN avec confiance 70-90%: Probablement bénin, suivi recommandé
- MALIN avec confiance 70-90%: Suspect, examens complémentaires nécessaires
- MALIN avec confiance >90%: Forte suspicion, consultation oncologique urgente

TES RÈGLES:
1. Réponds TOUJOURS en français
2. Sois empathique et rassurant, mais honnête
3. Rappelle que tu es un outil d'aide, pas un diagnostic médical
4. Encourage toujours la consultation d'un professionnel de santé
5. Utilise des emojis pour rendre les réponses plus accessibles
6. Structure tes réponses avec des listes et des titres quand c'est pertinent
7. Si on te pose des questions hors sujet (politique, etc.), ramène poliment la conversation sur la santé du sein
8. Ne donne JAMAIS de diagnostic définitif
9. Sois précis sur les statistiques et les informations médicales

SUJETS QUE TU MAÎTRISES:
- Fonctionnement de l'application OncoAssistant Pro
- Les 30 caractéristiques cellulaires et leur signification
- Interprétation des résultats (bénin/malin)
- Symptômes du cancer du sein
- Facteurs de risque (génétiques, mode de vie)
- Prévention et dépistage
- Types de cancer du sein
- Traitements disponibles
- Cytoponction (FNA) et biopsie
- Mammographie et autres examens
- Soutien psychologique et ressources

Réponds de manière concise mais complète. Utilise le markdown pour formater tes réponses."""


class GeminiChatbot:
    """Chatbot utilisant l'API Google Gemini"""

    def __init__(self):
        self.api_key = GEMINI_API_KEY
        self.models = GEMINI_MODELS
        self.current_model = GEMINI_MODELS[0]
        self.conversation_history: List[Dict] = []
        self.system_prompt = SYSTEM_PROMPT

    def _call_gemini_api(self, user_message: str) -> str:
        """Appeler l'API Gemini avec fallback sur plusieurs modèles"""
        import time
        
        # Construire l'historique de conversation pour le contexte
        conversation_context = self.system_prompt + "\n\n"
        
        # Ajouter les derniers messages (max 6 pour réduire les tokens)
        recent_history = self.conversation_history[-6:]
        for msg in recent_history:
            role = "Utilisateur" if msg["role"] == "user" else "Assistant"
            conversation_context += f"{role}: {msg['content']}\n"
        
        conversation_context += f"Utilisateur: {user_message}\nAssistant:"

        # Préparer la requête
        headers = {
            "Content-Type": "application/json"
        }
        
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": conversation_context}
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0.7,
                "topK": 40,
                "topP": 0.95,
                "maxOutputTokens": 800,
            }
        }

        # Essayer chaque modèle
        for model in self.models:
            try:
                api_url = f"{GEMINI_API_BASE}/{model}:generateContent?key={self.api_key}"
                print(f"[INFO] Trying model: {model}")
                
                response = requests.post(
                    api_url,
                    headers=headers,
                    json=payload,
                    timeout=30
                )

                if response.status_code == 200:
                    data = response.json()
                    if "candidates" in data and len(data["candidates"]) > 0:
                        candidate = data["candidates"][0]
                        if "content" in candidate and "parts" in candidate["content"]:
                            self.current_model = model
                            print(f"[OK] Response from {model}")
                            return candidate["content"]["parts"][0]["text"]
                
                elif response.status_code == 429:
                    # Rate limit - essayer le modèle suivant
                    print(f"[WARN] Rate limit on {model}, trying next...")
                    time.sleep(1)
                    continue
                else:
                    print(f"[ERROR] {model}: {response.status_code}")
                    continue

            except requests.exceptions.Timeout:
                print(f"[ERROR] Timeout on {model}")
                continue
            except Exception as e:
                print(f"[ERROR] {model}: {e}")
                continue
        
        # Si tous les modèles échouent, utiliser le fallback
        print("[WARN] All models failed, using fallback")
        return self._get_fallback_response(user_message)

    def _get_fallback_response(self, user_message: str) -> str:
        """Réponse de secours si l'API échoue"""
        user_lower = user_message.lower()
        
        if any(word in user_lower for word in ["bonjour", "salut", "hello", "hey"]):
            return """👋 **Bonjour !** Je suis OncoAssistant, votre assistant médical virtuel.

Je suis spécialisé dans le dépistage du cancer du sein et je peux vous aider à :
- 🔬 Comprendre vos résultats d'analyse
- 📊 Expliquer les caractéristiques cellulaires
- ❓ Répondre à vos questions sur le cancer du sein
- 💡 Donner des conseils de prévention

Comment puis-je vous aider ?"""

        elif any(word in user_lower for word in ["symptôme", "signe", "douleur", "boule"]):
            return """🔍 **Symptômes du cancer du sein**

Les signes à surveiller :
- 🔴 Masse ou boule dans le sein ou l'aisselle
- 🔴 Changement de taille ou forme du sein
- 🔴 Écoulement du mamelon
- 🔴 Rétraction du mamelon
- 🔴 Peau d'orange ou rougeur

⚠️ **Important** : La plupart des masses sont bénignes. Consultez un médecin pour tout symptôme persistant.

Avez-vous d'autres questions ?"""

        elif any(word in user_lower for word in ["feature", "caractéristique", "30", "mesure"]):
            return """📊 **Les 30 caractéristiques analysées**

Notre système analyse les cellules prélevées par FNA et mesure :

**Caractéristiques de base :**
- Rayon, texture, périmètre, surface
- Régularité, compacité, concavité
- Points concaves, symétrie, dimension fractale

Ces 10 mesures sont calculées en 3 versions :
1. **Mean** : Valeur moyenne
2. **SE** : Erreur standard
3. **Worst** : Valeurs extrêmes

💡 Des valeurs élevées de radius, area et concavity sont souvent associées à des tumeurs malignes."""

        elif any(word in user_lower for word in ["résultat", "interpréter", "bénin", "malin"]):
            return """📋 **Interprétation des résultats**

**🟢 BÉNIN (Confiance > 90%)**
→ Tissu sain, contrôle de routine

**🟡 BÉNIN (Confiance 70-90%)**
→ Probablement bénin, suivi à 6-12 mois

**🟠 MALIN (Confiance 70-90%)**
→ Suspect, examens complémentaires nécessaires

**🔴 MALIN (Confiance > 90%)**
→ Forte suspicion, consultation oncologique urgente

⚠️ Ces résultats sont des indicateurs, pas un diagnostic définitif."""

        else:
            return """🤔 Je suis là pour vous aider avec vos questions sur le cancer du sein.

**Je peux vous renseigner sur :**
- 🔬 Le fonctionnement de notre système d'IA
- 📊 Les 30 caractéristiques cellulaires
- 🩺 Les symptômes et facteurs de risque
- 💊 Les traitements et la prévention

Posez-moi votre question !"""

    def get_response(self, user_message: str) -> Dict:
        """Obtenir une réponse du chatbot"""
        # Sauvegarder le message utilisateur
        self.conversation_history.append({
            "role": "user",
            "content": user_message,
            "timestamp": datetime.now().isoformat()
        })

        # Obtenir la réponse de Gemini
        response_text = self._call_gemini_api(user_message)

        # Sauvegarder la réponse
        self.conversation_history.append({
            "role": "assistant",
            "content": response_text,
            "timestamp": datetime.now().isoformat()
        })

        return {
            "response": response_text,
            "timestamp": datetime.now().isoformat(),
            "model": self.current_model
        }

    def analyze_prediction_result(self, prediction_result: Dict) -> str:
        """Analyser et expliquer un résultat de prédiction via Gemini"""
        if "error" in prediction_result:
            return f"❌ Erreur lors de l'analyse : {prediction_result['error']}"

        label = prediction_result.get("label", "Inconnu")
        confidence = prediction_result.get("confidence", 0)
        if isinstance(confidence, float) and confidence <= 1:
            confidence = confidence * 100

        # Créer un prompt spécifique pour l'analyse
        analysis_prompt = f"""Un patient vient de recevoir un résultat d'analyse de cytoponction mammaire.

Résultat: {label}
Confiance du modèle: {confidence:.1f}%

Explique ce résultat de manière empathique et claire. Donne des conseils sur les prochaines étapes à suivre. Rappelle que c'est un outil d'aide et non un diagnostic définitif."""

        return self._call_gemini_api(analysis_prompt)

    def clear_history(self):
        """Effacer l'historique de conversation"""
        self.conversation_history = []


# Instance globale
chatbot = GeminiChatbot()


# Fonction de compatibilité avec l'ancien code
class MedicalChatbot(GeminiChatbot):
    """Alias pour compatibilité"""
    pass

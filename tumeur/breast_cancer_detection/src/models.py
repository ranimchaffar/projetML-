"""
Module d'implémentation des modèles pour la détection du cancer du sein
Version simplifiée et robuste
"""

import numpy as np
from sklearn.linear_model import SGDClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, confusion_matrix
import time
import joblib
import os


class BreastCancerModels:
    """Classe principale pour gérer tous les modèles"""
    
    def __init__(self, random_state=42):
        """
        Initialisation des modèles
        """
        self.random_state = random_state
        self.models = {}
        self.training_times = {}
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialiser les 6 modèles selon l'article"""
        print("Initialisation des modèles...")
        
        # 1. Linear Regression
        self.models['linear_regression'] = SGDClassifier(
            loss='squared_error',
            learning_rate='constant',
            eta0=0.001,
            max_iter=3000,
            tol=1e-3,
            random_state=self.random_state,
            verbose=0
        )
        
        # 2. MLP
        self.models['mlp'] = MLPClassifier(
            hidden_layer_sizes=(500, 500, 500),
            activation='relu',
            solver='sgd',
            learning_rate='constant',
            learning_rate_init=0.01,
            max_iter=3000,
            random_state=self.random_state,
            verbose=0
        )
        
        # 3. NN-L1 (Manhattan)
        self.models['nn_l1'] = KNeighborsClassifier(
            n_neighbors=5,
            metric='manhattan',
            weights='distance'
        )
        
        # 4. NN-L2 (Euclidean)
        self.models['nn_l2'] = KNeighborsClassifier(
            n_neighbors=5,
            metric='euclidean',
            weights='distance'
        )
        
        # 5. Softmax Regression
        self.models['softmax'] = SGDClassifier(
            loss='log_loss',
            learning_rate='constant',
            eta0=0.001,
            max_iter=3000,
            random_state=self.random_state,
            verbose=0
        )
        
        # 6. SVM
        self.models['svm'] = SVC(
            C=5.0,
            kernel='linear',
            random_state=self.random_state,
            verbose=0,
            max_iter=3000,
            probability=True  # ← IMPORTANT : ajouté pour avoir predict_proba()
        )
        
        print(f"✅ {len(self.models)} modèles initialisés")
    
    def train_all_models(self, X_train, y_train, verbose=True):
        """
        Entraîner tous les modèles
        """
        if verbose:
            print("\nEntraînement des modèles...")
        
        for name, model in self.models.items():
            if verbose:
                print(f"  - {name}", end="")
            
            start_time = time.time()
            
            try:
                model.fit(X_train, y_train)
                training_time = time.time() - start_time
                
                # Calcul de l'accuracy sur train
                if hasattr(model, 'score'):
                    train_accuracy = model.score(X_train, y_train)
                else:
                    train_accuracy = 0
                
                self.training_times[name] = training_time
                
                if verbose:
                    print(f" ✓ ({training_time:.1f}s, train_acc: {train_accuracy:.3f})")
                    
            except Exception as e:
                if verbose:
                    print(f" ✗ Erreur: {str(e)[:50]}...")
                self.training_times[name] = 0
        
        if verbose:
            print("✅ Entraînement terminé")
        
        return self.training_times
    
    def evaluate_all(self, X_test, y_test, verbose=True):
        """
        Évaluer tous les modèles
        """
        predictions = {}
        metrics = {}
        
        if verbose:
            print("\nÉvaluation des modèles...")
        
        for name, model in self.models.items():
            try:
                y_pred = model.predict(X_test)
                predictions[name] = y_pred
                
                # Calcul des métriques
                accuracy = accuracy_score(y_test, y_pred)
                cm = confusion_matrix(y_test, y_pred)
                
                if cm.shape == (2, 2):
                    tn, fp, fn, tp = cm.ravel()
                    tpr = tp / (tp + fn) if (tp + fn) > 0 else 0
                    tnr = tn / (tn + fp) if (tn + fp) > 0 else 0
                    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0
                    fnr = fn / (fn + tp) if (fn + tp) > 0 else 0
                else:
                    tn, fp, fn, tp = 0, 0, 0, 0
                    tpr, tnr, fpr, fnr = 0, 0, 0, 0
                
                metrics[name] = {
                    'accuracy': accuracy,
                    'confusion_matrix': cm,
                    'tp': tp, 'tn': tn, 'fp': fp, 'fn': fn,
                    'tpr': tpr, 'tnr': tnr, 'fpr': fpr, 'fnr': fnr,
                    'training_time': self.training_times.get(name, 0)
                }
                
                if verbose:
                    print(f"  {name:20} | Accuracy: {accuracy:.4f} | TPR: {tpr:.4f} | TNR: {tnr:.4f}")
                    
            except Exception as e:
                if verbose:
                    print(f"  {name:20} | ✗ Erreur: {str(e)[:50]}...")
                metrics[name] = {
                    'accuracy': 0,
                    'tp': 0, 'tn': 0, 'fp': 0, 'fn': 0,
                    'tpr': 0, 'tnr': 0, 'fpr': 0, 'fnr': 0,
                    'training_time': 0
                }
        
        if verbose:
            print("✅ Évaluation terminée")
        
        return metrics
    
    def save_models(self, directory='models/saved_models'):
        """Sauvegarder tous les modèles"""
        os.makedirs(directory, exist_ok=True)
        
        for name, model in self.models.items():
            model_path = os.path.join(directory, f'{name}.joblib')
            joblib.dump(model, model_path)
            print(f"  ✅ {name}.joblib")
        
        print(f"✅ {len(self.models)} modèles sauvegardés dans {directory}/")


# Fonctions utilitaires
def compare_with_article_results(metrics):
    """Comparer nos résultats avec ceux de l'article"""
    import pandas as pd
    
    # Résultats de l'article
    article_results = {
        'linear_regression': {'accuracy': 0.9609},
        'mlp': {'accuracy': 0.9904},
        'nn_l1': {'accuracy': 0.9357},
        'nn_l2': {'accuracy': 0.9474},
        'softmax': {'accuracy': 0.9766},
        'svm': {'accuracy': 0.9609}
    }
    
    comparison = []
    for model_name, metric in metrics.items():
        if model_name in article_results:
            our_acc = metric['accuracy']
            art_acc = article_results[model_name]['accuracy']
            diff = our_acc - art_acc
            
            comparison.append({
                'Model': model_name,
                'Our_Accuracy': our_acc,
                'Article_Accuracy': art_acc,
                'Diff_Accuracy': diff
            })
    
    return pd.DataFrame(comparison)


def get_model_config():
    """Retourner la configuration des hyperparamètres"""
    return {
        'linear_regression': {'batch_size': 128, 'epochs': 3000, 'learning_rate': 0.001},
        'mlp': {'batch_size': 128, 'hidden_layers': [500, 500, 500], 'epochs': 3000, 'learning_rate': 0.01},
        'nn_l1': {'n_neighbors': 5, 'metric': 'manhattan', 'weights': 'distance'},
        'nn_l2': {'n_neighbors': 5, 'metric': 'euclidean', 'weights': 'distance'},
        'softmax': {'batch_size': 128, 'epochs': 3000, 'learning_rate': 0.001},
        'svm': {'C': 5.0, 'kernel': 'linear', 'epochs': 3000}
    }


def create_and_save_test_models():
    """Crée et sauvegarde des modèles de test"""
    import numpy as np
    from sklearn.preprocessing import StandardScaler
    
    print("=" * 50)
    print("CRÉATION DES MODÈLES DE TEST")
    print("=" * 50)
    
    # Créer des données d'entraînement factices (similaires à WDBC)
    np.random.seed(42)
    n_samples = 1000
    
    print(f"Génération de {n_samples} échantillons...")
    
    # Générer des features similaires à WDBC
    X_train = np.random.randn(n_samples, 30)
    
    # Labels: 60% bénin, 40% malin
    y_train = np.random.choice([0, 1], size=n_samples, p=[0.6, 0.4])
    
    print(f"  - Bénin: {sum(y_train == 0)} échantillons")
    print(f"  - Malin: {sum(y_train == 1)} échantillons")
    
    # Entraîner un scaler
    print("\nCréation et entraînement du StandardScaler...")
    scaler = StandardScaler()
    scaler.fit(X_train)
    
    # Créer et entraîner tous les modèles
    print("\nInitialisation des modèles...")
    model_manager = BreastCancerModels()
    
    print("\nEntraînement des modèles...")
    model_manager.train_all_models(X_train, y_train, verbose=True)
    
    # Sauvegarder les modèles
    models_dir = 'models/saved_models'
    os.makedirs(models_dir, exist_ok=True)
    
    print(f"\nSauvegarde dans {models_dir}/")
    model_manager.save_models(models_dir)
    
    # Sauvegarder le scaler
    scaler_path = os.path.join(models_dir, 'scaler.joblib')
    joblib.dump(scaler, scaler_path)
    print(f"  ✅ scaler.joblib")
    
    print("\n" + "=" * 50)
    print("✅ CRÉATION TERMINÉE !")
    print("=" * 50)
    
    # Tester un échantillon
    print("\n🎯 Test rapide avec un échantillon factice:")
    test_sample = np.random.randn(1, 30)
    test_sample_scaled = scaler.transform(test_sample)
    
    for name, model in model_manager.models.items():
        try:
            pred = model.predict(test_sample_scaled)[0]
            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba(test_sample_scaled)[0]
                confidence = max(proba)
            else:
                confidence = 0.5
            
            print(f"  {name:20} → {'MALIN' if pred == 1 else 'BÉNIN'} ({confidence:.1%})")
        except Exception:
            print(f"  {name:20} → Erreur")
    
    return model_manager, scaler


# ============================================================================
# POINT D'ENTRÉE POUR CRÉER LES MODÈLES
# ============================================================================

if __name__ == "__main__":
    """
    Pour créer les modèles, exécutez:
    python models.py --create-models
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='Gestion des modèles ML')
    parser.add_argument('--create-models', action='store_true', 
                       help='Créer et sauvegarder les modèles de test')
    parser.add_argument('--list-models', action='store_true',
                       help='Lister les modèles disponibles')
    
    args = parser.parse_args()
    
    if args.create_models:
        print("🚀 LANCEMENT DE LA CRÉATION DES MODÈLES...")
        create_and_save_test_models()
        
    elif args.list_models:
        models_dir = 'models/saved_models'
        if os.path.exists(models_dir):
            print(f"📁 Contenu de {models_dir}/:")
            for f in sorted(os.listdir(models_dir)):
                if f.endswith('.joblib'):
                    size = os.path.getsize(os.path.join(models_dir, f))
                    print(f"  - {f} ({size:,} bytes)")
        else:
            print(f"❌ Dossier {models_dir} non trouvé")
            print("Exécutez: python models.py --create-models")
    
    else:
        print("Usage:")
        print("  python models.py --create-models  # Créer les modèles")
        print("  python models.py --list-models    # Lister les modèles")
        print("\nOu importez la classe BreastCancerModels:")
        print("  from models import BreastCancerModels")
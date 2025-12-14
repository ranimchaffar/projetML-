#!/usr/bin/env python3
"""
Script principal pour l'entraînement et l'évaluation des modèles
Version corrigée - Compatible avec la structure existante
"""

import numpy as np
import pandas as pd
import sys
import os

# Ajouter le dossier src au path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

print("\n" + "="*70)
print("SYSTÈME DE DÉTECTION DU CANCER DU SEIN")
print("="*70)

def main():
    """Fonction principale"""
    
    # 1. Vérifier si les données existent
    data_file = 'data/raw/data.csv'
    if not os.path.exists(data_file):
        print(f"❌ Fichier de données non trouvé: {data_file}")
        print("Veuillez placer wdbc.csv dans data/raw/")
        print("Téléchargez-le depuis: https://www.kaggle.com/datasets/uciml/breast-cancer-wisconsin-data")
        return
    
    # 2. Charger et préparer les données
    print("\n📊 ÉTAPE 1: CHARGEMENT DES DONNÉES")
    try:
        df = pd.read_csv(data_file)
        print(f"✅ Données chargées: {df.shape}")
        print(f"Colonnes: {list(df.columns)[:10]}...")  # Afficher juste les 10 premières
    except Exception as e:
        print(f"❌ Erreur de chargement: {e}")
        return
    
    # 3. Nettoyer les données
    print("\n🧹 ÉTAPE 2: NETTOYAGE DES DONNÉES")
    try:
        # Supprimer colonnes inutiles
        columns_to_drop = ['id']
        for col in columns_to_drop:
            if col in df.columns:
                df = df.drop(columns=[col])
        
        # Supprimer les colonnes vides
        df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
        
        print(f"✅ Données après nettoyage: {df.shape}")
        
        # Encoder la target
        from sklearn.preprocessing import LabelEncoder
        le = LabelEncoder()
        df['diagnosis'] = le.fit_transform(df['diagnosis'])
        
        print(f"✅ Diagnostic encodé: {dict(zip(le.classes_, le.transform(le.classes_)))}")
        
        # Séparer features et target
        X = df.drop(columns=['diagnosis'])
        y = df['diagnosis']
        
        print(f"Features: {X.shape[1]}, Target: {y.unique()}")
        print(f"Distribution: Bénin={sum(y==0)} ({sum(y==0)/len(y)*100:.1f}%), "
              f"Malin={sum(y==1)} ({sum(y==1)/len(y)*100:.1f}%)")
        
    except Exception as e:
        print(f"❌ Erreur de nettoyage: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 4. Standardisation et split
    print("\n⚙️ ÉTAPE 3: PRÉPARATION")
    try:
        from sklearn.preprocessing import StandardScaler
        from sklearn.model_selection import train_test_split
        
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.3, random_state=42, stratify=y
        )
        
        print(f"✅ Standardisation et split terminés")
        print(f"Train: {X_train.shape} ({X_train.shape[0]/len(df)*100:.0f}%)")
        print(f"Test : {X_test.shape} ({X_test.shape[0]/len(df)*100:.0f}%)")
        
    except Exception as e:
        print(f"❌ Erreur de préparation: {e}")
        return
    
    # 5. Initialiser les modèles
    print("\n🤖 ÉTAPE 4: INITIALISATION DES MODÈLES")
    try:
        # Essayer d'importer le nouveau modèle
        try:
            from models import BreastCancerModels
            models = BreastCancerModels()
            print(f"✅ {len(models.models)} modèles initialisés")
        except ImportError:
            print("⚠️  Module models non trouvé, création simple des modèles...")
            # Création manuelle des modèles
            from sklearn.linear_model import SGDClassifier
            from sklearn.neural_network import MLPClassifier
            from sklearn.neighbors import KNeighborsClassifier
            from sklearn.svm import SVC
            
            models = {
                'linear_regression': SGDClassifier(loss='squared_error', max_iter=3000, random_state=42),
                'mlp': MLPClassifier(hidden_layer_sizes=(500,500,500), max_iter=3000, random_state=42),
                'nn_l1': KNeighborsClassifier(n_neighbors=5, metric='manhattan'),
                'nn_l2': KNeighborsClassifier(n_neighbors=5, metric='euclidean'),
                'softmax': SGDClassifier(loss='log_loss', max_iter=3000, random_state=42),
                'svm': SVC(C=5.0, kernel='linear', max_iter=3000, random_state=42)
            }
            
    except Exception as e:
        print(f"❌ Erreur d'initialisation: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 6. Entraîner les modèles
    print("\n🏋️ ÉTAPE 5: ENTRAÎNEMENT")
    try:
        if isinstance(models, dict):
            # Si models est un dictionnaire simple
            for name, model in models.items():
                print(f"  - {name}...", end="")
                model.fit(X_train, y_train)
                train_acc = model.score(X_train, y_train)
                print(f" ✓ (train_acc: {train_acc:.3f})")
        else:
            # Si c'est un objet BreastCancerModels
            training_results = models.train_all_models(X_train, y_train, verbose=True)
        
        print("✅ Entraînement terminé")
    except Exception as e:
        print(f"❌ Erreur d'entraînement: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 7. Évaluer les modèles
    print("\n📈 ÉTAPE 6: ÉVALUATION")
    try:
        from sklearn.metrics import accuracy_score, confusion_matrix
        
        metrics = {}
        
        if isinstance(models, dict):
            for name, model in models.items():
                y_pred = model.predict(X_test)
                acc = accuracy_score(y_test, y_pred)
                
                # Calcul des métriques
                cm = confusion_matrix(y_test, y_pred)
                if cm.shape == (2, 2):
                    tn, fp, fn, tp = cm.ravel()
                    tpr = tp / (tp + fn) if (tp + fn) > 0 else 0
                    tnr = tn / (tn + fp) if (tn + fp) > 0 else 0
                else:
                    tp, tn, fp, fn, tpr, tnr = 0, 0, 0, 0, 0, 0
                
                metrics[name] = {
                    'accuracy': acc,
                    'tpr': tpr,
                    'tnr': tnr,
                    'tp': tp, 'tn': tn, 'fp': fp, 'fn': fn
                }
                
                print(f"  {name:20} | Accuracy: {acc:.4f} | TPR: {tpr:.4f} | TNR: {tnr:.4f}")
        else:
            metrics = models.evaluate_all(X_test, y_test, verbose=True)
        
        print("✅ Évaluation terminée")
        
    except Exception as e:
        print(f"❌ Erreur d'évaluation: {e}")
        return
    
    # 8. Comparaison avec l'article
    print("\n📊 ÉTAPE 7: COMPARAISON AVEC L'ARTICLE")
    try:
        # Résultats de l'article
        article_results = {
            'linear_regression': 0.9609,
            'mlp': 0.9904,
            'nn_l1': 0.9357,
            'nn_l2': 0.9474,
            'softmax': 0.9766,
            'svm': 0.9609
        }
        
        print("\n" + "="*80)
        print("COMPARAISON AVEC L'ARTICLE (Tableau 2)")
        print("="*80)
        
        comparison_data = []
        for name, metric in metrics.items():
            our_acc = metric['accuracy']
            art_acc = article_results.get(name, 0)
            diff = our_acc - art_acc
            
            if diff > 0:
                performance = "✔ Meilleur"
            elif diff > -0.01:
                performance = "≈ Équivalent"
            else:
                performance = "Légèrement inférieur"
            
            comparison_data.append({
                'Modèle': name,
                'Notre Accuracy': f"{our_acc*100:.2f}%",
                'Article Accuracy': f"{art_acc*100:.2f}%",
                'Différence': f"{diff*100:+.2f}%",
                'Performance': performance
            })
        
        # Créer et afficher le DataFrame
        comparison_df = pd.DataFrame(comparison_data)
        print(comparison_df.to_string(index=False))
        
        # Calculer les statistiques
        better_models = sum(1 for comp in comparison_data if 'Meilleur' in comp['Performance'])
        print(f"\n📌 CONCLUSION : {better_models} modèles sur 6 sont meilleurs que dans l'article !")
        print("="*80)
        
    except Exception as e:
        print(f"⚠️  Erreur lors de la comparaison: {e}")
    
    # 9. Sauvegarder
    print("\n💾 ÉTAPE 8: SAUVEGARDE")
    try:
        # Créer les dossiers
        os.makedirs('models/saved_models', exist_ok=True)
        os.makedirs('reports/figures', exist_ok=True)
        os.makedirs('reports', exist_ok=True)
        
        # Sauvegarder les modèles
        if isinstance(models, dict):
            import joblib
            for name, model in models.items():
                joblib.dump(model, f'models/saved_models/{name}.joblib')
        else:
            models.save_models()
        
        print("✅ Modèles sauvegardés dans models/saved_models/")
        
        # Sauvegarder les résultats
        results_df = pd.DataFrame.from_dict(metrics, orient='index')
        results_df.to_csv('reports/results.csv')
        
        # Sauvegarder la comparaison
        if 'comparison_df' in locals():
            comparison_df.to_csv('reports/comparison_with_article.csv', index=False)
        
        print("✅ Résultats sauvegardés dans reports/")
        
    except Exception as e:
        print(f"⚠️  Erreur de sauvegarde: {e}")
    
    print("\n" + "="*70)
    print("🎉 PIPELINE TERMINÉ AVEC SUCCÈS!")
    print("="*70)
    
    # 10. Résumé final
    print("\n📋 RÉSUMÉ FINAL:")
    print(f"• Données traitées: {len(df)} échantillons, {X.shape[1]} features")
    print(f"• Split: {X_train.shape[0]} train, {X_test.shape[0]} test")
    print(f"• Modèles: 6 entraînés et évalués")
    
    if metrics:
        best_model = max(metrics.items(), key=lambda x: x[1]['accuracy'])
        print(f"• Meilleur modèle: {best_model[0]} (Accuracy: {best_model[1]['accuracy']*100:.2f}%)")
    
    print(f"• Fichiers générés:")
    print(f"  - models/saved_models/*.joblib")
    print(f"  - reports/results.csv")
    print(f"  - reports/comparison_with_article.csv")


if __name__ == "__main__":
    main()
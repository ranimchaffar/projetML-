# 🚀 Guide de Démarrage Rapide

## ✅ Vérification Préalable

Tous les tests passent ! L'application est prête.

## 📋 Démarrage de l'Application

### Méthode 1 : Ligne de commande

```bash
cd web_app
python app.py
```

### Méthode 2 : Avec diagnostic

```bash
cd web_app
python diagnostic.py  # Vérifier que tout est OK
python app.py         # Démarrer l'application
```

## 🌐 Accès à l'Application

Une fois démarrée, l'application est accessible sur :

- **Page d'accueil** : http://localhost:5000
- **Interface Médecin** : http://localhost:5000/doctor
- **Interface Patient** : http://localhost:5000/patient
- **Chatbot** : http://localhost:5000/chatbot
- **API Status** : http://localhost:5000/api/status

## 🔐 Compte Admin

- **Username** : `admin`
- **Password** : `admin123`

## ⚠️ Notes Importantes

### Warnings Normaux

Les messages suivants sont **normaux** et ne sont pas des erreurs :

```
[WARNING] Modele mlp non trouve
[WARNING] Modele svm non trouve
...
```

Ces warnings indiquent simplement que les modèles ML n'ont pas encore été entraînés. Pour les activer :

```bash
# Depuis la racine du projet
python main.py
```

### Si l'application ne démarre pas

1. **Vérifier les dépendances** :
```bash
pip install -r requirements_web.txt
```

2. **Vérifier le port 5000** :
   - Si le port 5000 est occupé, changer le port dans `app.py` :
   ```python
   app.run(debug=True, host='0.0.0.0', port=5001)  # Changer 5000 en 5001
   ```

3. **Vérifier les permissions** :
   - Assurez-vous d'avoir les droits d'écriture dans le dossier `web_app/data/`

## 🧪 Test Rapide

Pour tester que tout fonctionne :

```bash
python diagnostic.py
```

Si tous les tests passent, l'application est prête !

## 📞 Problèmes Courants

### Erreur : "Module not found"
```bash
pip install flask flask-cors flask-sqlalchemy flask-login reportlab
```

### Erreur : "Port already in use"
- Fermer l'application qui utilise le port 5000
- Ou changer le port dans `app.py`

### Erreur : "Database locked"
- Fermer toutes les connexions à la base de données
- Supprimer `web_app/data/oncoassistant.db` et redémarrer

## ✅ Checklist de Démarrage

- [ ] Dépendances installées (`pip install -r requirements_web.txt`)
- [ ] Diagnostic passé (`python diagnostic.py`)
- [ ] Application démarrée (`python app.py`)
- [ ] Page d'accueil accessible (http://localhost:5000)
- [ ] API répond (http://localhost:5000/api/status)

---

**L'application est prête à être utilisée !** 🎉


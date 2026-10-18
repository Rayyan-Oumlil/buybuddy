# 🔍 Guide de Diagnostic - Problèmes dans l'Application

## Problèmes identifiés :
1. ❌ Les conversations ne s'affichent pas dans la sidebar (reste sur "Loading...")
2. ❌ Les messages ne reçoivent pas de réponses

## ✅ Vérifications à faire :

### 1. Vérifier que le frontend est démarré
```bash
cd frontend
npm run dev
```
Le frontend doit tourner sur `http://localhost:3000`

### 2. Vérifier que le backend est démarré
Le backend doit tourner sur `http://localhost:8000`
Vous devriez voir : `✅ [Chat Endpoint] ShoppingWorkflow initialized successfully!`

### 3. Tester l'API directement
Exécutez le script de test :
```bash
cd backend
python test_api.py
```

### 4. Vérifier la console du navigateur
Ouvrez la console (F12) et regardez :
- Les logs `🔄 [Sidebar] Loading conversations...`
- Les erreurs réseau (onglet Network)
- Les erreurs CORS ou de connexion

### 5. Vérifier la console du serveur backend
Quand vous envoyez un message, vous devriez voir :
- `📥 Received chat request: message='...'`
- `🔄 Calling workflow.run()...`
- Les logs de chaque étape

## 🔧 Solutions possibles :

### Solution 1: Le frontend n'est pas démarré
**Symptôme** : La page ne charge pas ou erreurs de connexion
**Solution** : 
```bash
cd frontend
npm run dev
```

### Solution 2: Problème de proxy Vite
**Symptôme** : Les requêtes `/api/v1/...` échouent
**Solution** : Vérifier que `vite.config.js` a bien le proxy configuré

### Solution 3: Base de données vide
**Symptôme** : "Loading..." puis "No conversations"
**Solution** : C'est normal si vous n'avez pas encore créé de conversations

### Solution 4: Ollama ne répond pas
**Symptôme** : Les messages restent en chargement
**Solution** : Vérifier que Ollama tourne et que le modèle est disponible

### Solution 5: Erreur CORS
**Symptôme** : Erreurs dans la console du navigateur
**Solution** : Le CORS est déjà configuré dans `main.py`, mais vérifier qu'il est actif


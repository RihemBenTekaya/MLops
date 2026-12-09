# 🎯 TP6 - Tests et CI/CD Pipeline

## Pipeline GitHub Actions

Ce projet inclut un pipeline CI/CD complet qui s'exécute automatiquement.

### 🔄 Workflow CI/CD

Le pipeline est déclenché automatiquement à chaque:
- Push sur les branches `main` ou `develop`
- Pull Request vers `main`

### 📋 Étapes du Pipeline

1. **🧪 Tests Automatiques**
   - Installation de Python 3.11
   - Installation des dépendances
   - Vérification du modèle MLflow
   - Démarrage de l'API
   - Exécution de tous les tests pytest

2. **🐳 Build Docker** (si tests passent)
   - Construction de l'image Docker
   - Test de l'image
   - Push vers Docker Hub

3. **🚀 Déploiement** (si tout passe)
   - Déploiement automatique en production

4. **🚨 Notification** (en cas d'échec)
   - Alerte l'équipe si un test échoue

### 🧪 Tests Inclus

8 tests automatiques couvrent:
- Health check de l'API
- Prédictions de churn (clients à risque et fidèles)
- Validation des données d'entrée
- Gestion des erreurs

### 🛡️ Protection

Le pipeline **BLOQUE** automatiquement le déploiement si:
- Un test échoue
- Le build Docker échoue
- Des problèmes de sécurité sont détectés

### 📊 Voir les Résultats

Visitez: https://github.com/RihemBenTekaya/MLops/actions

---

**Dernière mise à jour:** 9 décembre 2026

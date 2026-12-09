# 📋 Rapport TP6 - Partie A - Étape 4: Casser un test volontairement

**Date:** 9 décembre 2026  
**Objectif:** Comprendre comment un pipeline CI/CD protège le projet en bloquant le déploiement quand un test échoue

---

## 🎯 Objectif de l'Étape

Voir à quoi ressemble un pipeline qui protège le projet en:
1. Cassant volontairement un test
2. Observant le comportement du pipeline
3. Comprenant pourquoi c'est une bonne chose

---

## 🔧 Ce Qui a Été Fait

### 1. Création d'une Suite de Tests Complète (`test_api_pytest.py`)

Nous avons créé 8 tests automatisés avec pytest:

| Test | Description | État Initial |
|------|-------------|--------------|
| test_api_accessible | Vérifie que l'API répond | ✅ PASSÉ |
| test_health_endpoint | Vérifie /health retourne "ok" | ✅ PASSÉ |
| test_predict_client_a_risque | Client à faible ancienneté | ✅ PASSÉ |
| test_predict_client_fidele | Client Premium fidèle | ✅ PASSÉ |
| test_validation_age_invalide | Validation des données invalides | ✅ PASSÉ |
| test_validation_abonnement_invalide | Validation type d'abonnement | ✅ PASSÉ |
| test_validation_champs_manquants | Validation champs requis | ✅ PASSÉ |
| test_valeurs_negatives | Gestion valeurs négatives | ✅ PASSÉ |

**Résultat initial:** 8/8 tests passent ✅

### 2. Introduction d'un Bug Volontaire

**Code Original (correct):**
```python
@app.get("/health")
def health():
    return {"status": "ok"}
```

**Code Modifié (bugué):**
```python
@app.get("/health")
def health():
    # 🔴 BUG VOLONTAIRE
    return {"status": "broken", "error": "API en maintenance"}
```

### 3. Impact sur les Tests

Après introduction du bug:

```
test_api_accessible                      ✅ PASSED
test_health_endpoint                     ❌ FAILED
test_predict_client_a_risque             ✅ PASSED
test_predict_client_fidele               ✅ PASSED
test_validation_age_invalide             ✅ PASSED
test_validation_abonnement_invalide      ✅ PASSED
test_validation_champs_manquants         ✅ PASSED
test_valeurs_negatives                   ✅ PASSED

📊 RÉSULTATS: 7 passés, 1 échec sur 8 tests
```

**Message d'erreur:**
```
AssertionError: Le statut doit être 'ok', reçu: 'broken'
⚠️  Le endpoint /health retourne un statut d'erreur!
```

---

## 🚫 Comportement du Pipeline CI/CD

### Étapes du Pipeline

1. **Build du code** ✅ SUCCÈS
2. **Installation des dépendances** ✅ SUCCÈS
3. **Exécution des tests** ❌ ÉCHEC
4. **Build Docker** 🚫 BLOQUÉ
5. **Déploiement** 🚫 BLOQUÉ

### Résultat Final

```
======================================================================
🚫 DÉPLOIEMENT BLOQUÉ!
======================================================================

📌 Raison:
   Le pipeline a détecté qu'un test critique a échoué.
   Le endpoint /health retourne 'broken' au lieu de 'ok'.

🛡️  Protection du pipeline:
   ✓ Empêche le déploiement de code bugué
   ✓ Protège la production contre les régressions
   ✓ Force la correction du bug avant tout déploiement

🔧 Actions requises:
   1. Corriger le code dans app.py (health endpoint)
   2. Relancer les tests localement
   3. Commit et push uniquement si tous les tests passent
```

---

## 📊 Workflow GitHub Actions Créé

Fichier: `.github/workflows/ci-cd-pipeline.yml`

### Structure du Pipeline

```yaml
jobs:
  test:        # Job 1: Tests automatiques
    - Checkout code
    - Install Python + deps
    - Start API
    - Run pytest
    ⚠️  SI ÉCHEC → ARRÊT DU PIPELINE
  
  build:       # Job 2: Build Docker (needs: test)
    - Build image
    - Test image
    - Push to registry
    ⚠️  NE S'EXÉCUTE QUE SI test RÉUSSIT
  
  deploy:      # Job 3: Déploiement (needs: test, build)
    - Deploy to production
    ⚠️  NE S'EXÉCUTE QUE SI test ET build RÉUSSISSENT
  
  notify-failure:  # Job 4: Notification d'échec
    - Alert team
    ⚠️  S'EXÉCUTE EN CAS D'ÉCHEC
```

### Dépendances entre Jobs

```
test (obligatoire)
  ↓
  ✅ SUCCÈS → build
              ↓
              ✅ SUCCÈS → deploy
  ❌ ÉCHEC → notify-failure
```

---

## 📚 Enseignements Clés

### 1. Les Tests Protègent la Production
- Un seul test qui échoue bloque tout le déploiement
- C'est **voulu**: mieux bloquer que déployer du code cassé
- Protection automatique contre les régressions

### 2. Le CI/CD Force la Qualité
- Impossible de bypasser les tests
- Tous les développeurs suivent les mêmes règles
- La qualité du code est garantie

### 3. Détection Précoce des Bugs
- Les bugs sont détectés **avant** la production
- Coût de correction minimal (pas encore déployé)
- Pas d'impact utilisateur

### 4. Culture DevOps
- Tests d'abord, déploiement ensuite
- Feedback immédiat sur la qualité du code
- Confiance dans le processus de déploiement

### 5. Documentation Vivante
- Les tests servent de spécification
- Ils documentent le comportement attendu
- Faciles à maintenir et comprendre

---

## 🔍 Analyse du Bug Introduit

### Impact du Changement

| Aspect | Avant | Après | Impact |
|--------|-------|-------|--------|
| Statut | "ok" | "broken" | ❌ Change le contrat API |
| Champ error | Absent | Présent | ❌ Structure différente |
| Monitoring | Fonctionne | Cassé | ❌ Alertes erronées |
| Health checks | ✅ | ❌ | ❌ Kubernetes pourrait redémarrer le pod |

### Conséquences si Déployé

1. **Monitoring:** Tous les health checks échoueraient
2. **Kubernetes/Docker:** Considérerait l'API comme down
3. **Load Balancer:** Retirerait l'API du pool
4. **Utilisateurs:** Service inaccessible
5. **Alertes:** Flood de notifications d'incidents

**→ Le pipeline nous a SAUVÉ d'un incident en production!**

---

## 💡 Bonnes Pratiques Démontrées

### 1. Tests Stricts
```python
# ❌ Mauvais: test trop permissif
assert "status" in data

# ✅ Bon: test strict avec valeur attendue
assert data["status"] == "ok", f"Reçu: '{data['status']}'"
```

### 2. Tests de Non-Régression
```python
# Vérifier qu'il n'y a PAS de champ 'error'
assert "error" not in data, "Ne devrait pas avoir d'erreur"
```

### 3. Messages d'Erreur Clairs
```python
assert data["churn"] == 1, \
    "Client avec faible ancienneté devrait être à risque"
```

### 4. Tests de Validation
- Données invalides doivent être rejetées
- Codes HTTP corrects (422 pour validation)
- Messages d'erreur informatifs

---

## 🛠️  Actions de Correction

### Pour Corriger le Bug

1. **Restaurer le code correct:**
```python
@app.get("/health")
def health():
    return {"status": "ok"}  # Retour au comportement attendu
```

2. **Relancer les tests localement:**
```bash
pytest test_api_pytest.py -v
```

3. **Vérifier que tous les tests passent:**
```
=============== 8 passed in 0.42s ===============
```

4. **Commit et push:**
```bash
git add app.py
git commit -m "fix: restaure le endpoint /health"
git push
```

5. **Le pipeline CI/CD reprend:**
   - Tests: ✅ 8/8 passés
   - Build: ✅ Image créée
   - Deploy: ✅ Déployé en production

---

## 📈 Métriques du Pipeline

### Temps d'Exécution (Estimé)

| Étape | Temps | Bloquant? |
|-------|-------|-----------|
| Build | ~30s | Non |
| Install deps | ~45s | Non |
| Start API | ~5s | Non |
| Run tests | ~1s | **OUI** |
| Build Docker | ~2min | Dépend tests |
| Deploy | ~1min | Dépend tout |
| **TOTAL** | **~4min** | |

### Coût/Bénéfice

**Sans Pipeline:**
- Bug déployé en production
- Temps de détection: heures/jours
- Temps de correction: heures
- Impact utilisateurs: élevé
- **Coût total: TRÈS ÉLEVÉ**

**Avec Pipeline:**
- Bug détecté avant déploiement
- Temps de détection: 1 minute
- Temps de correction: 10 minutes
- Impact utilisateurs: aucun
- **Coût total: MINIMAL**

---

## 🎓 Conclusion

Cette étape démontre l'importance cruciale des tests automatiques dans un pipeline CI/CD:

✅ **Protection:** Empêche le déploiement de code bugué  
✅ **Rapidité:** Détection immédiate des problèmes  
✅ **Confiance:** Déploiements sans stress  
✅ **Qualité:** Code testé et validé  
✅ **Documentation:** Les tests documentent le comportement attendu

**Message clé:** Un test qui échoue n'est PAS un problème - c'est le pipeline qui fait son travail en protégeant la production!

---

## 📁 Fichiers Créés

1. `test_api_pytest.py` - Suite de tests pytest complète
2. `.github/workflows/ci-cd-pipeline.yml` - Workflow GitHub Actions
3. `demonstration_test_casse.py` - Script de démonstration interactif
4. `RAPPORT_TP6_PARTIE_A_ETAPE_4.md` - Ce rapport

---

**🎯 TP6 - Partie A - Étape 4 : TERMINÉ ✅**

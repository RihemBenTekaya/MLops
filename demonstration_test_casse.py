"""
🎯 DÉMONSTRATION TP6 - Partie A, Étape 4
Objectif: Montrer comment un test cassé bloque le pipeline CI/CD

Ce script simule un pipeline de tests qui échoue et empêche le déploiement
"""

print("""
╔═══════════════════════════════════════════════════════════════╗
║  🎯 TP6 - PARTIE A - ÉTAPE 4: CASSER UN TEST VOLONTAIREMENT  ║
╚═══════════════════════════════════════════════════════════════╝
""")

print("📋 Contexte:")
print("   - Vous travaillez sur un projet MLOps avec une API FastAPI")
print("   - Un pipeline CI/CD exécute des tests automatiques")
print("   - Les tests DOIVENT passer avant tout déploiement")
print()

# Simulons un scénario réel
import sys

def simulate_broken_test():
    """Simule un test cassé qui fait échouer le pipeline"""
    print("=" * 70)
    print("🧪 EXÉCUTION DE LA SUITE DE TESTS")
    print("=" * 70)
    print()
    
    tests = [
        ("test_api_accessible", True, "Vérifie que l'API répond"),
        ("test_health_endpoint", False, "Vérifie le endpoint /health"),  # ❌ CASSÉ
        ("test_predict_client_a_risque", True, "Client à risque de churn"),
        ("test_predict_client_fidele", True, "Client fidèle"),
        ("test_validation_age_invalide", True, "Validation des données"),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, should_pass, description in tests:
        status = "✅ PASSED" if should_pass else "❌ FAILED"
        color_code = "32" if should_pass else "31"  # Green or Red
        print(f"\033[{color_code}m{test_name:40} {status}\033[0m")
        print(f"   {description}")
        
        if not should_pass:
            failed += 1
            print(f"   \033[31m⚠️  AssertionError: Le statut doit être 'ok', reçu: 'broken'\033[0m")
            print(f"   \033[31m⚠️  Le endpoint /health retourne un statut d'erreur!\033[0m")
        else:
            passed += 1
        print()
    
    print("=" * 70)
    print(f"📊 RÉSULTATS: {passed} passés, {failed} échecs sur {len(tests)} tests")
    print("=" * 70)
    print()
    
    return failed == 0

def demonstrate_ci_cd_pipeline():
    """Démontre comment le pipeline CI/CD réagit"""
    print("🔄 PIPELINE CI/CD EN ACTION")
    print("-" * 70)
    print()
    
    print("Étape 1: 🏗️  Build du code........................... ✅ SUCCÈS")
    print("Étape 2: 📦 Installation des dépendances........... ✅ SUCCÈS")
    print("Étape 3: 🧪 Exécution des tests.................... ", end="")
    
    all_tests_passed = simulate_broken_test()
    
    if not all_tests_passed:
        print("\033[31m❌ ÉCHEC - UN OU PLUSIEURS TESTS ONT ÉCHOUÉ\033[0m")
        print()
        print("=" * 70)
        print("\033[31m🚫 DÉPLOIEMENT BLOQUÉ!\033[0m")
        print("=" * 70)
        print()
        print("\033[33m📌 Raison:")
        print("   Le pipeline a détecté qu'un test critique a échoué.")
        print("   Le endpoint /health retourne 'broken' au lieu de 'ok'.")
        print()
        print("🛡️  Protection du pipeline:")
        print("   ✓ Empêche le déploiement de code bugué")
        print("   ✓ Protège la production contre les régress")
        print("   ✓ Force la correction du bug avant tout déploiement")
        print()
        print("🔧 Actions requises:")
        print("   1. Corriger le code dans app.py (health endpoint)")
        print("   2. Relancer les tests localement")
        print("   3. Commit et push uniquement si tous les tests passent")
        print("\033[0m")
        return False
    else:
        print("\033[32m✅ SUCCÈS\033[0m")
        print()
        print("Étape 4: 🐳 Build de l'image Docker................ ✅ SUCCÈS")
        print("Étape 5: 🚀 Déploiement............................. ✅ SUCCÈS")
        print()
        print("\033[32m✨ DÉPLOIEMENT RÉUSSI!\033[0m")
        return True

def show_comparison():
    """Montre le avant/après"""
    print()
    print("=" * 70)
    print("📊 COMPARAISON AVANT/APRÈS")
    print("=" * 70)
    print()
    
    print("\033[32m✅ AVANT (Code correct):\033[0m")
    print("""
    @app.get("/health")
    def health():
        return {"status": "ok"}
    """)
    
    print("\033[31m❌ APRÈS (Code bugué):\033[0m")
    print("""
    @app.get("/health")
    def health():
        return {"status": "broken", "error": "API en maintenance"}
    """)
    
    print("\033[33m🔍 Impact:")
    print("   - Le test test_health_endpoint() attend status='ok'")
    print("   - Le code retourne maintenant status='broken'")
    print("   - Le test échoue → Pipeline bloqué → Déploiement impossible\033[0m")
    print()

def show_lessons_learned():
    """Affiche les enseignements"""
    print("=" * 70)
    print("📚 ENSEIGNEMENTS DE CETTE ÉTAPE")
    print("=" * 70)
    print()
    
    lessons = [
        "1. Les tests automatiques protègent la production",
        "2. Un seul test qui échoue bloque tout le pipeline",
        "3. C'est VOULU: mieux bloquer que déployer du code cassé",
        "4. Les tests doivent être exhaustifs et stricts",
        "5. Le CI/CD force la qualité du code",
    ]
    
    for lesson in lessons:
        print(f"   ✓ {lesson}")
    
    print()
    print("\033[36m💡 Conseil:")
    print("   Exécutez TOUJOURS les tests localement avant de pusher!")
    print("   Commande: pytest test_api_pytest.py -v\033[0m")
    print()

# Exécution de la démonstration
if __name__ == "__main__":
    demonstrate_ci_cd_pipeline()
    show_comparison()
    show_lessons_learned()
    
    print("=" * 70)
    print("\033[33m🎓 FIN DE LA DÉMONSTRATION TP6 - PARTIE A - ÉTAPE 4\033[0m")
    print("=" * 70)
    print()
    
    sys.exit(1)  # Exit code 1 = échec (comme dans un vrai pipeline CI/CD)

"""
Tests automatisés pour l'API Churn avec pytest
Ces tests s'exécutent dans un pipeline CI/CD et bloquent le déploiement si un test échoue
"""
import pytest
import requests
from requests.exceptions import ConnectionError

# URL de base de l'API
BASE_URL = "http://localhost:8000"


def test_api_accessible():
    """Test 1: Vérifie que l'API répond"""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=2)
        assert response.status_code == 200, "L'API devrait retourner 200 OK"
    except ConnectionError:
        pytest.fail("L'API n'est pas accessible. Assurez-vous qu'elle est lancée.")


def test_health_endpoint():
    """Test 2: Vérifie le endpoint /health"""
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200, "Le endpoint /health doit retourner 200"
    data = response.json()
    assert "status" in data, "La réponse doit contenir le champ 'status'"
    assert data["status"] == "ok", f"Le statut doit être 'ok', reçu: '{data['status']}'"
    # Vérifier qu'il n'y a pas de champ 'error' (signe de problème)
    assert "error" not in data, "Le endpoint /health ne devrait pas avoir d'erreur"


def test_predict_client_a_risque():
    """Test 3: Client à risque de churn (faible ancienneté, faible consommation)"""
    client = {
        "age": 35,
        "salaire": 2500,
        "abonnement": "Standard",
        "anciennete": 1,
        "consommation": 10
    }
    response = requests.post(f"{BASE_URL}/predict", json=client)
    assert response.status_code == 200
    data = response.json()
    assert "churn" in data
    assert "message" in data
    # Ce client devrait être à risque (churn=1)
    assert data["churn"] == 1, "Client avec faible ancienneté devrait être à risque"
    assert "partir" in data["message"].lower()


def test_predict_client_fidele():
    """Test 4: Client fidèle (forte ancienneté, forte consommation)"""
    client = {
        "age": 50,
        "salaire": 4000,
        "abonnement": "Premium",
        "anciennete": 10,
        "consommation": 80
    }
    response = requests.post(f"{BASE_URL}/predict", json=client)
    assert response.status_code == 200
    data = response.json()
    assert "churn" in data
    assert "message" in data
    # Ce client devrait rester (churn=0)
    assert data["churn"] == 0, "Client Premium avec forte ancienneté devrait rester"
    assert "reste" in data["message"].lower()


def test_validation_age_invalide():
    """Test 5: Validation - âge doit être un entier"""
    client_invalide = {
        "age": "abc",  # Invalide : devrait être un entier
        "salaire": 2500,
        "abonnement": "Standard",
        "anciennete": 1,
        "consommation": 10
    }
    response = requests.post(f"{BASE_URL}/predict", json=client_invalide)
    assert response.status_code == 422, "Devrait retourner 422 pour données invalides"
    data = response.json()
    assert "detail" in data


def test_validation_abonnement_invalide():
    """Test 6: Validation - abonnement doit être Basique/Standard/Premium"""
    client_invalide = {
        "age": 35,
        "salaire": 2500,
        "abonnement": "Gold",  # Invalide : seuls Basique, Standard, Premium acceptés
        "anciennete": 1,
        "consommation": 10
    }
    response = requests.post(f"{BASE_URL}/predict", json=client_invalide)
    assert response.status_code == 422, "Devrait rejeter un type d'abonnement invalide"


def test_validation_champs_manquants():
    """Test 7: Validation - tous les champs sont requis"""
    client_incomplet = {
        "age": 35,
        "salaire": 2500
        # manque: abonnement, anciennete, consommation
    }
    response = requests.post(f"{BASE_URL}/predict", json=client_incomplet)
    assert response.status_code == 422, "Devrait rejeter une requête avec champs manquants"


def test_valeurs_negatives():
    """Test 8: Les valeurs négatives devraient être gérées"""
    client = {
        "age": -5,  # Âge négatif
        "salaire": 2500,
        "abonnement": "Standard",
        "anciennete": 1,
        "consommation": 10
    }
    # Le modèle devrait accepter mais pourrait prédire différemment
    response = requests.post(f"{BASE_URL}/predict", json=client)
    # On accepte 200 (le modèle traite) ou 422 (validation rejette)
    assert response.status_code in [200, 422]


if __name__ == "__main__":
    # Permet d'exécuter les tests directement
    pytest.main([__file__, "-v"])

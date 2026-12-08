
import requests

url = "http://127.0.0.1:8002/incidents"

try:
    reponse = requests.get(url, timeout=10)
    reponse.raise_for_status()

    donnees = reponse.json()

    print("===== RAPPORT DEVOPS =====")
    print("Statut :", donnees["statut"])
    print("Erreurs :", donnees["erreurs"])
    print("Avertissements :", donnees["avertissements"])
    print("Informations :", donnees["informations"])

    print("\nListe des incidents :")

    for incident in donnees["incidents"]:
        print("-", incident)
    if donnees["statut"] == "CRITIQUE":
        print("ALERTE : Intervention DevOps nécessaire !")
    else:
        print("Système opérationnel.")
except requests.exceptions.RequestException as erreur:
    print("Erreur de connexion à l'API :", erreur)

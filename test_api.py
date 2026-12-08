
import requests

url = "https://jsonplaceholder.typicode.com/todos/2"

try:
    print("Connexion à l'API...")

    reponse = requests.get(url, timeout=10)

    reponse.raise_for_status()

    donnees = reponse.json()

    print("=== REPONSE API ===")
    print("Code HTTP :", reponse.status_code)
    print("Utilisateur :", donnees["userId"])
    print("ID :", donnees["id"])
    print("Titre :", donnees["title"])
    print("Terminé :", donnees["completed"])

except requests.exceptions.RequestException as erreur:
    print("ERREUR HTTP :", erreur)

except ValueError:
    print("ERREUR : réponse JSON invalide")

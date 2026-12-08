
import requests

url = "http://127.0.0.1:11434/api/generate"

donnees = {
    "model": "llama3.2:3b",
    "prompt": (
        "Tu es un expert DevOps. "
        "Explique simplement cet incident Kubernetes "
        "et propose deux vérifications : "
        "ERROR Kubernetes pod CrashLoopBackOff"
    ),
    "stream": False
}

try:
    print("Analyse IA en cours...")

    reponse = requests.post(
        url,
        json=donnees,
        timeout=120
    )

    reponse.raise_for_status()

    resultat = reponse.json()

    print("\n=== ANALYSE IA DEVOPS ===")
    print(resultat["response"])

except requests.exceptions.RequestException as erreur:
    print("Erreur de connexion Ollama :", erreur)

except (ValueError, KeyError) as erreur:
    print("Erreur de réponse IA :", erreur)

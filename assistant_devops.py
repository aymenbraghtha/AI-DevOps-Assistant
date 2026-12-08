
import requests
from pathlib import Path
from datetime import datetime

URL_API = "http://127.0.0.1:8002"

DOSSIER = Path(__file__).resolve().parent
DOSSIER_RAPPORTS = DOSSIER / "rapports"


def recuperer_analyse():
    reponse = requests.get(
        f"{URL_API}/ai/analyze",
        timeout=360
    )

    reponse.raise_for_status()

    return reponse.json()


def sauvegarder_rapport(donnees):
    DOSSIER_RAPPORTS.mkdir(exist_ok=True)

    date = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    fichier = DOSSIER_RAPPORTS / f"rapport_{date}.md"

    contenu = "# Rapport AI DevOps Assistant\n\n"
    contenu += f"Date : {date}\n\n"
    contenu += f"Statut : {donnees['statut']}\n\n"

    contenu += "## Incidents detectes\n\n"

    for incident in donnees["incidents"]:
        contenu += f"- {incident}\n"

    contenu += "\n## Analyse intelligente\n\n"
    contenu += donnees["analyse_ia"]

    fichier.write_text(contenu, encoding="utf-8")

    return fichier


def main():
    print("===== AI DEVOPS ASSISTANT =====")
    print("Analyse des incidents en cours...")

    try:
        donnees = recuperer_analyse()

        print("Statut :", donnees["statut"])
        print("Incidents :", len(donnees["incidents"]))

        fichier = sauvegarder_rapport(donnees)

        print("\nRapport genere avec succes !")
        print("Fichier :", fichier)

        if donnees["statut"] == "CRITIQUE":
            print("ALERTE : Intervention DevOps necessaire !")

        if donnees["incidents"]:
            analyse = donnees["analyse_ia"].strip().rstrip(".* ").strip()

            if not analyse.endswith("FIN DU RAPPORT"):
                print("ATTENTION : Rapport potentiellement incomplet.")

    except requests.exceptions.RequestException as erreur:
        print("Erreur de communication :", erreur)

    except (KeyError, ValueError, TypeError) as erreur:
        print("Reponse API invalide :", erreur)

    except OSError as erreur:
        print("Erreur de sauvegarde :", erreur)


if __name__ == "__main__":
    main()

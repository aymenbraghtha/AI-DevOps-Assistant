
import re

def analyser_logs(nom_fichier):

    erreurs = 0
    avertissements = 0
    informations = 0
    incidents = []

    try:
        with open(nom_fichier, "r", encoding="utf-8") as fichier:

            for ligne in fichier:
                ligne = ligne.strip()

                if re.search(r"\bERROR\b", ligne, re.IGNORECASE):
                    erreurs += 1
                    incidents.append(ligne)

                elif re.search(r"\bWARNING\b", ligne, re.IGNORECASE):
                    avertissements += 1

                elif re.search(r"\bINFO\b", ligne, re.IGNORECASE):
                    informations += 1

    except FileNotFoundError:
        print("ERREUR : fichier introuvable")
        return

    except PermissionError:
        print("ERREUR : accès refusé")
        return

    statut = "CRITIQUE" if erreurs > 0 else "OK"

    rapport = (
        "=== RAPPORT DEVOPS ===\n"
        f"Erreurs : {erreurs}\n"
        f"Avertissements : {avertissements}\n"
        f"Informations : {informations}\n"
        f"STATUT : {statut}\n"
        "\n=== INCIDENTS DETECTES ===\n"
    )

    for incident in incidents:
        rapport += incident + "\n"

    print(rapport)

    try:
        with open("rapport_incidents.txt", "w", encoding="utf-8") as fichier:
            fichier.write(rapport)

        print("Rapport enregistré avec succès !")

    except OSError as erreur:
        print("Erreur lors de l'enregistrement :", erreur)


analyser_logs("linux.log")

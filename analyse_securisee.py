
import re

def analyser_logs(nom_fichier):
    erreurs = 0
    avertissements = 0
    informations = 0

    try:
        with open(nom_fichier, "r", encoding="utf-8") as fichier:
            for ligne in fichier:

                if re.search(r"\bERROR\b", ligne, re.IGNORECASE):
                    erreurs += 1

                elif re.search(r"\bWARNING\b", ligne, re.IGNORECASE):
                    avertissements += 1

                elif re.search(r"\bINFO\b", ligne, re.IGNORECASE):
                    informations += 1

    except FileNotFoundError:
        print("ERREUR : fichier introuvable :", nom_fichier)
        return

    except PermissionError:
        print("ERREUR : accès au fichier refusé")
        return

    print("=== Analyse sécurisée des logs ===")
    print("Erreurs :", erreurs)
    print("Avertissements :", avertissements)
    print("Informations :", informations)

    if erreurs > 0:
        print("STATUT : CRITIQUE")
    else:
        print("STATUT : OK")


analyser_logs("linux.log")

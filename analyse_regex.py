
import re

erreurs = 0
avertissements = 0
informations = 0

with open("linux.log", "r", encoding="utf-8") as fichier:

    for ligne in fichier:

        if re.search(r"\bERROR\b", ligne, re.IGNORECASE):
            erreurs += 1
            print("Erreur détectée :", ligne.strip())

        elif re.search(r"\bWARNING\b", ligne, re.IGNORECASE):
            avertissements += 1

        elif re.search(r"\bINFO\b", ligne, re.IGNORECASE):
            informations += 1

print("\n=== Analyse Regex ===")
print("Erreurs :", erreurs)
print("Avertissements :", avertissements)
print("Informations :", informations)

if erreurs > 0:
    print("STATUT : CRITIQUE")
else:
    print("STATUT : OK")

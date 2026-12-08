
erreurs = 0
avertissements = 0
informations = 0

with open("linux.log", "r", encoding="utf-8") as fichier:
    for ligne in fichier:

        if "ERROR" in ligne:
            erreurs += 1

        elif "WARNING" in ligne:
            avertissements += 1

        elif "INFO" in ligne:
            informations += 1

print("=== Analyse des logs Linux ===")
print("Erreurs :", erreurs)
print("Avertissements :", avertissements)
print("Informations :", informations)

if erreurs > 0:
    print("STATUT : CRITIQUE")
else:
    print("STATUT : OK")

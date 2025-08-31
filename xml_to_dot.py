import os
import re

#POUR TOUT LES FICHIERS
def choisir_type_probleme(): #validée
    print("Quel est le type de problème ?")
    print("1) Traversée")
    print("2) Contenants")
    print("3) Trajets avec coûts")
    choix = None
    while choix not in ['1', '2', '3']:
        choix = input("Entrez le numéro correspondant au type de problème (1, 2 ou 3) : ")
    return int(choix)

def nettoyer_nom(nom): #validée
    nom = nom.replace(" ", "_") #remplace les espaces par des underscores et supprime les caractères non valides
    nom = re.sub(r'[^a-zA-Z0-9_-]', '', nom) #autoriser lettres, chiffres, tirets et underscores uniquement
    return nom

def demander_nom_programme(): #pour le fichier .dot
    while True:
        nom = input("Entrez le nom de votre programme (sans extension) : ").strip()
        if not nom:
            print("Le nom ne peut pas être vide. Veuillez réessayer.")
            continue
        nom = nettoyer_nom(nom)
        if not nom:
            print("Le nom est invalide après nettoyage. Veuillez choisir un autre nom.")
            continue
        nom_fichier = f"{nom}.dot"
        if os.path.exists(nom_fichier):
            print(f"Le fichier {nom_fichier} existe déjà. Veuillez choisir un autre nom.")
            continue
        print(f"Nom de fichier valide : {nom_fichier}")
        return nom

def demander_fichier(): #on trouve le fichier .xml à traiter
    while True:
        nom_fichier = input("Entrez le nom du fichier à traiter (avec extension) : ").strip()
        if not nom_fichier:
            print("Le nom ne peut pas être vide. Veuillez réessayer.")
            continue
        if not os.path.isfile(nom_fichier):
            print(f"Le fichier '{nom_fichier}' n'existe pas dans le répertoire {os.getcwd()}.")
            continue
        if not nom_fichier.lower().endswith(".xml"):
            print(f"Le fichier '{nom_fichier}' n'est pas un fichier XML. Veuillez entrer un fichier .xml.")
            continue
        print(f"Le fichier {nom_fichier} a été trouvé.")
        return nom_fichier


#EXCLUSIF A CONTENANTS
def extraire_variables_contenants(fichier_xml):
    variables_contenants = {}
    dans_variables = False

    with open(fichier_xml, 'r', encoding='utf-8') as f:
        lignes = f.readlines()

    for ligne in lignes:
        ligne = ligne.strip()
        if '<variables>' in ligne:
            dans_variables = True
            continue
        if '</variables>' in ligne:
            break
        if dans_variables:
            if ligne.startswith('<var') and 'type="int extensional"' in ligne:
                match_id = re.search(r'id="([^"]+)"', ligne)
                valeurs = re.findall(r'>(.+?)<', ligne)
                if match_id and valeurs:
                    id_var = match_id.group(1)
                    domaine = valeurs[0].strip().split()
                    variables_contenants[id_var] = domaine

    print("Variables pour les contenants :", variables_contenants)
    return variables_contenants

import re

def extraire_ordre_variables_contenants(fichier_xml, variables_contenants):
    ordre_variables = []
    lettres_cotees_premiere_moitie = []
    lettres_cotees_deuxieme_moitie = []
    with open(fichier_xml, 'r', encoding='utf-8') as f:
        lignes = [ligne.strip() for ligne in f.readlines()]
    
    # Filtrage des lignes <var id="..."> mais pas celles avec 'extensional'
    lignes_var = [ligne for ligne in lignes if ligne.startswith('<var id="') and '>' in ligne and 'extensional' not in ligne]
    
    taille = len(lignes_var) // 2
    premiere_moitie = lignes_var[:taille]
    deuxieme_moitie = lignes_var[taille:]
    
    for i, ligne in enumerate(premiere_moitie):
        match = re.search(r'id="([^"]+)"', ligne)
        if match:
            id_var = match.group(1)
            trouve = False
            for var in variables_contenants.keys():
                if var in id_var:
                    lettre_cote = id_var.replace(var, "")
                    lettres_cotees_premiere_moitie.append(lettre_cote)
                    ordre_variables.append(var)
                    trouve = True
                    break
            if not trouve:
                raise ValueError(f"Erreur : La variable '{id_var}' ne correspond à aucune des entités du dictionnaire {list(variables_contenants.keys())}.")
    for i, ligne in enumerate(deuxieme_moitie):
        match = re.search(r'id="([^"]+)"', ligne)
        if match:
            id_var = match.group(1)
            trouve = False
            for var in variables_contenants.keys():
                if var in id_var:
                    lettre_cote = id_var.replace(var, "")
                    lettres_cotees_deuxieme_moitie.append(lettre_cote)
                    ordre_variables.append(var)
                    trouve = True
                    break
            if not trouve:
                raise ValueError(f"Erreur : La variable '{id_var}' ne correspond à aucune des entités du dictionnaire {list(variables_contenants.keys())}.")
    
    if len(set(lettres_cotees_premiere_moitie)) != 1:
        raise ValueError(f"Erreur : Les lettres des côtés dans la première moitié ne sont pas identiques : {lettres_cotees_premiere_moitie}")
    if len(set(lettres_cotees_deuxieme_moitie)) != 1:
        raise ValueError(f"Erreur : Les lettres des côtés dans la deuxième moitié ne sont pas identiques : {lettres_cotees_deuxieme_moitie}")
    
    print("Ordre des variables (contenants) :", ordre_variables)
    return ordre_variables


def extraire_etats_variables_contenants(fichier_xml, variables_contenants, ordre_variables_contenants):
    etats_variables_contenants = {}
    taille_variables = len(variables_contenants)
    if taille_variables < 1:
        raise ValueError("Erreur : le dictionnaire des variables est vide ou invalide.")
    dans_valmatrix = False
    erreurs = []
    with open(fichier_xml, 'r', encoding='utf-8') as f:
        lignes = [ligne.strip() for ligne in f.readlines()]
    for ligne in lignes:
        if '<valmatrix id="transitions">' in ligne:
            dans_valmatrix = True
            continue
        if '</valmatrix>' in ligne:
            break
        if dans_valmatrix and ligne.startswith('<data>') and ligne.endswith('</data>'):
            contenu = ligne.replace('<data>', '').replace('</data>', '').strip()
            chiffres = contenu.split()
            i = -1
            index = 0
            while index < len(chiffres):
                i += 1
                if i >= taille_variables:
                    i = 0  #réinitialiser l’indice pour la nouvelle transition
                variable_courante = ordre_variables_contenants[i]
                valeurs_autorisees = variables_contenants.get(variable_courante, [])
                #vérification de la valeur
                valeur = chiffres[index]
                if valeur not in valeurs_autorisees:
                    erreurs.append(f"Valeur '{valeur}' non autorisée pour la variable '{variable_courante}'. Valeurs autorisées : {valeurs_autorisees}")
                index += 1
            #création des clés/valeurs comme avant
            index = 0
            while index + taille_variables <= len(chiffres):
                cle = " ".join(chiffres[index:index+taille_variables])
                valeur = "(" + "/".join(chiffres[index:index+taille_variables]) + ")"
                etats_variables_contenants[cle] = valeur
                index += taille_variables
    if erreurs:
        print("Problèmes détectés dans le fichier XML :")
        for e in erreurs:
            print("  -", e)
    else:
        print("Aucun problème détecté dans les valeurs des variables.")

    print("\nÉtats des variables (contenants) :")
    for k, v in etats_variables_contenants.items():
        print(f"{k} : {v}")

    return etats_variables_contenants

#EXCLUSIF A TRAVERSEE
def extraire_variables_traversee(fichier_xml): #validée
    variables_traversee = []
    erreurs = []
    dans_variables = False
    with open(fichier_xml, 'r', encoding='utf-8') as f:
        lignes = f.readlines()
    for ligne in lignes:
        ligne = ligne.strip()
        if '<variables>' in ligne:
            dans_variables = True
            continue
        if '</variables>' in ligne:
            break
        if dans_variables:
            if ligne.startswith('<var') and 'type="int extensional"' in ligne:
                match = re.search(r'id="([^"]+)"', ligne)
                valeurs = re.findall(r'>(.+?)<', ligne)
                if match and valeurs:
                    id_var = match.group(1)
                    valeurs = valeurs[0].strip()
                    if valeurs != "0 1":
                        erreurs.append(f"La variable {id_var} n'a pas pour domaine '0 1' mais '{valeurs}'")
                    else:
                        variables_traversee.append(id_var)
    if erreurs:
        print("Ce n'est pas une traversée :")
        for e in erreurs:
            print("  -", e)
        return None
    else:
        print("Variables de traversée :", variables_traversee)
        return variables_traversee

def extraire_ordre_variables_traversee(fichier_xml, variables):
    ordre_variables = []
    with open(fichier_xml, 'r', encoding='utf-8') as f:
        lignes = f.readlines()
    var_lines = []
    inside = False
    for ligne in lignes:
        ligne = ligne.strip()
        if '<variables>' in ligne:
            inside = True
            continue
        if '</variables>' in ligne:
            break
        if inside and ligne.startswith('<var'):
            var_lines.append(ligne)
    taille_variables = len(variables)
    if len(var_lines) < 2 * taille_variables:
        print("Erreur : pas assez de lignes de variables.")
        return []
    def verifier_bloc(bloc): #vérification des préfixes et des valeurs pour les deux moitiés
        prefixe = None
        valeurs = set()
        for ligne in bloc:
            match = re.search(r'id="([^"]+)"', ligne)
            val = re.findall(r'>(.+?)<', ligne)
            if match and val:
                id_var = match.group(1)
                val_num = val[0].strip()
                if not prefixe:
                    prefixe = id_var[0]
                elif id_var[0] != prefixe:
                    print(f"Incohérence dans le préfixe des id : trouvé {id_var[0]} au lieu de {prefixe}")
                    return None, None
                valeurs.add(val_num)
        return prefixe, valeurs
    prefixe1, valeurs1 = verifier_bloc(var_lines[:taille_variables])
    prefixe2, valeurs2 = verifier_bloc(var_lines[taille_variables:2*taille_variables])
    if not prefixe1 or not prefixe2:
        print("Erreur dans la détection des préfixes.")
        return []
    if len(valeurs1) != 1 or len(valeurs2) != 1:
        print("Les valeurs des deux côtés ne sont pas homogènes (pas un seul 0/1).")
        return []
    print(f"Côtés détectés : '{prefixe1}' et '{prefixe2}'.")
    for ligne in var_lines: #construction de l'ordre des variables
        match = re.search(r'id="([^"]+)"', ligne)
        if match:
            id_var = match.group(1)
            for var in variables:
                if var in id_var:
                    entite = id_var.replace(var, '').replace(prefixe1, '').replace(prefixe2, '')
                    if not entite:
                        entite = var
                    ordre_variables.append(entite)
                    break
    print("Ordre des variables :", ordre_variables)
    return ordre_variables

def extraire_etats_variables_traversee(fichier_xml, variables, ordre_variables):
    etats_variables = {}
    dans_valmatrix = False
    with open(fichier_xml, 'r', encoding='utf-8') as f:
        lignes = f.readlines()
    
    for ligne in lignes:
        ligne = ligne.strip()
        if '<valmatrix id="transitions">' in ligne:
            dans_valmatrix = True
            continue
        if '</valmatrix>' in ligne:
            break
        if dans_valmatrix and ligne.startswith('<data>') and ligne.endswith('</data>'):
            contenu = ligne.replace('<data>', '').replace('</data>', '').strip()
            chiffres = contenu.split()
            taille_variables = len(variables)
            # Clé 1
            cle1_liste = chiffres[0:taille_variables]
            cle1 = " ".join(cle1_liste)
            a1, b1 = "", ""
            for i, bit in enumerate(cle1_liste):
                if bit == "0":
                    a1 += ordre_variables[i]
                else:
                    b1 += ordre_variables[i]
            if not a1:
                a1 = "0"
            if not b1:
                b1 = "0"
            etats_variables[cle1] = f"({a1}/{b1})"
            #clé 2
            cle2_liste = chiffres[taille_variables:2*taille_variables]
            cle2 = " ".join(cle2_liste)
            a2, b2 = "", ""
            for i, bit in enumerate(cle2_liste):
                if bit == "0":
                    a2 += ordre_variables[i + taille_variables]
                else:
                    b2 += ordre_variables[i + taille_variables]
            if not a2:
                a2 = "0"
            if not b2:
                b2 = "0"
            etats_variables[cle2] = f"({a2}/{b2})"

    print("États des variables :")
    for k, v in etats_variables.items():
        print(f"{k} : {v}")
    return etats_variables

#pour tout le monde c:
def generer_etats_dot(etats_variables):
    etats_dot = ""
    for i, valeur in enumerate(etats_variables.values(), start=1):
        etats_dot += f'{i} [label="{valeur}", color=lightblue]\n'
    return etats_dot

def generer_transitions_dot(fichier_xml, etats_variables):
    transitions_dot = ""
    index_etats = {cle: i for i, cle in enumerate(etats_variables.keys(), start=1)}
    dans_valmatrix = False
    with open(fichier_xml, 'r', encoding='utf-8') as f:
        lignes = f.readlines()
    for ligne in lignes:
        ligne = ligne.strip()
        if '<valmatrix id="transitions">' in ligne:
            dans_valmatrix = True
            continue
        if '</valmatrix>' in ligne:
            break
        if dans_valmatrix and ligne.startswith('<data>') and ligne.endswith('</data>'):
            chiffres = ligne.replace('<data>', '').replace('</data>', '').strip().split()
            taille = len(chiffres) // 2
            cle_depart = " ".join(chiffres[:taille])
            cle_arrivee = " ".join(chiffres[taille:])
            i = index_etats[cle_depart]
            j = index_etats[cle_arrivee]
            transitions_dot += f"{i} -> {j} [color=lightgreen]\n"
    return transitions_dot

def creer_fichier_dot(nom_programme, transition_dot, etats_dot): #en cours
    chemin_dot = f"{nom_programme}.dot"
    with open(chemin_dot, 'w') as fichier:
        fichier.write("digraph G {\n")
        fichier.write('graph [nodesep="0.3", ranksep="0.3",fontsize=12]\n')
        fichier.write("node [shape=circle,fixedsize=true,width=.7,height=.3,fontsize=12]\n")
        fichier.write("edge [arrowsize=1]\n")
        fichier.write(transition_dot)
        fichier.write("\n\n")
        fichier.write(etats_dot)
        fichier.write("\n}\n")
    print(f"Le fichier {chemin_dot} a été créé dans {os.getcwd()}.")
    return chemin_dot

def main():
    type_probleme = choisir_type_probleme()
    nom_programme = demander_nom_programme()
    fichier_xml = demander_fichier()
    if type_probleme == 1 :
        variables = extraire_variables_traversee(fichier_xml) #tableau
        ordre_variables = extraire_ordre_variables_traversee(fichier_xml, variables) #tableau
        etats_variables = extraire_etats_variables_traversee(fichier_xml, variables, ordre_variables) #dictionnaire
        etats_dot = generer_etats_dot(etats_variables) #à la fin, c'est l'initialisation des états
        transitions_dot = generer_transitions_dot(fichier_xml, etats_variables)
        chemin_dot = creer_fichier_dot(nom_programme, transitions_dot, etats_dot)
    if type_probleme == 2 : 
        variables = extraire_variables_contenants(fichier_xml) #dictionnaire
        ordre_variables = extraire_ordre_variables_contenants(fichier_xml, variables) #tableau
        etats_variables = extraire_etats_variables_contenants(fichier_xml, variables, ordre_variables) #dictionnaire
        etats_dot = generer_etats_dot(etats_variables) #à la fin, c'est l'initialisation des états
        transitions_dot = generer_transitions_dot(fichier_xml, etats_variables)
        chemin_dot = creer_fichier_dot(nom_programme, transitions_dot, etats_dot)
    else :
        return "En cours d'acheminement..."
    
    print("\nRésumé :\n")
    print(f"Type de problème : {type_probleme}\n")
    print(f"Nom du programme .dot que nous allons créer : {nom_programme}\n")
    print(f"A partir du fichier : {fichier_xml}\n")
    print(f"Fichier .dot créé : {chemin_dot}\n")
    print(f"Ecriture du code terminée.\n")

if __name__ == "__main__":
    main()
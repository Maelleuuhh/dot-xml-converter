import os
import re

# --- Choix du type de problème ---
def choisir_type_probleme(): 
    print("Quel est le type de problème ?")
    print("1) Traversée")
    print("2) Contenants")
    print("3) Trajets avec coûts")
    choix = None
    while choix not in ['1', '2', '3']:
        choix = input("Entrez le numéro correspondant au type de problème (1, 2 ou 3) : ").strip()
    return int(choix)

def nettoyer_nom(nom):  
    nom = nom.replace(" ", "_")
    nom = re.sub(r'[^a-zA-Z0-9_-]', '', nom)
    return nom

def demander_nom_programme():  # pour le fichier .xml
    while True:
        nom = input("Entrez le nom de votre programme (sans extension) : ").strip()
        if not nom:
            print("Le nom ne peut pas être vide. Veuillez réessayer.")
            continue
        nom = nettoyer_nom(nom)
        if not nom:
            print("Le nom est invalide après nettoyage. Veuillez choisir un autre nom.")
            continue
        nom_fichier = f"{nom}.xml" 
        if os.path.exists(nom_fichier):
            print(f"Le fichier {nom_fichier} existe déjà. Veuillez choisir un autre nom.")
            continue
        print(f"Nom de fichier valide : {nom_fichier}")
        return nom_fichier

def demander_fichier():
    while True:
        nom_fichier = input("Entrez le nom du fichier à traiter (avec extension .dot) : ").strip()
        if not nom_fichier:
            print("Le nom ne peut pas être vide. Veuillez réessayer.")
            continue
        if not os.path.isfile(nom_fichier):
            print(f"Le fichier '{nom_fichier}' n'existe pas dans le répertoire {os.getcwd()}.")
            continue
        if not nom_fichier.lower().endswith(".dot"):
            print(f"Le fichier '{nom_fichier}' n'est pas un fichier DOT. Veuillez entrer un fichier .dot.")
            continue
        print(f"Le fichier {nom_fichier} a été trouvé.")
        return nom_fichier

def extraire_numeros_et_variables(fichier_dot):
    numeros = []
    variables = []
    with open(fichier_dot, 'r', encoding='utf-8') as f:
        for ligne in f:
            ligne = ligne.strip()
            if 'label=' in ligne:
                numero_match = re.match(r'(\d+)\s*\[', ligne)
                if numero_match:
                    numeros.append(numero_match.group(1))
                else:
                    print(f"Attention : pas de numéro trouvé dans la ligne : {ligne}")
                label_match = re.search(r'label\s*=\s*"(.*?)"', ligne)
                if label_match:
                    variables.append(label_match.group(1))
                else:
                    print(f"Attention : pas de label trouvé dans la ligne : {ligne}")
    return numeros, variables

# --- Partie Traversée ---

def creer_dictionnaire_traversee(variables):
    dico = {}
    taille_attendue = None
    for var in variables:
        valeur = []
        apres_slash = False
        for c in var:
            if c == '/':
                apres_slash = True
            elif c in ['0', 'Ø']:
                continue
            else:
                if apres_slash:
                    valeur.append('0')
                else:
                    valeur.append('1')
        dico[var] = ' '.join(valeur)
        if taille_attendue is None:
            taille_attendue = len(valeur)
        elif len(valeur) != taille_attendue:
            raise ValueError(f"Incohérence dans la taille des valeurs : '{var}' a une taille différente ({len(valeur)}) des autres ({taille_attendue}).")
    return dico

def generer_variables_traversee(dico):
    cles_interessantes = [cle for cle in dico.keys() if '/' in cle or '0' in cle or 'Ø' in cle]
    if len(cles_interessantes) < 1:
        raise ValueError("Erreur : Il faut au moins une clé intéressante pour déterminer l'ordre.")
    cle_analyse = cles_interessantes[0]
    ordre = re.sub(r'[0/Ø]', '', cle_analyse)
    lettres = list(ordre)
    if not lettres:
        raise ValueError("Erreur : Impossible d'extraire des lettres d'entités valides.")
    lignes = []
    for lettre in lettres:
        lignes.append(f'<var id="i{lettre}">1</var>')
    for lettre in lettres:
        lignes.append(f'<var id="f{lettre}">0</var>')
    for lettre in lettres:
        lignes.append(f'<var id="{lettre}" type="int extensional">0 1</var>')
    etats = ' '.join(lettres)
    lignes.append(f'<vararray id="state">{etats}</vararray>')
    initial = ' '.join([f'i{lettre}' for lettre in lettres])
    lignes.append(f'<vararray id="initial">{initial}</vararray>')
    final = ' '.join([f'f{lettre}' for lettre in lettres])
    lignes.append(f'<vararray id="final">{final}</vararray>')
    return lignes

def extraire_liaisons_traversee_v2(fichier_dot, fichier_xml, dico_variables, dict_numero_vers_label):
    with open(fichier_dot, 'r', encoding='utf-8') as f:
        lignes_dot = [ligne.strip() for ligne in f.readlines()]

    liaisons = []
    for ligne in lignes_dot:
        if '->' in ligne:
            match = re.search(r'(\w+)\s*->\s*(\w+)', ligne)
            if match:
                a = match.group(1)
                b = match.group(2)
                liaisons.append((a, b))

    with open(fichier_xml, 'a', encoding='utf-8') as f_xml:
        f_xml.write('\n  <valmatrix id="transitions">\n')
        for a, b in liaisons:
            if a not in dict_numero_vers_label or b not in dict_numero_vers_label:
                raise ValueError(f"Erreur : numéro '{a}' ou '{b}' absent dans la correspondance numéro->label.")
            label_a = dict_numero_vers_label[a]
            label_b = dict_numero_vers_label[b]
            valeur_a = dico_variables.get(label_a, '').replace('"', '')
            valeur_b = dico_variables.get(label_b, '').replace('"', '')
            if not valeur_a or not valeur_b:
                raise ValueError(f"Erreur : valeur manquante pour '{label_a}' ou '{label_b}' dans le dictionnaire.")
            ligne_data = f'    <data>{valeur_a} {valeur_b}</data>\n'
            f_xml.write(ligne_data)
        f_xml.write('  </valmatrix>\n')

# --- Partie Contenants ---

def parser_etats_contenants(label):
    # Exemple : "5/0" => [5,0]
    # Peut gérer plusieurs seaux comme "5/0/3" => [5,0,3]
    parties = label.split('/')
    etats = []
    for p in parties:
        try:
            etats.append(int(p))
        except ValueError:
            # Par sécurité si entrée invalide
            etats.append(0)
    return etats

def generer_valeurs_etats_contenants(variables):
    # On veut extraire toutes les valeurs max par seau
    # Pour cela, on regarde tous les labels, on décompose en listes d'entiers
    nb_seaux = None
    valeurs_par_seau = []

    for label in variables:
        etats = parser_etats_contenants(label)
        if nb_seaux is None:
            nb_seaux = len(etats)
            valeurs_par_seau = [set() for _ in range(nb_seaux)]
        elif len(etats) != nb_seaux:
            raise ValueError(f"État avec nombre de seaux différent : {label}")
        for i, val in enumerate(etats):
            valeurs_par_seau[i].add(val)

    # Tri des valeurs possibles par seau
    valeurs_par_seau = [sorted(list(vals)) for vals in valeurs_par_seau]
    return nb_seaux, valeurs_par_seau

def generer_variables_contenants(variables):
    nb_seaux, valeurs_par_seau = generer_valeurs_etats_contenants(variables)
    lignes = []

    # Variables initiales (iX), finales (fX), domaine (X)
    for i in range(nb_seaux):
        lignes.append(f'<var id="iS{i}">0</var>')  # on met 0 par défaut, à adapter si besoin
    for i in range(nb_seaux):
        lignes.append(f'<var id="fS{i}">0</var>')  # idem
    for i in range(nb_seaux):
        domain = ' '.join(str(v) for v in valeurs_par_seau[i])
        lignes.append(f'<var id="S{i}" type="int extensional">{domain}</var>')

    # Vararray
    etats = ' '.join(f'S{i}' for i in range(nb_seaux))
    lignes.append(f'<vararray id="state">{etats}</vararray>')
    initial = ' '.join(f'iS{i}' for i in range(nb_seaux))
    lignes.append(f'<vararray id="initial">{initial}</vararray>')
    final = ' '.join(f'fS{i}' for i in range(nb_seaux))
    lignes.append(f'<vararray id="final">{final}</vararray>')
    return lignes

def extraire_liaisons_contenants(fichier_dot, fichier_xml, variables, dict_numero_vers_label):
    with open(fichier_dot, 'r', encoding='utf-8') as f:
        lignes_dot = [ligne.strip() for ligne in f.readlines()]

    liaisons = []
    for ligne in lignes_dot:
        if '->' in ligne:
            match = re.search(r'(\w+)\s*->\s*(\w+)', ligne)
            if match:
                a = match.group(1)
                b = match.group(2)
                liaisons.append((a, b))

    with open(fichier_xml, 'a', encoding='utf-8') as f_xml:
        f_xml.write('\n  <valmatrix id="transitions">\n')
        for a, b in liaisons:
            if a not in dict_numero_vers_label or b not in dict_numero_vers_label:
                raise ValueError(f"Erreur : numéro '{a}' ou '{b}' absent dans la correspondance numéro->label.")
            label_a = dict_numero_vers_label[a]
            label_b = dict_numero_vers_label[b]
            etats_a = parser_etats_contenants(label_a)
            etats_b = parser_etats_contenants(label_b)
            # Formater en chaîne avec espace
            chaine_a = ' '.join(str(x) for x in etats_a)
            chaine_b = ' '.join(str(x) for x in etats_b)
            ligne_data = f'    <data>{chaine_a} {chaine_b}</data>\n'
            f_xml.write(ligne_data)
        f_xml.write('  </valmatrix>\n')

# --- Main ---

def main():
    choix = choisir_type_probleme()

    fichier_dot = demander_fichier()
    fichier_xml = demander_nom_programme()

    numeros, variables = extraire_numeros_et_variables(fichier_dot)
    if not numeros or not variables:
        print("Erreur : impossible d'extraire les numéros ou variables du fichier .dot.")
        return

    dict_numero_vers_label = {num: lab for num, lab in zip(numeros, variables)}

    # Création du fichier XML de base
    with open(fichier_xml, 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write('<instance format="XCSP3" type="COP">\n')
        f.write('  <variables>\n')

    # Selon le choix, générer les variables
    if choix == 1:  # Traversée
        dico_variables = creer_dictionnaire_traversee(variables)
        lignes_var = generer_variables_traversee(dico_variables)
        with open(fichier_xml, 'a', encoding='utf-8') as f:
            for ligne in lignes_var:
                f.write(f'    {ligne}\n')
        # Générer les liaisons/transitions
        extraire_liaisons_traversee_v2(fichier_dot, fichier_xml, dico_variables, dict_numero_vers_label)

    elif choix == 2:  # Contenants
        lignes_var = generer_variables_contenants(variables)
        with open(fichier_xml, 'a', encoding='utf-8') as f:
            for ligne in lignes_var:
                f.write(f'    {ligne}\n')
        extraire_liaisons_contenants(fichier_dot, fichier_xml, variables, dict_numero_vers_label)

    elif choix == 3:
        # Trajets avec coûts à implémenter si besoin
        print("Le traitement pour 'Trajets avec coûts' n'est pas encore implémenté.")
        return

    with open(fichier_xml, 'a', encoding='utf-8') as f:
        f.write('  </variables>\n')
        f.write('</instance>\n')

    print(f"Fichier {fichier_xml} généré avec succès.")

if __name__ == "__main__":
    main()

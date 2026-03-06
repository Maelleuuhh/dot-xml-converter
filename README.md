# dot-xml-converter

Ce projet propose deux scripts Python permettant de convertir entre des fichiers **XML** (au format XCSP3) et **DOT** (Graphviz) :

- `xml_to_dot.py` : Convertit un fichier **XML** en fichier **DOT**
- `dot_to_xml.py` : Convertit un fichier **DOT** en fichier **XML**

L’outil supporte actuellement deux types de problèmes :
1. **Traversée** (passage d’éléments d’un côté à l’autre, représentés en 0/1)  
2. **Contenants** (problèmes de seaux ou récipients avec différents volumes)  

Un troisième type (*Trajets avec coûts*) est prévu mais pas encore implémenté.

---

## Installation

1. Cloner le dépôt :
```bash
git clone https://github.com/Maelleuuhh/dot-xml-converter.git
cd xml-dot-converter

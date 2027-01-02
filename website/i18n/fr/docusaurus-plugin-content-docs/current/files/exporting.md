# Exporter depuis Rayforge

## Exporter des fichiers RD Ruida

Sélectionnez une machine Ruida RPA, puis **Fichier → Export Ruida RD (Experimental)...**. Le fichier
utilise les réglages de la machine sélectionnée ; aucune connexion ni aucun envoi au contrôleur
n'est effectué.

L'export est expérimental et n'a pas été vérifié sur un contrôleur. Vérifiez le travail et les
réglages de la machine et suivez les consignes de sécurité du fabricant. L'export ne corrige pas
l'erreur « XY Frame over size ».

## Envoyer des fichiers RD Ruida (expérimental)

Connectez une machine Ruida RPA directement en UDP et déconnectez les autres machines Ruida.
Choisissez **Machine → Upload Ruida RD (Experimental)...**, un fichier `.rd` local et un nom de
contrôleur inutilisé de 1 à 9 caractères ASCII imprimables. Vérifiez la machine, son adresse IP,
l'état inactif du contrôleur et les protections de mouvement et d'émission prescrites par le
fabricant.

Pour déconnecter chaque autre machine, sélectionnez-la et choisissez **Machine → Disconnect
Ruida...** uniquement lorsqu'elle est inactive. Pour la reconnecter, sélectionnez-la et choisissez
**Machine → Reconnect Ruida**.

Cette fonction n'a pas été vérifiée sur un contrôleur. Même sans commande explicite de démarrage, la
machine peut démarrer de manière inattendue ou écraser un fichier. Un transfert commencé ne peut pas
être annulé en toute sécurité et ne corrige pas les erreurs de taille du cadre. Vérifiez le
contrôleur avant un démarrage manuel.

Après un transfert interrompu ou incertain, Rayforge bloque les connexions Ruida. Sécurisez le laser
et vérifiez le contrôleur, les travaux en attente et les fichiers. Seulement lorsque le contrôleur
est sûr et inactif, choisissez **Machine → Recover Ruida Upload...** et confirmez. Si une session ne
peut pas être déconnectée, redémarrez Rayforge. Le blocage ne concerne que les processus Rayforge
utilisant le même répertoire de configuration, pas les autres logiciels.

Cet environnement de développement nécessite la copie modifiée de `ruida-pa` installée dans
Rayforge. Les versions empaquetées ne contiennent pas encore la fonction d'envoi.

Rayforge prend en charge plusieurs options d'exportation pour différents usages :

- **G-code** - Sortie de contrôle machine pour exécuter des travaux
- **HPGL** - Sortie vectorielle pour traceurs à plume et cutters à lame traînée
- **Export d'objet** - Exporter des pièces individuelles vers des formats vectoriels
- **Export de document** - Exporter toutes les pièces dans un seul fichier

---

## Exporter des objets

Vous pouvez exporter n'importe quelle pièce vers des formats vectoriels pour une utilisation dans
des logiciels de conception, applications CAO, ou pour l'archivage.

### Comment exporter

1. **Sélectionnez une pièce** sur le canevas
2. **Choisissez Objet → Exporter l'objet...** (ou clic droit → Exporter l'objet...)
3. **Sélectionnez le format** et l'emplacement de sauvegarde

### Formats disponibles

| Format  | Extension | Description                                                                                                                         |
| ------- | --------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| **RFS** | `.rfs`    | Format de croquis paramétrique natif de Rayforge. Préserve toutes les contraintes et peut être réimporté pour édition.              |
| **SVG** | `.svg`    | Scalable Vector Graphics. Largement compatible avec les logiciels de conception comme Inkscape, Illustrator et les navigateurs web. |
| **DXF** | `.dxf`    | Drawing Exchange Format. Compatible avec la plupart des applications CAO comme AutoCAD, FreeCAD et LibreCAD.                        |
| **CDR** | `.cdr`    | Dessin CorelDRAW. S'ouvre dans CorelDRAW et d'autres éditeurs vectoriels.                                                           |

### Notes d'exportation

- **SVG, DXF et CDR** exportent la géométrie résolue (pas les contraintes paramétriques)
- Les exportations utilisent les **unités millimétriques**
- La géométrie est mise à l'échelle aux dimensions réelles (espace monde)
- Les sous-chemins multiples (formes déconnectées) sont préservés comme éléments séparés

### Cas d'utilisation

**Partage de conceptions :**

- Exporter en SVG pour partager avec des utilisateurs Inkscape
- Exporter en DXF pour les utilisateurs de logiciels CAO

**Édition ultérieure :**

- Exporter en SVG/DXF/CDR, modifier dans un logiciel externe, réimporter

**Archivage :**

- Utiliser RFS pour les conceptions basées sur croquis pour préserver l'éditabilité
- Utiliser SVG/DXF/CDR pour le stockage à long terme ou les non-utilisateurs Rayforge

---

## Exporter des documents

Vous pouvez exporter toutes les pièces d'un document dans un seul fichier vectoriel. C'est utile
pour partager des projets complets ou créer des sauvegardes dans des formats standard.

### Comment exporter

1. **Choisissez Fichier → Exporter le document...**
2. **Sélectionnez le format** (SVG, DXF ou CDR)
3. **Choisissez l'emplacement de sauvegarde**

### Formats disponibles

| Format  | Extension | Description                                                                                                                         |
| ------- | --------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| **SVG** | `.svg`    | Scalable Vector Graphics. Largement compatible avec les logiciels de conception comme Inkscape, Illustrator et les navigateurs web. |
| **DXF** | `.dxf`    | Drawing Exchange Format. Compatible avec la plupart des applications CAO comme AutoCAD, FreeCAD et LibreCAD.                        |
| **CDR** | `.cdr`    | Dessin CorelDRAW. S'ouvre dans CorelDRAW et d'autres éditeurs vectoriels.                                                           |

### Notes d'exportation

- Toutes les pièces de tous les workflows sont combinées dans un seul fichier
- Les positions des pièces sont préservées
- Les pièces vides sont ignorées
- La boîte englobante englobe toute la géométrie
- **CDR** écrit un dessin CorelDRAW (version 12) avec la géométrie sous forme de courbes sur un
  calque et un contour noir fin

### Cas d'utilisation

- **Partage de projet** : Exporter le projet entier pour collaboration
- **Sauvegarde** : Créer une archive visuelle de votre travail
- **Édition ultérieure** : Importer toute la conception dans Inkscape ou un logiciel CAO

---

## Exporter du G-code

Le G-code généré contient tout exactement comme il serait envoyé à la machine. Le format exact, les
commandes, la précision numérique, etc. dépendent des paramètres de la machine actuellement
sélectionnée et de son dialecte G-code.

---

### Méthodes d'exportation

### Méthode 1 : Menu Fichier

**Fichier Exporter G-code** (Ctrl+E)

- Ouvre la boîte de dialogue de sauvegarde de fichier
- Choisissez l'emplacement et le nom de fichier
- Le G-code est généré et enregistré

### Méthode 2 : Ligne de commande

```bash
# Exporter depuis la ligne de commande (si pris en charge)
rayforge --export output.gcode input.svg
```

---

### Sortie G-code

Le G-code généré contient tout exactement comme il serait envoyé à la machine. Le format exact, les
commandes, la précision numérique, etc. dépendent des paramètres de la machine actuellement
sélectionnée et de son dialecte G-code.

---

## Exporter en HPGL

Pour les traceurs à plume et cutters à lame traînée qui acceptent HPGL, sélectionnez un pilote de
machine **HPGL plotter/cutter**, puis utilisez **Fichier → Exporter du G-code...** (Ctrl+E). La
boîte de dialogue d'enregistrement utilise `.hpgl` par défaut et accepte aussi `.plt` et `.hgl`.

Rayforge émet du HPGL vectoriel avec des déplacements absolus `PA`, un état de plume modal
`PU`/`PD`, la sélection d'outil/plume et des commandes optionnelles de force/vitesse. La force est
configurée par outil dans les paramètres du pilote HPGL. La vitesse de coupe de chaque étape est
convertie en HPGL `VS` à partir de la vitesse de coupe maximale de la machine et du réglage Maximum
VS du pilote ; la vitesse de déplacement n'est pas contrôlable séparément. L'étalonnage par défaut
(vitesse de coupe maximale 1000 mm/min, Maximum VS 10) produit `VS5` pour une étape à 500 mm/min.

- Outil 0 : plume 1, `FS250`
- Outil 1 : plume 2, `FS350`

Seuls les travaux vectoriels sont pris en charge ; les opérations raster/scanline sont rejetées avec
une erreur. Rayforge n'écrit pas directement dans `/dev/usb/lp0` ni dans d'autres nœuds de
périphérique et n'implémente pas de limitation de débit. Envoyez le fichier exporté avec le flux de
travail à débit contrôlé habituel de votre cutter, par exemple :

```bash
pv -L 1k job.hpgl | sudo tee /dev/usb/lp0 > /dev/null
```

---

## Pages connexes

- [Importer des fichiers](importing) - Importer des conceptions dans Rayforge
- [Formats pris en charge](formats) - Détails des formats de fichiers
- [Dialectes G-code](../reference/gcode-dialects.md) - Différences entre dialectes
- [Hooks et Macros](../machine/hooks-macros.md) - Personnaliser la sortie
- [Aperçu 3D](../ui/3d-preview.md) - Prévisualiser avant exportation

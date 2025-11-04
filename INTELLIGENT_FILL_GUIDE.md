# Guide du Remplissage Intelligent (Intelligent Fill)

## Vue d'ensemble

Le **remplissage intelligent** est une fonctionnalité avancée qui détecte automatiquement les contours fermés dans les tracés et remplit leur intérieur avec des motifs variés tout en préservant le trait original visible.

### Caractéristiques principales

- ✅ **Détection automatique** des contours fermés dans les tracés
- ✅ **Remplissage de l'intérieur uniquement** - ne déborde pas à l'extérieur
- ✅ **4 styles de motifs** : diagonal, horizontal, vertical, gradient
- ✅ **Trait préservé** : le contour reste visible par-dessus le remplissage
- ✅ **Compatible SVG** : fonctionne parfaitement avec les fichiers SVG
- ✅ **Deux modes** : remplissage direct ou après tracé du contour

## Modes disponibles

### 1. `intelligent_fill` - Remplissage direct

Remplit directement l'intérieur des formes détectées avec des motifs.

```bash
python whiteboard_animator.py image.png --mode intelligent_fill --fill-pattern diagonal
```

### 2. `path_follow_then_fill` - Tracé puis remplissage

Animation en deux phases :
1. **Phase 1** : Trace le contour point par point (path follow)
2. **Phase 2** : Remplit l'intérieur avec un motif intelligent

Idéal pour les SVG et les dessins au trait.

```bash
python whiteboard_animator.py drawing.svg --mode path_follow_then_fill --fill-pattern horizontal
```

## Styles de motifs

### Diagonal (rayures diagonales)

Lignes diagonales du coin supérieur gauche au coin inférieur droit.

```bash
--fill-pattern diagonal --pattern-spacing 10 --pattern-line-width 2
```

### Horizontal (rayures horizontales)

Lignes horizontales de haut en bas.

```bash
--fill-pattern horizontal --pattern-spacing 8 --pattern-line-width 2
```

### Vertical (rayures verticales)

Lignes verticales de gauche à droite.

```bash
--fill-pattern vertical --pattern-spacing 8 --pattern-line-width 2
```

### Gradient (fondu)

Effet de dégradé de couleur.

```bash
--fill-pattern gradient
```

## Paramètres CLI

| Paramètre | Description | Défaut |
|-----------|-------------|--------|
| `--mode` | Mode d'animation | `draw` |
| `--fill-pattern` | Style de motif (diagonal, horizontal, vertical, gradient) | `diagonal` |
| `--pattern-spacing` | Espacement entre les lignes du motif (pixels) | `10` |
| `--pattern-line-width` | Largeur des lignes du motif (pixels) | `2` |

## Exemples d'utilisation

### Exemple 1 : Formes simples avec motif diagonal

```bash
python whiteboard_animator.py shapes.png \
  --mode intelligent_fill \
  --fill-pattern diagonal \
  --pattern-spacing 12 \
  --pattern-line-width 2 \
  --duration 5
```

### Exemple 2 : SVG avec tracé puis remplissage horizontal

```bash
python whiteboard_animator.py drawing.svg \
  --mode path_follow_then_fill \
  --fill-pattern horizontal \
  --pattern-spacing 8 \
  --skip-rate 3 \
  --duration 8
```

### Exemple 3 : Remplissage avec gradient

```bash
python whiteboard_animator.py illustration.png \
  --mode intelligent_fill \
  --fill-pattern gradient \
  --duration 6
```

## Configuration JSON

### Exemple avec une seule image

```json
{
  "output_video": "intelligent_fill_demo.mp4",
  "fps": 30,
  "layers": [
    {
      "image_path": "demo/shapes.png",
      "mode": "intelligent_fill",
      "fill_pattern": "diagonal",
      "pattern_spacing": 10,
      "pattern_line_width": 2,
      "duration": 6,
      "skip_rate": 5
    }
  ]
}
```

### Exemple avec tracé puis remplissage (SVG)

```json
{
  "output_video": "svg_fill_demo.mp4",
  "fps": 30,
  "layers": [
    {
      "image_path": "drawing.svg",
      "mode": "path_follow_then_fill",
      "fill_pattern": "horizontal",
      "pattern_spacing": 8,
      "pattern_line_width": 2,
      "duration": 8,
      "skip_rate": 3
    }
  ]
}
```

### Exemple avec plusieurs motifs (slides)

```json
{
  "output_video": "patterns_showcase.mp4",
  "fps": 30,
  "slides": [
    {
      "image_path": "shapes.png",
      "mode": "intelligent_fill",
      "fill_pattern": "diagonal",
      "duration": 5
    },
    {
      "image_path": "shapes.png",
      "mode": "intelligent_fill",
      "fill_pattern": "horizontal",
      "duration": 5
    },
    {
      "image_path": "shapes.png",
      "mode": "intelligent_fill",
      "fill_pattern": "vertical",
      "duration": 5
    },
    {
      "image_path": "shapes.png",
      "mode": "intelligent_fill",
      "fill_pattern": "gradient",
      "duration": 5
    }
  ],
  "transitions": [
    {"after_slide": 0, "type": "fade", "duration": 0.5},
    {"after_slide": 1, "type": "fade", "duration": 0.5},
    {"after_slide": 2, "type": "fade", "duration": 0.5}
  ]
}
```

## Cas d'usage

### 1. Illustrations et dessins à colorier

Parfait pour les dessins au trait où vous voulez :
- Tracer le contour
- Remplir l'intérieur avec des motifs
- Garder le trait visible

**Mode recommandé** : `path_follow_then_fill`

### 2. Fichiers SVG

Excellente compatibilité avec les SVG exportés :
- Trace automatiquement les chemins SVG
- Remplit les formes fermées
- Préserve les contours

**Mode recommandé** : `path_follow_then_fill`

### 3. Logos et icônes

Pour des animations de logos avec remplissage stylisé :
- Détection automatique des formes
- Motifs personnalisables
- Rendu professionnel

**Mode recommandé** : `intelligent_fill`

### 4. Éducation et tutoriels

Pour montrer le processus de dessin :
1. Montrer le tracé du contour
2. Remplir progressivement avec un motif
3. Résultat final avec trait et remplissage

**Mode recommandé** : `path_follow_then_fill`

## Comparaison avec d'autres modes

| Mode | Quand l'utiliser |
|------|------------------|
| `coloriage` | Colorie TOUS les pixels de contenu (pas seulement l'intérieur) |
| `flood_fill` | Remplit les régions avec leurs couleurs d'origine |
| `intelligent_fill` | Remplit UNIQUEMENT l'intérieur avec des motifs personnalisés |
| `path_follow_then_fill` | Trace d'abord le contour puis remplit l'intérieur |

## Algorithme de détection

Le remplissage intelligent utilise :

1. **Détection de contours** : Utilise `cv2.findContours` pour identifier les formes fermées
2. **Masque d'intérieur** : Crée un masque remplissant l'intérieur de chaque contour
3. **Soustraction du trait** : Retire le trait du masque (pour ne remplir que l'intérieur)
4. **Application du motif** : Applique le motif choisi aux pixels intérieurs
5. **Préservation du trait** : Redessine le trait original par-dessus

## Conseils et astuces

### Optimiser l'espacement

- **Petites formes** : `pattern-spacing` 6-8 pixels
- **Formes moyennes** : `pattern-spacing` 10-12 pixels  
- **Grandes formes** : `pattern-spacing` 15-20 pixels

### Largeur de ligne

- **Motif discret** : `pattern-line-width` 1-2 pixels
- **Motif visible** : `pattern-line-width` 3-4 pixels
- **Motif prononcé** : `pattern-line-width` 5+ pixels

### Performance

- Utilisez `--skip-rate 3-5` pour une animation plus rapide
- Les gradients sont légèrement plus rapides que les rayures
- Les formes complexes prennent plus de temps

### Qualité

- Pour des tracés nets, assurez-vous que le contour est bien fermé
- Les SVG avec chemins propres donnent les meilleurs résultats
- Évitez les images trop pixelisées

## Dépannage

### Le remplissage déborde

➡️ **Cause** : Contour pas complètement fermé  
✅ **Solution** : Vérifiez que les formes sont bien fermées dans votre image

### Pas de remplissage détecté

➡️ **Cause** : Aucun contour fermé trouvé  
✅ **Solution** : Assurez-vous que l'image contient des formes fermées (pas juste des lignes)

### Le motif est trop dense/sparse

➡️ **Cause** : Mauvais paramètre `pattern-spacing`  
✅ **Solution** : Ajustez `--pattern-spacing` (plus grand = plus espacé)

### Le trait disparaît

➡️ **Cause** : Bug d'implémentation (ne devrait pas arriver)  
✅ **Solution** : Le trait est automatiquement préservé - vérifiez votre image source

## Fichiers d'exemple

Le dépôt inclut plusieurs exemples :

- `examples/intelligent_fill_demo.json` - Démonstration simple
- `examples/intelligent_fill_patterns.json` - Showcase de tous les motifs
- `examples/svg_intelligent_fill_demo.json` - Exemple avec SVG

## Support

Pour plus d'informations :
- **Documentation principale** : `README.md`
- **Modes d'animation** : `ANIMATIONS_CATALOG.md`
- **Configuration JSON** : `GUIDE_COMPLET.md`

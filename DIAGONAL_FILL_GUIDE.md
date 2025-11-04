# Diagonal Fill in Path Follow Mode - Guide d'utilisation

## Vue d'ensemble

Cette fonctionnalité permet d'appliquer un coloriage diagonal (ou horizontal/vertical) **uniquement à l'intérieur des formes fermées** lors du mode `path_follow`. Elle résout le problème où tout le contenu non-blanc était colorié, même en dehors des formes.

## Problème résolu

### Avant (comportement ancien)
- Le mode `path_follow` coloriait **tous les pixels non-blancs** de l'image
- Les zones vides entre les formes étaient coloriées
- Les régions en dehors des contours étaient affectées
- Impossible de distinguer l'intérieur d'une forme de son extérieur

### Après (nouveau comportement)
- Détection automatique des contours fermés et de leurs intérieurs
- Coloriage **uniquement à l'intérieur des formes**
- Support pour les formes avec des trous (donuts)
- Support pour plusieurs formes séparées
- Patterns de remplissage animés (diagonal, horizontal, vertical)

## Utilisation

### Option 1: Via JSON Configuration (Layered Animation)

```json
{
  "output_video": "demo.mp4",
  "background_color": [255, 255, 255],
  "fps": 30,
  "layers": [
    {
      "image_path": "demo/shape.png",
      "mode": "path_follow",
      "fill_pattern": "diagonal",
      "duration": 10,
      "skip_rate": 5,
      "z_index": 1
    }
  ]
}
```

### Paramètres

#### `fill_pattern` (nouveau paramètre)
Spécifie le pattern de remplissage pour l'intérieur des formes:

- **`"diagonal"`** (recommandé): Remplissage en zigzag diagonal de haut-gauche vers bas-droite
- **`"horizontal"`**: Remplissage par lignes horizontales de gauche à droite
- **`"vertical"`**: Remplissage par colonnes verticales de haut en bas
- **`null`** ou absent: Remplissage simple sans animation de pattern

#### Exemple avec différents patterns

```json
{
  "layers": [
    {
      "image_path": "shape1.png",
      "mode": "path_follow",
      "fill_pattern": "diagonal",
      "comment": "Zigzag diagonal"
    },
    {
      "image_path": "shape2.png",
      "mode": "path_follow",
      "fill_pattern": "horizontal",
      "comment": "Lignes horizontales"
    },
    {
      "image_path": "shape3.png",
      "mode": "path_follow",
      "fill_pattern": "vertical",
      "comment": "Colonnes verticales"
    },
    {
      "image_path": "shape4.png",
      "mode": "path_follow",
      "fill_pattern": null,
      "comment": "Remplissage simple sans pattern"
    }
  ]
}
```

## Fonctionnement technique

### 1. Détection des contours
- Utilise `cv2.RETR_CCOMP` pour détecter les contours externes et les trous
- Crée un masque binaire des pixels à l'intérieur des formes

### 2. Remplissage intelligent
- Identifie uniquement les pixels dans les zones fermées
- Respecte les trous dans les formes (ex: donut)
- Gère plusieurs formes séparées correctement

### 3. Animation du pattern
- Organise les pixels selon le pattern choisi (diagonal/horizontal/vertical)
- Anime le remplissage avec la main suivant le pattern
- Segmente le remplissage pour une animation fluide

## Cas d'usage

### 1. Formes simples
```
Cercle, carré, triangle → Remplissage uniquement à l'intérieur
```

### 2. Formes avec trous
```
Donut, lettre O → Le trou reste vide, seul l'anneau est rempli
```

### 3. Formes multiples
```
Plusieurs cercles séparés → Chaque forme est remplie indépendamment
Les espaces entre formes restent vides
```

### 4. Formes complexes
```
Étoile, polygone complexe → Détection automatique de l'intérieur
```

## Compatibilité

### Rétrocompatibilité
- Si `fill_pattern` n'est pas spécifié, le comportement reste simple (pas d'animation de pattern)
- Les configurations existantes continuent de fonctionner
- Pas de changement pour les autres modes (`draw`, `coloriage`, etc.)

### Modes supportés
- ✅ `path_follow` avec `fill_pattern`
- ✅ Animations en couches (layered)
- ✅ Images et formes SVG
- ✅ Formes polygon avec points

### Modes non affectés
- `draw` - Mode dessin normal
- `coloriage` - Mode coloriage indépendant
- `flood_fill` - Remplissage par zone
- `path_follow_then_color` - Garde son comportement d'auto-coloring

## Exemples

### Exemple 1: Cercle avec remplissage diagonal
```json
{
  "layers": [{
    "image_path": "circle.png",
    "mode": "path_follow",
    "fill_pattern": "diagonal",
    "skip_rate": 5
  }]
}
```

### Exemple 2: Forme avec trou (donut)
```json
{
  "layers": [{
    "image_path": "donut.png",
    "mode": "path_follow",
    "fill_pattern": "horizontal",
    "skip_rate": 3,
    "comment": "Le trou central reste vide"
  }]
}
```

### Exemple 3: Plusieurs formes séparées
```json
{
  "layers": [{
    "image_path": "multiple_shapes.png",
    "mode": "path_follow",
    "fill_pattern": "vertical",
    "skip_rate": 5,
    "comment": "Chaque forme est remplie indépendamment"
  }]
}
```

## Performances

### Optimisations implémentées
- Traitement vectorisé avec NumPy pour la détection de contours
- Segmentation intelligente pour réduire le nombre de frames
- Réutilisation de buffers pour éviter les allocations répétées

### Recommandations
- `skip_rate=5`: Bon équilibre vitesse/fluidité
- `skip_rate=3`: Plus fluide mais plus lent
- `fill_pattern=null`: Plus rapide (pas d'animation de pattern)

## Tests

Un test unitaire complet est disponible dans `test_diagonal_fill_shapes.py`:

```bash
python test_diagonal_fill_shapes.py
```

Tests couverts:
- ✅ Forme simple (cercle)
- ✅ Forme avec trou (donut)
- ✅ Formes multiples séparées
- ✅ Organisation en pattern diagonal
- ✅ Image vide (pas de formes)

## Résumé des avantages

1. **Précision**: Remplit uniquement l'intérieur des formes fermées
2. **Naturel**: Animation fluide suivant un pattern réaliste
3. **Flexible**: Choix entre diagonal, horizontal, vertical ou simple
4. **Robuste**: Gère les trous, formes multiples, contours complexes
5. **Compatible**: Rétrocompatible avec les configurations existantes
6. **Performant**: Optimisations vectorisées pour traitement rapide

## Support

Pour signaler des problèmes ou suggérer des améliorations, créez une issue sur GitHub.

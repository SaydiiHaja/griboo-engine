# Guide d'Utilisation des Exemples - Whiteboard Animator

Ce guide montre comment utiliser les différentes fonctionnalités de l'animateur whiteboard avec des exemples pratiques.

## 🔧 Correction du Bug path_extractor

### Problème Résolu
Le message d'erreur `⚠️ path_extractor module non disponible` n'apparaît plus. Le module est maintenant correctement importé.

**Solution appliquée:**
- Ajout du répertoire `docs/` au chemin Python dans `whiteboard_animator.py`
- Correction du bug d'indexation des slides sans champ explicite 'index'

## 📝 Exemples de Configuration

### 1. Mode Path Follow avec SVG

Dessine le contour d'un SVG en suivant ses points de manière naturelle.

**Fichier:** `examples/test_shape_path_follow.json`

```json
{
  "slides": [
    {
      "layers": [
        {
          "type": "shape",
          "svg_path": "doodle/arrow.svg",
          "svg_sampling_rate": 10,
          "svg_reverse": false,
          "shape_config": {
            "color": "#FF0000",
            "stroke_width": 3
          },
          "mode": "path_follow",
          "skip_rate": 2,
          "duration": 5
        }
      ]
    }
  ],
  "output_filename": "test_shape_path_follow_arrow",
  "fps": 30,
  "video_quality": {
    "crf": 18
  }
}
```

**Commande:**
```bash
python whiteboard_animator.py --config examples/test_shape_path_follow.json
```

**Caractéristiques:**
- ✅ Extraction automatique des points depuis le SVG
- ✅ Animation fluide suivant le tracé
- ✅ La main disparaît à la fin du dessin (nouveau!)
- ✅ L'image finale correspond exactement au dessin (nouveau!)

### 2. Mode Flood Fill

Remplit les régions connectées progressivement, comme un remplissage de seau.

**Fichier:** `examples/test_flood_fill.json`

```json
{
  "slides": [
    {
      "layers": [
        {
          "image_path": "doodle/4.png",
          "mode": "flood_fill",
          "skip_rate": 3,
          "duration": 4
        }
      ]
    }
  ],
  "output_filename": "test_flood_fill",
  "fps": 30,
  "video_quality": {
    "crf": 18
  }
}
```

**Commande:**
```bash
python whiteboard_animator.py --config examples/test_flood_fill.json
```

**Idéal pour:**
- Logos avec régions distinctes
- Icônes
- Dessins avec zones de couleur bien définies

### 3. Mode Coloriage - Pattern Horizontal

Colorie l'image ligne par ligne de haut en bas.

**Fichier:** `examples/test_coloriage_horizontal.json`

```json
{
  "slides": [
    {
      "layers": [
        {
          "image_path": "doodle/4.png",
          "mode": "coloriage",
          "coloriage_pattern": "horizontal",
          "skip_rate": 5,
          "duration": 5
        }
      ]
    }
  ],
  "output_filename": "test_coloriage_horizontal",
  "fps": 30,
  "video_quality": {
    "crf": 18
  }
}
```

**Commande:**
```bash
python whiteboard_animator.py --config examples/test_coloriage_horizontal.json
```

### 4. Mode Coloriage - Pattern Vertical

Colorie l'image colonne par colonne de gauche à droite.

**Fichier:** `examples/test_coloriage_vertical.json`

```json
{
  "slides": [
    {
      "layers": [
        {
          "image_path": "doodle/4.png",
          "mode": "coloriage",
          "coloriage_pattern": "vertical",
          "skip_rate": 5,
          "duration": 5
        }
      ]
    }
  ],
  "output_filename": "test_coloriage_vertical",
  "fps": 30,
  "video_quality": {
    "crf": 18
  }
}
```

**Commande:**
```bash
python whiteboard_animator.py --config examples/test_coloriage_vertical.json
```

### 5. Mode Coloriage - Pattern Diagonal

Colorie l'image en diagonale avec effet zigzag naturel.

**Fichier:** `examples/test_coloriage_diagonal.json`

```json
{
  "slides": [
    {
      "layers": [
        {
          "image_path": "doodle/4.png",
          "mode": "coloriage",
          "coloriage_pattern": "diagonal",
          "skip_rate": 5,
          "duration": 5
        }
      ]
    }
  ],
  "output_filename": "test_coloriage_diagonal",
  "fps": 30,
  "video_quality": {
    "crf": 18
  }
}
```

**Commande:**
```bash
python whiteboard_animator.py --config examples/test_coloriage_diagonal.json
```

**Pattern Diagonal (par défaut):**
- Effet zigzag naturel
- Mouvement de main réaliste
- Idéal pour la plupart des dessins

## 🎯 Paramètres Importants

### skip_rate
Contrôle la vitesse de l'animation (plus élevé = plus rapide, moins de frames)
- **path_follow:** 2-5 (animation fluide)
- **flood_fill:** 3-8 (remplissage rapide)
- **coloriage:** 5-15 (ajuster selon la complexité)

### duration
Durée totale de la slide en secondes
- Si l'animation dépasse cette durée, un avertissement est affiché
- Les frames de maintien (hold) sont ajoutées pour atteindre cette durée

### coloriage_pattern
Choix du pattern de coloriage:
- `"horizontal"` - De haut en bas
- `"vertical"` - De gauche à droite
- `"diagonal"` - En diagonale (par défaut, recommandé)

## 🐛 Corrections Apportées

### 1. Module path_extractor Disponible ✅
**Avant:** Message d'erreur `⚠️ path_extractor module non disponible`
**Après:** Module importé correctement, extraction SVG fonctionnelle

### 2. Image Finale Précise ✅
**Avant:** L'image finale pouvait différer légèrement du dessin
**Après:** L'image finale correspond exactement au dessin effectué (utilisation de `drawn_frame`)

### 3. Main Retirée Après Dessin ✅
**Avant:** La main restait visible jusqu'à la fin de la durée
**Après:** La main disparaît immédiatement après la fin du dessin

### 4. Slides Sans Index ✅
**Avant:** Les slides sans champ 'index' étaient ignorées
**Après:** Utilisation de la position dans le tableau comme fallback

## 🧪 Tests de Validation

Pour vérifier que tout fonctionne:

```bash
# Test du module path_extractor
python test_path_extractor_fix.py

# Test de toutes les fonctionnalités
python test_all_features.py
```

## 📹 Vidéos Générées

Les vidéos sont sauvegardées dans le répertoire `save_videos/` avec le format:
```
vid_YYYYMMDD_HHMMSS_img1.mp4
```

## 💡 Conseils

1. **Pour des animations rapides:** Utilisez `flood_fill` avec un `skip_rate` élevé (8-10)
2. **Pour des dessins détaillés:** Utilisez `path_follow` avec un `skip_rate` faible (2-3)
3. **Pour des effets artistiques:** Utilisez `coloriage` avec différents patterns
4. **Pour combiner plusieurs effets:** Utilisez plusieurs couches (layers) avec des modes différents

## 🔗 Ressources Additionnelles

- **Guide complet:** `GUIDE_COMPLET.md`
- **Documentation flood_fill:** `docs/FLOOD_FILL_GUIDE.md`
- **Documentation coloriage:** `COLORIAGE_USAGE_EXAMPLES.md`
- **Documentation path_follow:** `docs/PATH_FOLLOW_GUIDE.md`

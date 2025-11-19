# Mode Gomme (Eraser) - Guide d'utilisation

## Vue d'ensemble

Le moteur Griboo propose plusieurs modes de gomme (eraser) pour créer des effets d'effacement dans vos animations. Ces modes permettent de "gommer" ou "effacer" du contenu déjà dessiné.

## Modes disponibles

### 1. Mode `eraser` (Gomme Zigzag)

Animation avec mouvement zigzag de la gomme, similaire à un mouvement de dessin en diagonale.

**Caractéristiques :**
- Mouvement naturel en zigzag avec ondulation sinusoïdale
- Efface progressivement le contenu en suivant un pattern de gauche à droite
- Affiche l'image de la gomme pendant l'animation

**Exemple d'utilisation :**
```json
{
  "type": "shape",
  "mode": "eraser",
  "shape_config": {
    "shape": "rectangle",
    "width": 200,
    "height": 100,
    "color": "#000000"
  }
}
```

### 2. Mode `eraser_coloring` (Gomme avec Pattern de Coloriage)

**NOUVEAU:** Animation de gomme qui utilise un pattern de coloriage (diagonal, horizontal, ou vertical) pour effacer le contenu.

**Caractéristiques :**
- Efface en suivant un pattern organisé (diagonal, horizontal ou vertical)
- **Restaure la couleur de fond** définie dans la configuration (`background`)
- Fonctionne correctement sur **tous les arrière-plans colorés** (pas seulement blanc)
- Plus lent mais plus visuellement contrôlé que le mode `eraser` standard

**Patterns disponibles :**
- `diagonal` : Effacement en bandes diagonales avec effet zigzag
- `horizontal` : Effacement ligne par ligne de haut en bas
- `vertical` : Effacement colonne par colonne de gauche à droite

**Exemple d'utilisation :**
```json
{
  "slides": [
    {
      "background": "#87CEEB",
      "layers": [
        {
          "type": "shape",
          "shape_config": {
            "shape": "circle",
            "radius": 150,
            "color": "#FF0000",
            "fill_color": "#FF0000"
          },
          "position": {"x": 960, "y": 540},
          "mode": "draw",
          "draw_duration": 2.0
        },
        {
          "type": "shape",
          "shape_config": {
            "shape": "circle",
            "radius": 100,
            "color": "#000000",
            "fill_color": "#000000"
          },
          "position": {"x": 960, "y": 540},
          "mode": "eraser_coloring",
          "coloriage_pattern": "diagonal",
          "draw_duration": 3.0
        }
      ]
    }
  ]
}
```

Dans cet exemple :
1. Un cercle rouge est dessiné sur un fond bleu ciel
2. Un cercle noir plus petit définit la zone à effacer
3. La gomme efface en diagonal, révélant le fond bleu ciel

## Comment fonctionne le mode `eraser_coloring` ?

### Principe

Le mode `eraser_coloring` crée un effet de gomme en :

1. **Analysant la forme** : Utilise les pixels noirs/foncés de la couche pour déterminer où effacer
2. **Organisant les pixels** : Groupe les pixels selon le pattern choisi (diagonal, horizontal, vertical)
3. **Effaçant progressivement** : Restaure la couleur de fond pixel par pixel en suivant le pattern
4. **Affichant la main/gomme** : Montre l'outil en train d'effacer

### Amélioration importante

**Avant (bug):**
- Le mode `eraser_coloring` peignait en blanc (`#FFFFFF`)
- Sur un fond coloré, cela laissait des traces blanches au lieu d'effacer
- Ne fonctionnait correctement que sur fond blanc

**Après (corrigé):**
- Le mode `eraser_coloring` restaure la couleur de fond définie dans `background`
- Fonctionne sur n'importe quelle couleur de fond
- Crée un véritable effet de gomme sur tous les arrière-plans

## Paramètres

### `mode` (requis)
Type de mode de gomme : `"eraser"` ou `"eraser_coloring"`

### `coloriage_pattern` (optionnel, pour `eraser_coloring`)
Pattern de gomme : `"diagonal"` (défaut), `"horizontal"`, ou `"vertical"`

### `skip_rate` (optionnel)
Contrôle la vitesse d'effacement. Plus la valeur est élevée, plus l'effacement est rapide.
- Valeur recommandée : 5-10 pour un effet lent et visible
- Valeur plus élevée (15-20) pour un effacement rapide

### `draw_duration` (optionnel)
Durée de l'animation d'effacement en secondes.

## Exemples d'utilisation

### Exemple 1: Effacer un cercle sur fond coloré

```json
{
  "background": "#FFE4B5",
  "layers": [
    {
      "type": "shape",
      "shape_config": {
        "shape": "rectangle",
        "width": 400,
        "height": 300,
        "color": "#8B4513",
        "fill_color": "#8B4513"
      },
      "position": {"x": 760, "y": 390},
      "mode": "coloriage",
      "coloriage_pattern": "diagonal"
    },
    {
      "type": "shape",
      "shape_config": {
        "shape": "circle",
        "radius": 80,
        "color": "#000000",
        "fill_color": "#000000"
      },
      "position": {"x": 960, "y": 540},
      "mode": "eraser_coloring",
      "coloriage_pattern": "horizontal",
      "skip_rate": 5
    }
  ]
}
```

### Exemple 2: Effacement vertical progressif

```json
{
  "background": "#2F4F4F",
  "layers": [
    {
      "type": "text",
      "text_config": {
        "text": "GRIBOO",
        "font_size": 120,
        "color": "#FFD700"
      },
      "position": {"x": 960, "y": 540},
      "mode": "draw"
    },
    {
      "type": "shape",
      "shape_config": {
        "shape": "rectangle",
        "width": 200,
        "height": 150,
        "color": "#000000",
        "fill_color": "#000000"
      },
      "position": {"x": 960, "y": 540},
      "mode": "eraser_coloring",
      "coloriage_pattern": "vertical",
      "skip_rate": 8
    }
  ]
}
```

## Astuces

### 1. Choisir le bon pattern
- **Diagonal** : Pour un effet naturel et dynamique
- **Horizontal** : Pour simuler l'effacement ligne par ligne (comme un store)
- **Vertical** : Pour un effet de rideau qui s'ouvre

### 2. Ajuster la vitesse
- Utilisez `skip_rate` bas (3-5) pour un effet dramatique et visible
- Utilisez `skip_rate` élevé (15-20) pour un effacement rapide

### 3. Superposition de couches
- Placez la couche gomme avec un `z_index` supérieur aux couches à effacer
- Utilisez des formes noires pour définir la zone d'effacement

### 4. Couleurs de fond
- Le mode `eraser_coloring` fonctionne maintenant avec **toutes les couleurs de fond**
- Définissez la couleur de fond dans la configuration de la slide : `"background": "#87CEEB"`
- La gomme restaurera cette couleur lors de l'effacement

## Fichiers requis

Pour utiliser le mode gomme, assurez-vous d'avoir :
- `/data/images/eraser.png` : Image de la gomme
- `/data/images/eraser-mask.png` : Masque de la gomme

Ces fichiers sont utilisés pour afficher la gomme pendant l'animation.

## Notes techniques

### Compatibilité
- ✅ Fonctionne avec tous les types de couches (image, shape, text)
- ✅ Compatible avec les animations d'entrée/sortie
- ✅ Supporte tous les arrière-plans colorés

### Performance
- Le mode `eraser_coloring` utilise un traitement vectorisé pour de meilleures performances
- Les pixels sont effacés par segments pour équilibrer fluidité et vitesse

### Différences avec `intelligent_eraser`
- `mode: "eraser_coloring"` : Anime l'effacement progressif
- `intelligent_eraser: true` : Efface instantanément avant de dessiner

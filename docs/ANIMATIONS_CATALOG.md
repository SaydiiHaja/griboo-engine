# Catalogue Complet des Animations, Effets et Transitions

## 📑 Table des Matières

1. [Vue d'Ensemble](#vue-densemble)
2. [Animations d'Entrée (Entrance Animations)](#animations-dentrée-entrance-animations)
3. [Animations de Sortie (Exit Animations)](#animations-de-sortie-exit-animations)
4. [Transitions entre Scènes](#transitions-entre-scènes)
5. [Fonctions d'Easing](#fonctions-deasing)
6. [Modes d'Animation](#modes-danimation)
7. [Guide de Référence Rapide](#guide-de-référence-rapide)
8. [Exemples Pratiques](#exemples-pratiques)
9. [Cas d'Usage et Recettes](#cas-dusage-et-recettes)

---

## Vue d'Ensemble

Ce document catalogue **toutes** les animations, effets et transitions disponibles dans le système whiteboard. Le système supporte maintenant:

- ✅ **40+ animations d'entrée** - Comment les éléments apparaissent
- ✅ **13 animations de sortie** - Comment les éléments disparaissent  
- ✅ **35+ transitions de scène** - Comment passer d'une scène à l'autre
- ✅ **12 fonctions d'easing** - Contrôle du timing et du mouvement
- ✅ **7 modes d'animation** - Styles de dessin différents

**Total: 100+ effets d'animation disponibles!**

---

## Animations d'Entrée (Entrance Animations)

Les animations d'entrée contrôlent comment les éléments (layers) apparaissent dans une scène.

### Catégorie: Fondus (Fades)

| Nom | Description | Durée Recommandée | Easing Suggéré | Exemple d'Usage |
|-----|-------------|-------------------|----------------|-----------------|
| `fade_in` | Apparition progressive depuis blanc | 0.5-1.5s | ease_in_out | Texte, images générales |
| `fadewhite` | Alias pour fade_in | 0.5-1.5s | ease_in_out | - |
| `fadeblack` | Apparition progressive depuis noir | 0.5-1.5s | ease_in_out | Effet dramatique, transitions sombres |

**Configuration exemple:**
```json
{
  "entrance_animation": {
    "type": "fade_in",
    "duration": 1.0
  }
}
```

---

### Catégorie: Glissements (Slides)

| Nom | Description | Durée Recommandée | Easing Suggéré | Exemple d'Usage |
|-----|-------------|-------------------|----------------|-----------------|
| `slide_in_left` | Glisse depuis la gauche | 0.5-1.0s | ease_out | Menus, panneaux latéraux |
| `slide_in_right` | Glisse depuis la droite | 0.5-1.0s | ease_out | Info boxes, sidebars |
| `slide_in_top` | Glisse depuis le haut | 0.5-1.0s | ease_out | Headers, titres |
| `slide_in_bottom` | Glisse depuis le bas | 0.5-1.0s | ease_out | Footers, sous-titres |
| `slideleft` | Alias pour slide_in_right | 0.5-1.0s | ease_out | - |
| `slideright` | Alias pour slide_in_left | 0.5-1.0s | ease_out | - |
| `slideup` | Alias pour slide_in_bottom | 0.5-1.0s | ease_out | - |
| `slidedown` | Alias pour slide_in_top | 0.5-1.0s | ease_out | - |

**Configuration exemple:**
```json
{
  "entrance_animation": {
    "type": "slide_in_left",
    "duration": 0.8
  }
}
```

---

### Catégorie: Glissements Lisses (Smooth Slides)

| Nom | Description | Durée Recommandée | Easing | Exemple d'Usage |
|-----|-------------|-------------------|--------|-----------------|
| `smoothleft` | Glissement lisse depuis droite | 0.8-1.5s | ease_in_out (auto) | Animations professionnelles |
| `smoothright` | Glissement lisse depuis gauche | 0.8-1.5s | ease_in_out (auto) | Présentations élégantes |
| `smoothup` | Glissement lisse depuis bas | 0.8-1.5s | ease_in_out (auto) | Transitions douces |
| `smoothdown` | Glissement lisse depuis haut | 0.8-1.5s | ease_in_out (auto) | Effets fluides |

**Configuration exemple:**
```json
{
  "entrance_animation": {
    "type": "smoothleft",
    "duration": 1.2
  }
}
```

---

### Catégorie: Zooms et Échelles

| Nom | Description | Durée Recommandée | Easing Suggéré | Exemple d'Usage |
|-----|-------------|-------------------|----------------|-----------------|
| `zoom_in` | Zoom depuis 50% à 100% | 0.5-1.0s | ease_out | Logos, éléments importants |
| `distance` | Zoom depuis 10% (très loin) | 1.0-2.0s | ease_out | Effets dramatiques |
| `bounce_in` | Entrée avec effet de rebond élastique | 0.8-1.5s | bounce_out (auto) | Éléments ludiques, joyeux |
| `scale_pulse` | Effet pulsation/battement de cœur | 0.8-1.5s | ease_in_out (auto) | Notifications, alertes |
| `elastic_in` | Entrée avec effet élastique (overshoot) | 1.0-1.8s | elastic_out (auto) | Boutons, éléments interactifs |

**Configuration exemple:**
```json
{
  "entrance_animation": {
    "type": "bounce_in",
    "duration": 1.0
  }
}
```

---

### Catégorie: Rotations et Flips

| Nom | Description | Durée Recommandée | Easing Suggéré | Exemple d'Usage |
|-----|-------------|-------------------|----------------|-----------------|
| `rotate_in` | Rotation depuis 360° avec zoom | 0.8-1.5s | ease_out | Logos, badges |
| `spin_in` | Alias pour rotate_in | 0.8-1.5s | ease_out | - |
| `flip_in_x` | Flip horizontal (effet 3D) | 0.6-1.2s | ease_out | Cartes, panels |
| `flip_in_horizontal` | Alias pour flip_in_x | 0.6-1.2s | ease_out | - |
| `flip_in_y` | Flip vertical (effet 3D) | 0.6-1.2s | ease_out | Cartes, révélations |
| `flip_in_vertical` | Alias pour flip_in_y | 0.6-1.2s | ease_out | - |

**Configuration exemple:**
```json
{
  "entrance_animation": {
    "type": "rotate_in",
    "duration": 1.0
  }
}
```

---

### Catégorie: Révélations et Balayages

| Nom | Description | Durée Recommandée | Easing Suggéré | Exemple d'Usage |
|-----|-------------|-------------------|----------------|-----------------|
| `reveal` | Révélation progressive de haut en bas | 0.8-1.5s | linear | Rideau qui tombe |
| `wipeleft` | Balayage de droite à gauche | 0.5-1.0s | linear | Page qui tourne |
| `wiperight` | Balayage de gauche à droite | 0.5-1.0s | linear | Page qui tourne |
| `wipeup` | Balayage de bas en haut | 0.5-1.0s | linear | Store qui monte |
| `wipedown` | Balayage de haut en bas | 0.5-1.0s | linear | Store qui descend |

**Configuration exemple:**
```json
{
  "entrance_animation": {
    "type": "wipeleft",
    "duration": 0.8
  }
}
```

---

### Catégorie: Effets Circulaires

| Nom | Description | Durée Recommandée | Easing Suggéré | Exemple d'Usage |
|-----|-------------|-------------------|----------------|-----------------|
| `circleopen` | Ouverture circulaire depuis centre | 0.8-1.2s | ease_out | Iris de caméra |
| `circlecrop` | Alias pour circleopen | 0.8-1.2s | ease_out | - |
| `circleclose` | Fermeture circulaire vers centre (inversé) | 0.8-1.2s | ease_in | Effet inverse |
| `rectcrop` | Révélation rectangulaire depuis centre | 0.8-1.2s | ease_out | Zoom rectangulaire |

**Configuration exemple:**
```json
{
  "entrance_animation": {
    "type": "circleopen",
    "duration": 1.0
  }
}
```

---

### Catégorie: Effets Visuels

| Nom | Description | Durée Recommandée | Easing Suggéré | Exemple d'Usage |
|-----|-------------|-------------------|----------------|-----------------|
| `blur_in` | Flou vers net (effet focus) | 0.8-1.5s | ease_out | Photos, images importantes |
| `focus_in` | Alias pour blur_in | 0.8-1.5s | ease_out | - |

**Configuration exemple:**
```json
{
  "entrance_animation": {
    "type": "blur_in",
    "duration": 1.2
  }
}
```

---

### Catégorie: Effets avec Main

| Nom | Description | Durée Recommandée | Easing Suggéré | Exemple d'Usage |
|-----|-------------|-------------------|----------------|-----------------|
| `push_from_left` | Main pousse l'élément depuis la gauche | 1.0-1.5s | ease_out | Objets poussés physiquement |
| `push_from_right` | Main pousse l'élément depuis la droite | 1.0-1.5s | ease_out | Interactions physiques |
| `push_from_top` | Main pousse l'élément depuis le haut | 1.0-1.5s | ease_out | Effets de gravité |
| `push_from_bottom` | Main pousse l'élément depuis le bas | 1.0-1.5s | ease_out | Effets de soulèvement |

**Configuration exemple:**
```json
{
  "entrance_animation": {
    "type": "push_from_left",
    "duration": 1.2
  }
}
```

---

### Catégorie: Effets Spéciaux

| Nom | Description | Durée Recommandée | Easing Suggéré | Exemple d'Usage |
|-----|-------------|-------------------|----------------|-----------------|
| `back_in` | Glissement avec léger overshoot | 0.8-1.2s | back_out (auto) | Boutons, éléments interactifs |

**Configuration exemple:**
```json
{
  "entrance_animation": {
    "type": "back_in",
    "duration": 1.0
  }
}
```

---

### Catégorie: Instantané

| Nom | Description | Durée | Easing | Exemple d'Usage |
|-----|-------------|-------|--------|-----------------|
| `pop` | Apparition instantanée | 0s | none | Éléments statiques |
| `appear` | Alias pour pop | 0s | none | Watermarks, logos |

**Configuration exemple:**
```json
{
  "entrance_animation": {
    "type": "pop",
    "duration": 0
  }
}
```

---

## Animations de Sortie (Exit Animations)

Les animations de sortie contrôlent comment les éléments disparaissent d'une scène.

### Liste Complète

| Nom | Description | Durée Recommandée | Easing Suggéré | Inverse de |
|-----|-------------|-------------------|----------------|------------|
| `fade_out` | Disparition progressive vers blanc | 0.5-1.0s | ease_in_out | fade_in |
| `slide_out_left` | Glisse vers la gauche | 0.5-1.0s | ease_in | slide_in_left |
| `slide_out_right` | Glisse vers la droite | 0.5-1.0s | ease_in | slide_in_right |
| `slide_out_top` | Glisse vers le haut | 0.5-1.0s | ease_in | slide_in_top |
| `slide_out_bottom` | Glisse vers le bas | 0.5-1.0s | ease_in | slide_in_bottom |
| `zoom_out` | Zoom vers l'extérieur (150%) | 0.5-1.0s | ease_in | zoom_in |
| `bounce_out` | Sortie avec effet de rebond | 0.8-1.5s | bounce_in (auto) | bounce_in |
| `rotate_out` | Rotation vers 360° avec zoom out | 0.8-1.5s | ease_in | rotate_in |
| `spin_out` | Alias pour rotate_out | 0.8-1.5s | ease_in | spin_in |
| `flip_out_x` | Flip horizontal (effet 3D) | 0.6-1.2s | ease_in | flip_in_x |
| `flip_out_horizontal` | Alias pour flip_out_x | 0.6-1.2s | ease_in | - |
| `flip_out_y` | Flip vertical (effet 3D) | 0.6-1.2s | ease_in | flip_in_y |
| `flip_out_vertical` | Alias pour flip_out_y | 0.6-1.2s | ease_in | - |
| `scale_out` | Réduction avec fondu | 0.6-1.0s | ease_in | - |
| `blur_out` | Net vers flou avec fondu | 0.8-1.5s | ease_in | blur_in |
| `focus_out` | Alias pour blur_out | 0.8-1.5s | ease_in | focus_in |
| `elastic_out` | Sortie avec effet élastique | 1.0-1.8s | elastic_in (auto) | elastic_in |

**Configuration exemple:**
```json
{
  "exit_animation": {
    "type": "fade_out",
    "duration": 0.8
  }
}
```

---

## Transitions entre Scènes

Les transitions définissent le passage d'une scène (slide) à la suivante.

### Catégorie: Fondus

| Nom | Description | Durée Recommandée | Exemple d'Usage |
|-----|-------------|-------------------|-----------------|
| `fade` | Fondu croisé standard | 0.3-0.8s | Transition douce universelle |
| `fade_to_black` | Fondu au noir puis apparition | 0.5-1.0s | Transitions dramatiques |
| `fadeblack` | Alias pour fade_to_black | 0.5-1.0s | - |
| `fade_to_white` | Fondu au blanc puis apparition | 0.5-1.0s | Transitions lumineuses |
| `fadewhite` | Alias pour fade_to_white | 0.5-1.0s | - |
| `crossfade_blur` | Fondu croisé avec flou progressif | 0.5-1.2s | Transitions artistiques |

---

### Catégorie: Poussées (Push)

| Nom | Description | Durée Recommandée | Exemple d'Usage |
|-----|-------------|-------------------|-----------------|
| `push_left` | Pousse la scène vers la gauche | 0.5-1.0s | Défilement horizontal |
| `push_right` | Pousse la scène vers la droite | 0.5-1.0s | Défilement horizontal inverse |
| `push_up` | Pousse la scène vers le haut | 0.5-1.0s | Défilement vertical |
| `push_top` | Alias pour push_up | 0.5-1.0s | - |
| `push_down` | Pousse la scène vers le bas | 0.5-1.0s | Défilement vertical inverse |
| `push_bottom` | Alias pour push_down | 0.5-1.0s | - |

---

### Catégorie: Balayages (Wipe)

| Nom | Description | Durée Recommandée | Exemple d'Usage |
|-----|-------------|-------------------|-----------------|
| `wipe` | Balayage de gauche à droite | 0.3-0.8s | Page qui tourne |
| `wipe_left` | Balayage de droite à gauche | 0.3-0.8s | Page qui tourne (inverse) |
| `wipeleft` | Alias pour wipe_left | 0.3-0.8s | - |
| `wipe_right` | Balayage de gauche à droite | 0.3-0.8s | Page qui tourne |
| `wiperight` | Alias pour wipe_right | 0.3-0.8s | - |
| `wipe_up` | Balayage de bas en haut | 0.3-0.8s | Store qui monte |
| `wipeup` | Alias pour wipe_up | 0.3-0.8s | - |
| `wipe_down` | Balayage de haut en bas | 0.3-0.8s | Store qui descend |
| `wipedown` | Alias pour wipe_down | 0.3-0.8s | - |
| `diagonal_wipe` | Balayage diagonal (coin à coin) | 0.5-1.0s | Effet diagonal créatif |

---

### Catégorie: Effets Spéciaux

| Nom | Description | Durée Recommandée | Exemple d'Usage |
|-----|-------------|-------------------|-----------------|
| `iris` | Ouverture circulaire (iris de caméra) | 0.5-1.0s | Effet cinéma classique |
| `zoom_out_in` | Zoom arrière puis avant | 0.8-1.5s | Changement dynamique |
| `zoom` | Alias pour zoom_out_in | 0.8-1.5s | - |
| `reveal` | Révélation progressive de haut en bas | 0.5-1.0s | Rideau qui se lève |
| `slide` | Glissement complet de la scène | 0.5-1.0s | Diaporama |
| `scene_slide` | Alias pour slide | 0.5-1.0s | - |
| `pan` | Panoramique (fondu avec contexte) | 0.5-1.0s | Mouvement de caméra |
| `camera_move` | Alias pour pan | 0.5-1.0s | - |
| `dissolve` | Dissolution avec léger zoom | 0.6-1.2s | Effet cinématographique |
| `morph` | Alias pour dissolve | 0.6-1.2s | - |

---

### Catégorie: Effets de Forme

| Nom | Description | Durée Recommandée | Exemple d'Usage |
|-----|-------------|-------------------|-----------------|
| `box_in` | Rectangle qui grandit depuis le centre | 0.5-1.0s | Effet de cadrage |
| `box_out` | Rectangle qui rétrécit vers le centre | 0.5-1.0s | Effet de zoom inverse |
| `clock_wipe` | Balayage circulaire (comme une horloge) | 0.8-1.5s | Effet temporel |
| `radial_wipe` | Alias pour clock_wipe | 0.8-1.5s | - |

---

### Catégorie: Rotations

| Nom | Description | Durée Recommandée | Exemple d'Usage |
|-----|-------------|-------------------|-----------------|
| `rotate_transition` | Rotation 3D entre scènes | 1.0-2.0s | Effet moderne |
| `spin_transition` | Alias pour rotate_transition | 1.0-2.0s | - |

---

### Aucune Transition

| Nom | Description |
|-----|-------------|
| `none` | Pas de transition, changement instantané |

**Configuration exemple:**
```json
{
  "transitions": [
    {
      "after_slide": 0,
      "type": "crossfade_blur",
      "duration": 0.8
    }
  ]
}
```

---

## Fonctions d'Easing

Les fonctions d'easing contrôlent l'accélération et la décélération des animations.

### Liste Complète

| Nom | Description | Caractéristiques | Meilleur Usage |
|-----|-------------|------------------|----------------|
| `linear` | Vitesse constante | Pas d'accélération | Balayages simples |
| `ease_in` | Démarrage lent (quadratique) | Accélération progressive | Débuts doux |
| `ease_out` | Fin lente (quadratique) | Décélération progressive | Arrivées douces |
| `ease_in_out` | Lent au début et à la fin | Accél puis décél | Mouvements naturels |
| `ease_in_cubic` | Démarrage très lent (cubique) | Forte accélération | Effets dramatiques |
| `ease_out_cubic` | Fin très lente (cubique) | Forte décélération | Atterrissages doux |
| `bounce_in` | Rebond au début | Effet de rebond inversé | Entrées ludiques |
| `bounce_out` | Rebond à la fin | Effet de rebond naturel | Sorties ludiques |
| `bounce_in_out` | Rebond aux deux extrémités | Double rebond | Effets très dynamiques |
| `elastic_in` | Élastique au début | Overshoot puis retour | Entrées élastiques |
| `elastic_out` | Élastique à la fin | Overshoot puis retour | Sorties élastiques |
| `elastic_in_out` | Élastique aux deux extrémités | Double overshoot | Effets très élastiques |
| `back_in` | Léger recul au début | Petit overshoot | Anticipation |
| `back_out` | Léger dépassement à la fin | Petit overshoot | Dépassement doux |
| `back_in_out` | Overshoot aux deux extrémités | Double overshoot | Mouvements expressifs |

### Visualisation

```
linear:         ────────────────────
ease_in:        ╰────────────────────
ease_out:       ────────────────────╮
ease_in_out:    ╰──────────────────╮
bounce_out:     ─────╮╭─╮╭╮││
elastic_out:    ─────╮╭╮─╮╭─╮
back_out:       ────────────────╮─╯
```

**Configuration exemple:**
```json
{
  "entrance_animation": {
    "type": "slide_in_left",
    "duration": 1.0,
    "easing": "ease_out"
  }
}
```

---

## Modes d'Animation

Les modes d'animation contrôlent comment le contenu est dessiné.

| Mode | Description | Vitesse | Idéal pour |
|------|-------------|---------|------------|
| `draw` | Dessin tile par tile classique | Moyenne | Dessins détaillés, illustrations |
| `erase` | Effacement tile par tile | Moyenne | Effets de révélation inverse |
| `flood_fill` | Remplissage par régions connectées | Rapide | Logos, icônes, formes simples |
| `coloriage` | Coloriage progressif (patterns) | Lente | Dessins à colorier, art coloré |
| `path_follow` | Animation point par point avec main | Variable | Signatures, calligraphie, réaliste |
| `path_follow_then_color` | Contours puis remplissage auto | Variable | SVG, dessins colorés |
| `static` | Affichage instantané | Instantanée | Watermarks, logos statiques |

**Configuration exemple:**
```json
{
  "mode": "path_follow",
  "skip_rate": 3
}
```

---

## Guide de Référence Rapide

### Animations par Catégorie

#### Subtiles et Professionnelles
- `fade_in`, `fade_out`
- `smoothleft`, `smoothright`, `smoothup`, `smoothdown`
- `slide_in_*`, `slide_out_*`

#### Dynamiques et Énergiques
- `zoom_in`, `zoom_out`
- `bounce_in`, `bounce_out`
- `rotate_in`, `rotate_out`
- `distance`

#### Ludiques et Créatives
- `bounce_in`, `bounce_out`
- `elastic_in`, `elastic_out`
- `scale_pulse`
- `flip_in_*`, `flip_out_*`

#### Techniques et Spécialisées
- `blur_in`, `blur_out`
- `push_from_*`
- `back_in`
- `circleopen`, `circleclose`

### Transitions par Style

#### Classiques et Universelles
- `fade`
- `wipe`, `wipe_*`
- `push_left`, `push_right`

#### Cinématiques
- `iris`
- `fade_to_black`, `fade_to_white`
- `zoom_out_in`
- `dissolve`

#### Modernes et Créatives
- `crossfade_blur`
- `rotate_transition`
- `clock_wipe`
- `diagonal_wipe`

### Durées Recommandées par Contexte

| Contexte | Durée Suggérée | Easing Suggéré |
|----------|----------------|----------------|
| Texte court | 0.5-0.8s | ease_out |
| Texte long | 1.0-1.5s | ease_in_out |
| Images/Photos | 0.8-1.2s | ease_out |
| Logos | 1.0-1.5s | bounce_out, elastic_out |
| Éléments UI | 0.3-0.6s | ease_out |
| Transitions de scène | 0.5-1.0s | ease_in_out |
| Effets dramatiques | 1.5-2.5s | ease_in_cubic |

---

## Exemples Pratiques

### Exemple 1: Présentation Professionnelle

```json
{
  "slides": [
    {
      "index": 0,
      "duration": 10,
      "layers": [
        {
          "image_path": "title.png",
          "mode": "static",
          "entrance_animation": {
            "type": "fade_in",
            "duration": 1.0
          }
        },
        {
          "type": "text",
          "text_config": {
            "text": "Bienvenue",
            "font": "Arial",
            "size": 72,
            "color": "#2C3E50"
          },
          "entrance_animation": {
            "type": "smoothleft",
            "duration": 1.2
          },
          "z_index": 2
        }
      ]
    }
  ],
  "transitions": [
    {
      "after_slide": 0,
      "type": "fade",
      "duration": 0.5
    }
  ]
}
```

### Exemple 2: Animation Dynamique et Ludique

```json
{
  "slides": [
    {
      "index": 0,
      "duration": 8,
      "layers": [
        {
          "image_path": "logo.png",
          "mode": "static",
          "entrance_animation": {
            "type": "bounce_in",
            "duration": 1.5
          }
        },
        {
          "image_path": "badge.png",
          "position": {"x": 100, "y": 100},
          "mode": "static",
          "entrance_animation": {
            "type": "rotate_in",
            "duration": 1.2
          },
          "exit_animation": {
            "type": "rotate_out",
            "duration": 1.0
          }
        }
      ]
    }
  ],
  "transitions": [
    {
      "after_slide": 0,
      "type": "zoom_out_in",
      "duration": 1.0
    }
  ]
}
```

### Exemple 3: Effet Dramatique

```json
{
  "slides": [
    {
      "index": 0,
      "duration": 12,
      "layers": [
        {
          "image_path": "hero.png",
          "mode": "draw",
          "skip_rate": 5,
          "entrance_animation": {
            "type": "distance",
            "duration": 2.0
          }
        }
      ]
    }
  ],
  "transitions": [
    {
      "after_slide": 0,
      "type": "fade_to_black",
      "duration": 1.0
    }
  ]
}
```

### Exemple 4: Transitions Créatives

```json
{
  "transitions": [
    {
      "after_slide": 0,
      "type": "crossfade_blur",
      "duration": 0.8
    },
    {
      "after_slide": 1,
      "type": "rotate_transition",
      "duration": 1.5
    },
    {
      "after_slide": 2,
      "type": "clock_wipe",
      "duration": 1.0
    }
  ]
}
```

---

## Cas d'Usage et Recettes

### Cas d'Usage 1: Vidéo Marketing

**Objectif:** Présentation de produit dynamique et professionnelle

**Recette:**
- **Animations d'entrée:** `smoothleft` (1.0s) pour le texte, `zoom_in` (0.8s) pour les images
- **Modes:** `static` pour les images, `draw` pour les illustrations
- **Transitions:** `fade` (0.5s) entre sections, `zoom_out_in` (1.0s) pour les changements majeurs
- **Easing:** `ease_out` pour les entrées, `ease_in_out` pour les transitions

```json
{
  "layers": [
    {
      "image_path": "product.png",
      "mode": "static",
      "entrance_animation": {"type": "zoom_in", "duration": 0.8}
    }
  ]
}
```

---

### Cas d'Usage 2: Tutoriel Éducatif

**Objectif:** Explication claire et progressive

**Recette:**
- **Animations d'entrée:** `slide_in_left` (0.8s), `fade_in` (1.0s)
- **Modes:** `draw` pour les diagrammes, `path_follow` pour les flèches
- **Transitions:** `wipe` (0.5s), `reveal` (0.8s)
- **Easing:** `ease_out` partout pour la clarté

```json
{
  "layers": [
    {
      "type": "shape",
      "shape_config": {"shape": "arrow", "start": [100, 100], "end": [500, 100]},
      "mode": "draw",
      "entrance_animation": {"type": "slide_in_left", "duration": 0.8}
    }
  ]
}
```

---

### Cas d'Usage 3: Vidéo Ludique/Jeu

**Objectif:** Animations fun et engageantes

**Recette:**
- **Animations d'entrée:** `bounce_in` (1.5s), `elastic_in` (1.5s), `rotate_in` (1.2s)
- **Animations de sortie:** `bounce_out` (1.0s), `spin_out` (1.0s)
- **Modes:** `flood_fill` pour les icônes, `coloriage` pour les personnages
- **Transitions:** `rotate_transition` (1.5s), `zoom_out_in` (1.0s)
- **Easing:** `bounce_out`, `elastic_out` pour les animations

```json
{
  "layers": [
    {
      "image_path": "character.png",
      "mode": "flood_fill",
      "entrance_animation": {"type": "bounce_in", "duration": 1.5}
    }
  ]
}
```

---

### Cas d'Usage 4: Présentation Corporate

**Objectif:** Élégance et professionnalisme

**Recette:**
- **Animations d'entrée:** `fade_in` (1.0s), `smoothleft` (1.2s)
- **Animations de sortie:** `fade_out` (0.8s)
- **Modes:** `static` principalement
- **Transitions:** `fade` (0.5s), `crossfade_blur` (0.8s)
- **Easing:** `ease_in_out` partout

```json
{
  "layers": [
    {
      "type": "text",
      "text_config": {"text": "Notre Vision", "font": "Helvetica", "size": 64},
      "entrance_animation": {"type": "fade_in", "duration": 1.0}
    }
  ]
}
```

---

### Cas d'Usage 5: Vidéo Cinématique

**Objectif:** Effets dramatiques et immersifs

**Recette:**
- **Animations d'entrée:** `distance` (2.0s), `fadeblack` (1.5s), `blur_in` (1.5s)
- **Animations de sortie:** `blur_out` (1.5s)
- **Transitions:** `fade_to_black` (1.0s), `iris` (1.0s), `dissolve` (1.2s)
- **Easing:** `ease_in_cubic`, `ease_out_cubic` pour les effets lents

```json
{
  "layers": [
    {
      "image_path": "hero_shot.png",
      "mode": "draw",
      "entrance_animation": {"type": "distance", "duration": 2.0}
    }
  ],
  "transitions": [{"type": "fade_to_black", "duration": 1.0}]
}
```

---

## Meilleures Pratiques

### ✅ À Faire

1. **Cohérence:** Utilisez des animations similaires pour des éléments similaires
2. **Hiérarchie:** Animations plus importantes pour les éléments principaux
3. **Timing:** Laissez respirer entre les animations (0.3-0.5s de pause)
4. **Simplicité:** Privilégiez les animations subtiles pour la lisibilité
5. **Context:** Adaptez l'animation au message et au public

### ❌ À Éviter

1. **Animations trop rapides:** < 0.2s sont difficiles à percevoir
2. **Animations trop longues:** > 2.5s peuvent ennuyer
3. **Trop d'effets différents:** Créent une incohérence visuelle
4. **Effets complexes sur texte court:** Exagéré et distrayant
5. **Abus d'effets ludiques:** Dans un contexte professionnel

---

## Compatibilité VideoScribe/Doodly

| Effet VideoScribe/Doodly | Équivalent API | Notes |
|--------------------------|----------------|-------|
| Draw | `mode: "draw"` | Mode de layer |
| Sketch | `mode: "draw"` | Identique |
| Hand Writing | `mode: "path_follow"` | Mode de layer |
| Move In | `push_from_*` | entrance_animation |
| Fade In | `fade_in` | entrance_animation |
| Pop | `pop` | entrance_animation |
| Zoom In | `zoom_in` | entrance_animation |
| Morph | `dissolve` | Scene transition |
| Pan | `pan` | Scene transition |
| Zoom | `zoom_out_in` | Scene transition |
| Erase | `mode: "erase"` | Mode de layer |

---

## Résumé des Statistiques

- ✅ **40 animations d'entrée** disponibles
- ✅ **13 animations de sortie** disponibles
- ✅ **35 transitions de scène** disponibles
- ✅ **12 fonctions d'easing** disponibles
- ✅ **7 modes d'animation** disponibles
- ✅ **100+ effets totaux** disponibles

---

**Version:** 2.0  
**Dernière mise à jour:** 2025-11-03  
**Auteur:** GitHub Copilot  
**Status:** ✅ Production Ready

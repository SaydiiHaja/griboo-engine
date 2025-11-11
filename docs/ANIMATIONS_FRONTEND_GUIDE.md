# Guide d'Implémentation des Animations pour le Frontend

## Vue d'ensemble

Ce guide documente toutes les animations disponibles pour l'implémentation côté frontend. Le système supporte maintenant **100+ animations** inspirées de animate.css, incluant des effets d'entrée (entrance), de sortie (exit) et des transitions entre scènes.

## Table des Matières

1. [Animations d'Entrée (Entrance Animations)](#animations-dentrée)
2. [Animations de Sortie (Exit Animations)](#animations-de-sortie)
3. [Transitions entre Scènes](#transitions-entre-scènes)
4. [Configuration JSON](#configuration-json)
5. [Exemples Pratiques](#exemples-pratiques)

---

## Animations d'Entrée

### Format JSON

```json
{
  "entrance_animation": {
    "type": "animation_name",
    "duration": 1.0
  }
}
```

### Liste Complète des Animations d'Entrée

#### Attention Seekers (Effets d'Attention)

Ces animations attirent l'attention sur l'élément qui reste en place:

| Nom | Description | Durée Recommandée |
|-----|-------------|-------------------|
| `bounce` | Rebond en place | 0.8-1.5s |
| `flash` | Clignotement alternant opacité | 0.8-1.2s |
| `pulse` | Pulsation (scale up/down) | 0.8-1.5s |
| `rubberBand` | Effet élastique stretch/squash | 1.0-1.5s |
| `shakeX` | Secousse horizontale | 0.8-1.2s |
| `shakeY` | Secousse verticale | 0.8-1.2s |
| `headShake` | Secousse de tête (rotation) | 1.0-1.5s |
| `swing` | Balancement pendule | 1.0-1.5s |
| `tada` | Effet "tada" (scale + rotation) | 1.0-1.5s |
| `wobble` | Oscillation vague | 1.0-1.5s |
| `jello` | Effet gelée (skew) | 1.0-1.5s |
| `heartBeat` | Battement de cœur (double pulse) | 1.0-1.8s |

**Exemple:**
```json
{
  "type": "image",
  "path": "logo.png",
  "entrance_animation": {
    "type": "bounce",
    "duration": 1.0
  }
}
```

#### Bounce Entrances (Entrées avec Rebond)

Animations d'entrée avec effet de rebond élastique:

| Nom | Description | Direction |
|-----|-------------|-----------|
| `bounceIn` | Rebond depuis le centre | Centre |
| `bounceInDown` | Rebond depuis le haut | ↓ |
| `bounceInUp` | Rebond depuis le bas | ↑ |
| `bounceInLeft` | Rebond depuis la gauche | → |
| `bounceInRight` | Rebond depuis la droite | ← |

**Exemple:**
```json
{
  "entrance_animation": {
    "type": "bounceInLeft",
    "duration": 1.0
  }
}
```

#### Fade Entrances (Entrées en Fondu)

Apparitions progressives avec fondu:

##### Fade Simples

| Nom | Description |
|-----|-------------|
| `fadeIn` | Fondu simple depuis blanc |
| `fade_in` | Alias de fadeIn |
| `fadewhite` | Fondu depuis blanc |
| `fadeblack` | Fondu depuis noir |

##### Fade avec Direction

| Nom | Description | Distance |
|-----|-------------|----------|
| `fadeInDown` | Fondu en glissant vers le bas | 30% |
| `fadeInDownBig` | Fondu en glissant vers le bas | 100% |
| `fadeInUp` | Fondu en glissant vers le haut | 30% |
| `fadeInUpBig` | Fondu en glissant vers le haut | 100% |
| `fadeInLeft` | Fondu depuis la gauche | 30% |
| `fadeInLeftBig` | Fondu depuis la gauche | 100% |
| `fadeInRight` | Fondu depuis la droite | 30% |
| `fadeInRightBig` | Fondu depuis la droite | 100% |

##### Fade depuis les Coins

| Nom | Description |
|-----|-------------|
| `fadeInTopLeft` | Fondu depuis le coin supérieur gauche |
| `fadeInTopRight` | Fondu depuis le coin supérieur droit |
| `fadeInBottomLeft` | Fondu depuis le coin inférieur gauche |
| `fadeInBottomRight` | Fondu depuis le coin inférieur droit |

**Exemple:**
```json
{
  "entrance_animation": {
    "type": "fadeInUpBig",
    "duration": 1.2
  }
}
```

#### Flip Entrances (Retournements)

Effets de retournement 3D:

| Nom | Description |
|-----|-------------|
| `flip` | Retournement simple (axe Y) |
| `flipInX` | Retournement horizontal (axe X) |
| `flipInY` | Retournement vertical (axe Y) |
| `flip_in_x` | Alias de flipInX |
| `flip_in_y` | Alias de flipInY |

**Exemple:**
```json
{
  "entrance_animation": {
    "type": "flipInY",
    "duration": 0.8
  }
}
```

#### LightSpeed Entrances (Vitesse Lumière)

Entrées rapides avec effet de déformation:

| Nom | Description |
|-----|-------------|
| `lightSpeedInRight` | Entrée rapide depuis la droite avec skew |
| `lightSpeedInLeft` | Entrée rapide depuis la gauche avec skew |

**Exemple:**
```json
{
  "entrance_animation": {
    "type": "lightSpeedInRight",
    "duration": 0.75
  }
}
```

#### Rotate Entrances (Rotations)

Entrées avec rotation depuis les coins:

| Nom | Description | Origine |
|-----|-------------|---------|
| `rotate_in` | Rotation depuis le centre | Centre |
| `spin_in` | Alias de rotate_in | Centre |
| `rotateInDownLeft` | Rotation depuis bas-gauche | ↙ |
| `rotateInDownRight` | Rotation depuis bas-droite | ↘ |
| `rotateInUpLeft` | Rotation depuis haut-gauche | ↖ |
| `rotateInUpRight` | Rotation depuis haut-droite | ↗ |

**Exemple:**
```json
{
  "entrance_animation": {
    "type": "rotateInDownRight",
    "duration": 1.0
  }
}
```

#### Zoom Entrances (Zooms)

Entrées avec effet de zoom:

| Nom | Description |
|-----|-------------|
| `zoom_in` | Zoom depuis 50% |
| `zoomInDown` | Zoom depuis le haut |
| `zoomInUp` | Zoom depuis le bas |
| `zoomInLeft` | Zoom depuis la gauche |
| `zoomInRight` | Zoom depuis la droite |

**Exemple:**
```json
{
  "entrance_animation": {
    "type": "zoomInDown",
    "duration": 1.0
  }
}
```

#### Slide Entrances (Glissements)

Entrées par glissement simple:

| Nom | Description |
|-----|-------------|
| `slide_in_left` | Glisse depuis la gauche |
| `slide_in_right` | Glisse depuis la droite |
| `slide_in_top` | Glisse depuis le haut |
| `slide_in_bottom` | Glisse depuis le bas |
| `slideInUp` | Glisse depuis le bas |

**Exemple:**
```json
{
  "entrance_animation": {
    "type": "slideInUp",
    "duration": 0.8
  }
}
```

#### Special Effects (Effets Spéciaux)

| Nom | Description | Durée Recommandée |
|-----|-------------|-------------------|
| `hinge` | Effet charnière (rotation et chute) | 1.5-2.0s |
| `jackInTheBox` | Effet boîte à ressort | 1.0-1.5s |
| `rollIn` | Roulement en entrée | 1.0-1.5s |

**Exemple:**
```json
{
  "entrance_animation": {
    "type": "jackInTheBox",
    "duration": 1.2
  }
}
```

---

## Animations de Sortie

### Format JSON

```json
{
  "exit_animation": {
    "type": "animation_name",
    "duration": 0.8
  }
}
```

### Liste Complète des Animations de Sortie

#### Bounce Exits (Sorties avec Rebond)

| Nom | Description |
|-----|-------------|
| `bounce_out` | Rebond sortant vers le centre |
| `bounceOut` | Alias de bounce_out |
| `bounceOutDown` | Rebond sortant vers le bas |
| `bounceOutUp` | Rebond sortant vers le haut |
| `bounceOutLeft` | Rebond sortant vers la gauche |
| `bounceOutRight` | Rebond sortant vers la droite |

**Exemple:**
```json
{
  "exit_animation": {
    "type": "bounceOutRight",
    "duration": 0.8
  }
}
```

#### Fade Exits (Sorties en Fondu)

##### Fade Simples

| Nom | Description |
|-----|-------------|
| `fade_out` | Fondu simple vers blanc |
| `fadeOut` | Alias de fade_out |

##### Fade avec Direction

| Nom | Description | Distance |
|-----|-------------|----------|
| `fadeOutDown` | Fondu en glissant vers le bas | 30% |
| `fadeOutDownBig` | Fondu en glissant vers le bas | 100% |
| `fadeOutUp` | Fondu en glissant vers le haut | 30% |
| `fadeOutUpBig` | Fondu en glissant vers le haut | 100% |
| `fadeOutLeft` | Fondu vers la gauche | 30% |
| `fadeOutLeftBig` | Fondu vers la gauche | 100% |
| `fadeOutRight` | Fondu vers la droite | 30% |
| `fadeOutRightBig` | Fondu vers la droite | 100% |

##### Fade vers les Coins

| Nom | Description |
|-----|-------------|
| `fadeOutTopLeft` | Fondu vers le coin supérieur gauche |
| `fadeOutTopRight` | Fondu vers le coin supérieur droit |
| `fadeOutBottomLeft` | Fondu vers le coin inférieur gauche |
| `fadeOutBottomRight` | Fondu vers le coin inférieur droit |

**Exemple:**
```json
{
  "exit_animation": {
    "type": "fadeOutDownBig",
    "duration": 1.0
  }
}
```

#### Flip Exits (Retournements)

| Nom | Description |
|-----|-------------|
| `flip_out_x` | Retournement horizontal sortant |
| `flip_out_y` | Retournement vertical sortant |
| `flipOutX` | Alias de flip_out_x |
| `flipOutY` | Alias de flip_out_y |

**Exemple:**
```json
{
  "exit_animation": {
    "type": "flipOutY",
    "duration": 0.8
  }
}
```

#### LightSpeed Exits (Vitesse Lumière)

| Nom | Description |
|-----|-------------|
| `lightSpeedOutRight` | Sortie rapide vers la droite |
| `lightSpeedOutLeft` | Sortie rapide vers la gauche |

**Exemple:**
```json
{
  "exit_animation": {
    "type": "lightSpeedOutRight",
    "duration": 0.75
  }
}
```

#### Rotate Exits (Rotations)

| Nom | Description |
|-----|-------------|
| `rotate_out` | Rotation sortante vers le centre |
| `spin_out` | Alias de rotate_out |
| `rotateOutDownLeft` | Rotation sortante vers bas-gauche |
| `rotateOutDownRight` | Rotation sortante vers bas-droite |
| `rotateOutUpLeft` | Rotation sortante vers haut-gauche |
| `rotateOutUpRight` | Rotation sortante vers haut-droite |

**Exemple:**
```json
{
  "exit_animation": {
    "type": "rotateOutUpRight",
    "duration": 1.0
  }
}
```

#### Zoom Exits (Zooms)

| Nom | Description |
|-----|-------------|
| `zoom_out` | Zoom sortant |
| `zoomOut` | Alias de zoom_out |
| `zoomOutDown` | Zoom sortant vers le bas |
| `zoomOutUp` | Zoom sortant vers le haut |
| `zoomOutLeft` | Zoom sortant vers la gauche |
| `zoomOutRight` | Zoom sortant vers la droite |

**Exemple:**
```json
{
  "exit_animation": {
    "type": "zoomOutDown",
    "duration": 0.8
  }
}
```

#### Slide Exits (Glissements)

| Nom | Description |
|-----|-------------|
| `slide_out_left` | Glisse vers la gauche |
| `slide_out_right` | Glisse vers la droite |
| `slide_out_top` | Glisse vers le haut |
| `slide_out_bottom` | Glisse vers le bas |
| `slideOutDown` | Alias de slide_out_bottom |
| `slideOutUp` | Alias de slide_out_top |
| `slideOutLeft` | Alias de slide_out_left |
| `slideOutRight` | Alias de slide_out_right |

**Exemple:**
```json
{
  "exit_animation": {
    "type": "slideOutRight",
    "duration": 0.8
  }
}
```

#### Special Exits (Sorties Spéciales)

| Nom | Description |
|-----|-------------|
| `rollOut` | Roulement sortant |

**Exemple:**
```json
{
  "exit_animation": {
    "type": "rollOut",
    "duration": 1.0
  }
}
```

---

## Transitions entre Scènes

Les transitions s'appliquent entre deux scènes consécutives.

### Format JSON

```json
{
  "transition": {
    "type": "transition_name",
    "duration": 1.0
  }
}
```

### Liste des Transitions Disponibles

#### Transitions de Base

| Nom | Description |
|-----|-------------|
| `none` | Pas de transition |
| `fade` | Fondu croisé |
| `fadeblack` / `fade_to_black` | Fondu au noir |
| `fadewhite` / `fade_to_white` | Fondu au blanc |

#### Wipe Transitions (Balayages)

| Nom | Description |
|-----|-------------|
| `wipe` | Balayage gauche à droite |
| `wipe_left` / `wipeleft` | Balayage droite à gauche |
| `wipe_right` / `wiperight` | Balayage gauche à droite |
| `wipe_up` / `wipeup` | Balayage bas en haut |
| `wipe_down` / `wipedown` | Balayage haut en bas |

#### Push Transitions (Poussées)

| Nom | Description |
|-----|-------------|
| `push_left` | Poussée vers la gauche |
| `push_right` | Poussée vers la droite |
| `push_up` / `push_top` | Poussée vers le haut |
| `push_down` / `push_bottom` | Poussée vers le bas |

#### Transitions Spéciales

| Nom | Description |
|-----|-------------|
| `iris` / `circlecrop` / `circleopen` | Ouverture circulaire |
| `zoom` / `zoom_out_in` | Zoom out puis in |
| `reveal` | Révélation progressive |
| `slide` / `scene_slide` | Glissement de scène |
| `crossfade_blur` | Fondu croisé avec flou |
| `dissolve` / `morph` | Dissolution/morphing |
| `box_in` | Boîte qui s'agrandit |
| `box_out` | Boîte qui se réduit |
| `diagonal_wipe` | Balayage diagonal |
| `rotate_transition` / `spin_transition` | Transition en rotation |
| `clock_wipe` / `radial_wipe` | Balayage circulaire (horaire) |

#### Transitions Animate.css Style (NOUVEAU!)

| Nom | Description |
|-----|-------------|
| `bounce_transition` / `bounce` | Transition avec rebond |
| `flip_transition` / `flip` | Transition flip 3D |
| `lightspeed_transition` / `lightspeed` | Transition rapide avec skew |
| `rotate_in_out` / `rotate_diagonal` | Rotation diagonale |
| `rubber_band` / `rubberband` | Effet élastique stretch/squash |
| `swing_transition` / `swing` | Effet balancement pendule |
| `roll_transition` / `roll` | Effet roulement |
| `hinge_transition` / `hinge` | Effet charnière |
| `jack_in_box` / `jackinbox` | Effet boîte à ressort |

**Exemple:**
```json
{
  "scenes": [
    {
      "layers": [...],
      "transition": {
        "type": "push_left",
        "duration": 1.0
      }
    },
    {
      "layers": [...],
      "transition": {
        "type": "bounce_transition",
        "duration": 1.2
      }
    }
  ]
}
```

---

## Configuration JSON

### Structure Complète

```json
{
  "project_name": "Mon Projet",
  "output_path": "output.mp4",
  "scenes": [
    {
      "duration": 5.0,
      "fps": 30,
      "width": 1920,
      "height": 1080,
      "background": "#FFFFFF",
      "layers": [
        {
          "type": "image",
          "path": "image.png",
          "position": {"x": 0.5, "y": 0.5},
          "size": {"width": 800, "height": 600},
          "entrance_animation": {
            "type": "bounceInLeft",
            "duration": 1.0
          },
          "exit_animation": {
            "type": "fadeOutRight",
            "duration": 0.8
          }
        }
      ],
      "transition": {
        "type": "push_left",
        "duration": 1.0
      }
    }
  ]
}
```

### Paramètres des Animations

#### entrance_animation / exit_animation

| Paramètre | Type | Description | Valeur par Défaut |
|-----------|------|-------------|-------------------|
| `type` | string | Nom de l'animation | `"fade_in"` / `"fade_out"` |
| `duration` | number | Durée en secondes | `1.0` / `0.8` |

#### transition

| Paramètre | Type | Description | Valeur par Défaut |
|-----------|------|-------------|-------------------|
| `type` | string | Type de transition | `"none"` |
| `duration` | number | Durée en secondes | `1.0` |

---

## Exemples Pratiques

### Exemple 1: Carte de Présentation Animée

```json
{
  "layers": [
    {
      "type": "image",
      "path": "background.jpg",
      "entrance_animation": {
        "type": "fadeIn",
        "duration": 1.0
      }
    },
    {
      "type": "image",
      "path": "logo.png",
      "position": {"x": 0.5, "y": 0.3},
      "entrance_animation": {
        "type": "bounceInDown",
        "duration": 1.2
      }
    },
    {
      "type": "text",
      "text": "Bienvenue",
      "position": {"x": 0.5, "y": 0.6},
      "entrance_animation": {
        "type": "fadeInUp",
        "duration": 1.0
      }
    }
  ]
}
```

### Exemple 2: Effet Dramatique

```json
{
  "layers": [
    {
      "type": "image",
      "path": "hero-image.jpg",
      "entrance_animation": {
        "type": "zoomInDown",
        "duration": 1.5
      },
      "exit_animation": {
        "type": "zoomOutUp",
        "duration": 1.2
      }
    }
  ],
  "transition": {
    "type": "fade_to_black",
    "duration": 1.0
  }
}
```

### Exemple 3: Présentation Dynamique

```json
{
  "layers": [
    {
      "type": "image",
      "path": "slide1.png",
      "entrance_animation": {
        "type": "lightSpeedInRight",
        "duration": 0.75
      },
      "exit_animation": {
        "type": "lightSpeedOutLeft",
        "duration": 0.75
      }
    }
  ],
  "transition": {
    "type": "push_left",
    "duration": 0.8
  }
}
```

### Exemple 4: Effet Ludique

```json
{
  "layers": [
    {
      "type": "image",
      "path": "character.png",
      "entrance_animation": {
        "type": "jackInTheBox",
        "duration": 1.2
      },
      "exit_animation": {
        "type": "rollOut",
        "duration": 1.0
      }
    }
  ]
}
```

### Exemple 5: Galerie d'Images

```json
{
  "scenes": [
    {
      "layers": [
        {
          "type": "image",
          "path": "photo1.jpg",
          "entrance_animation": {
            "type": "fadeInTopLeft",
            "duration": 1.0
          }
        }
      ],
      "transition": {
        "type": "diagonal_wipe",
        "duration": 1.0
      }
    },
    {
      "layers": [
        {
          "type": "image",
          "path": "photo2.jpg",
          "entrance_animation": {
            "type": "fadeInBottomRight",
            "duration": 1.0
          }
        }
      ],
      "transition": {
        "type": "iris",
        "duration": 1.2
      }
    }
  ]
}
```

---

## Bonnes Pratiques

### Durées Recommandées

- **Attention Seekers**: 0.8 - 1.5s
- **Entrées simples**: 0.5 - 1.0s
- **Entrées complexes**: 1.0 - 1.5s
- **Sorties**: 0.6 - 1.0s (légèrement plus rapide que les entrées)
- **Transitions**: 0.8 - 1.5s

### Choix des Animations

1. **Professionnel**: fade, slide, zoom
2. **Marketing**: bounce, tada, lightSpeed
3. **Ludique**: jackInTheBox, swing, rubberBand
4. **Dramatique**: fadeblack, hinge, rotate
5. **Énergétique**: flash, pulse, heartBeat

### Cohérence

- Utilisez le même style d'animation pour des éléments similaires
- Variez les directions pour éviter la monotonie
- Les sorties doivent généralement compléter les entrées

### Performance

- Évitez trop d'animations simultanées
- Les animations simples (fade, slide) sont plus performantes
- Les effets complexes (rubberBand, jello) peuvent être plus lourds

---

## Support et Compatibilité

### Animations Testées

Toutes les animations listées dans ce document ont été implémentées et testées.

### Alias

Plusieurs animations ont des alias pour faciliter l'utilisation:
- `fadeIn` = `fade_in`
- `bounceOut` = `bounce_out`
- `flipInX` = `flip_in_x`
- Etc.

### Fallback

Si une animation n'est pas reconnue, le système utilise l'animation par défaut (fade_in ou fade_out).

---

## Ressources Supplémentaires

- [ANIMATIONS_CATALOG.md](ANIMATIONS_CATALOG.md) - Catalogue complet avec exemples visuels
- [ANIMATIONS_QUICK_REFERENCE.md](ANIMATIONS_QUICK_REFERENCE.md) - Référence rapide
- [GUIDE_COMPLET.md](GUIDE_COMPLET.md) - Documentation complète du système

---

**Version:** 2.0  
**Date:** 2025-11-08  
**Animations disponibles:** 100+

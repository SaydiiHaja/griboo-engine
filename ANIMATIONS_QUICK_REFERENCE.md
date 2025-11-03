# Guide de Référence Rapide: Animations et Effets

## 🚀 Démarrage Rapide

### Animation d'Entrée Basique
```json
{
  "entrance_animation": {
    "type": "fade_in",
    "duration": 1.0
  }
}
```

### Animation de Sortie Basique
```json
{
  "exit_animation": {
    "type": "fade_out",
    "duration": 0.8
  }
}
```

### Transition de Scène Basique
```json
{
  "transitions": [
    {
      "after_slide": 0,
      "type": "fade",
      "duration": 0.5
    }
  ]
}
```

---

## 📋 Listes des Effets par Catégorie

### Animations d'Entrée (40+)

#### Fondus
- `fade_in`, `fadewhite`, `fadeblack`

#### Glissements
- `slide_in_left`, `slide_in_right`, `slide_in_top`, `slide_in_bottom`
- `slideleft`, `slideright`, `slideup`, `slidedown` (aliases)
- `smoothleft`, `smoothright`, `smoothup`, `smoothdown` (avec easing)

#### Zooms
- `zoom_in`, `distance`, `bounce_in`, `elastic_in`

#### Rotations
- `rotate_in`, `spin_in`

#### Flips (3D)
- `flip_in_x`, `flip_in_horizontal`
- `flip_in_y`, `flip_in_vertical`

#### Effets Spéciaux
- `scale_pulse` (battement)
- `blur_in`, `focus_in` (flou)
- `back_in` (overshoot)
- `circleopen`, `circlecrop`, `circleclose`
- `rectcrop`

#### Révélations
- `reveal`, `wipeleft`, `wiperight`, `wipeup`, `wipedown`

#### Effets Main
- `push_from_left`, `push_from_right`, `push_from_top`, `push_from_bottom`

#### Instantané
- `pop`, `appear`

---

### Animations de Sortie (13)

- `fade_out`
- `slide_out_left`, `slide_out_right`, `slide_out_top`, `slide_out_bottom`
- `zoom_out`
- `bounce_out`
- `rotate_out`, `spin_out`
- `flip_out_x`, `flip_out_horizontal`
- `flip_out_y`, `flip_out_vertical`
- `scale_out`
- `blur_out`, `focus_out`
- `elastic_out`

---

### Transitions de Scène (35+)

#### Fondus
- `fade`, `fade_to_black`, `fadeblack`, `fade_to_white`, `fadewhite`
- `crossfade_blur`

#### Poussées
- `push_left`, `push_right`, `push_up`, `push_top`, `push_down`, `push_bottom`

#### Balayages
- `wipe`, `wipe_left`, `wipeleft`, `wipe_right`, `wiperight`
- `wipe_up`, `wipeup`, `wipe_down`, `wipedown`
- `diagonal_wipe`

#### Effets Spéciaux
- `iris`, `zoom_out_in`, `zoom`, `reveal`
- `slide`, `scene_slide`
- `pan`, `camera_move`
- `dissolve`, `morph`
- `box_in`, `box_out`
- `rotate_transition`, `spin_transition`
- `clock_wipe`, `radial_wipe`

#### Aucune
- `none`

---

### Fonctions d'Easing (12)

- `linear` - Vitesse constante
- `ease_in` - Démarrage lent
- `ease_out` - Fin lente (recommandé)
- `ease_in_out` - Lent au début et à la fin
- `ease_in_cubic` - Démarrage très lent
- `ease_out_cubic` - Fin très lente
- `bounce_in`, `bounce_out`, `bounce_in_out` - Rebonds
- `elastic_in`, `elastic_out`, `elastic_in_out` - Élastique
- `back_in`, `back_out`, `back_in_out` - Overshoot

---

## 🎯 Sélection Rapide par Usage

### Usage: Professionnel/Corporate
**Animations:** `fade_in`, `smoothleft`, `smoothright`  
**Transitions:** `fade`, `crossfade_blur`  
**Easing:** `ease_out`, `ease_in_out`  
**Durées:** 0.8-1.2s

### Usage: Marketing/Dynamique
**Animations:** `zoom_in`, `bounce_in`, `rotate_in`  
**Transitions:** `zoom_out_in`, `dissolve`  
**Easing:** `ease_out`, `bounce_out`  
**Durées:** 1.0-1.5s

### Usage: Éducatif/Tutoriel
**Animations:** `slide_in_left`, `fade_in`, `reveal`  
**Transitions:** `wipe`, `reveal`  
**Easing:** `ease_out`  
**Durées:** 0.6-1.0s

### Usage: Ludique/Jeu
**Animations:** `bounce_in`, `elastic_in`, `rotate_in`, `flip_in_x`  
**Transitions:** `rotate_transition`, `box_in`  
**Easing:** `bounce_out`, `elastic_out`  
**Durées:** 1.0-2.0s

### Usage: Cinématique/Dramatique
**Animations:** `distance`, `fadeblack`, `blur_in`  
**Transitions:** `fade_to_black`, `iris`, `dissolve`  
**Easing:** `ease_in_cubic`, `ease_out_cubic`  
**Durées:** 1.5-2.5s

---

## 📖 Templates Prêts à l'Emploi

### Template 1: Présentation Simple
```json
{
  "slides": [
    {
      "index": 0,
      "duration": 8,
      "layers": [
        {
          "type": "text",
          "text_config": {"text": "Mon Titre", "font": "Arial", "size": 72},
          "entrance_animation": {"type": "fade_in", "duration": 1.0}
        }
      ]
    }
  ],
  "transitions": [{"after_slide": 0, "type": "fade", "duration": 0.5}]
}
```

### Template 2: Logo Dynamique
```json
{
  "layers": [
    {
      "image_path": "logo.png",
      "mode": "static",
      "entrance_animation": {"type": "bounce_in", "duration": 1.5}
    }
  ]
}
```

### Template 3: Titre avec Effet
```json
{
  "layers": [
    {
      "type": "text",
      "text_config": {"text": "Bienvenue!", "font": "Arial", "size": 64},
      "entrance_animation": {"type": "rotate_in", "duration": 1.2},
      "exit_animation": {"type": "rotate_out", "duration": 1.0}
    }
  ]
}
```

### Template 4: Transition Créative
```json
{
  "transitions": [
    {"after_slide": 0, "type": "crossfade_blur", "duration": 0.8},
    {"after_slide": 1, "type": "rotate_transition", "duration": 1.5},
    {"after_slide": 2, "type": "clock_wipe", "duration": 1.0}
  ]
}
```

---

## ⚙️ Paramètres Recommandés

### Durées par Type d'Animation

| Type | Durée Min | Durée Max | Recommandé |
|------|-----------|-----------|------------|
| Fondus | 0.3s | 1.5s | 0.8-1.0s |
| Glissements | 0.5s | 1.5s | 0.8-1.0s |
| Zooms | 0.5s | 2.0s | 1.0-1.5s |
| Rotations | 0.8s | 2.0s | 1.0-1.5s |
| Flips | 0.6s | 1.5s | 0.8-1.2s |
| Effets Spéciaux | 1.0s | 2.5s | 1.2-2.0s |
| Transitions | 0.3s | 1.5s | 0.5-1.0s |

### Easing par Type d'Animation

| Animation | Easing Recommandé | Pourquoi |
|-----------|-------------------|----------|
| Entrées | `ease_out` | Arrivée douce |
| Sorties | `ease_in` | Départ progressif |
| Glissements | `ease_in_out` | Mouvement naturel |
| Zooms | `ease_out` | Croissance naturelle |
| Rebonds | `bounce_out` | Effet ludique |
| Élastique | `elastic_out` | Overshoot naturel |
| Transitions | `ease_in_out` | Fluidité |

---

## 🔍 Dépannage Rapide

### Mon animation ne s'affiche pas
✅ Vérifiez que `duration` > 0  
✅ Vérifiez le type d'animation est correct  
✅ Vérifiez que `mode` est défini (ex: `"mode": "static"`)

### L'animation est trop rapide
✅ Augmentez `duration` (essayez 1.0-1.5s)  
✅ Utilisez un easing plus doux (`ease_out`, `ease_in_out`)

### L'animation est saccadée
✅ Augmentez le frame_rate (30 FPS recommandé)  
✅ Réduisez la complexité de l'animation  
✅ Utilisez des animations plus simples

### Les transitions ne fonctionnent pas
✅ Vérifiez que `after_slide` correspond à l'index de slide  
✅ Vérifiez que `type` est un type de transition valide  
✅ Vérifiez que vous avez au moins 2 slides

---

## 💡 Astuces Pro

### Astuce 1: Combiner Animations
```json
{
  "entrance_animation": {"type": "zoom_in", "duration": 1.0},
  "exit_animation": {"type": "zoom_out", "duration": 0.8}
}
```

### Astuce 2: Séquencer des Éléments
Utilisez différents `z_index` et animations pour créer une séquence:
```json
{
  "layers": [
    {"entrance_animation": {"type": "fade_in", "duration": 1.0}, "z_index": 1},
    {"entrance_animation": {"type": "slide_in_left", "duration": 0.8}, "z_index": 2},
    {"entrance_animation": {"type": "bounce_in", "duration": 1.2}, "z_index": 3}
  ]
}
```

### Astuce 3: Varier les Transitions
Ne pas utiliser la même transition partout:
```json
{
  "transitions": [
    {"after_slide": 0, "type": "fade", "duration": 0.5},
    {"after_slide": 1, "type": "wipe", "duration": 0.6},
    {"after_slide": 2, "type": "zoom_out_in", "duration": 1.0}
  ]
}
```

### Astuce 4: Hiérarchiser les Animations
- Animations courtes (0.5s) pour éléments secondaires
- Animations moyennes (1.0s) pour éléments importants
- Animations longues (1.5s+) pour éléments principaux/dramatiques

---

## 🎨 Palette de Styles

### Style Minimaliste
```json
{
  "entrance_animation": {"type": "fade_in", "duration": 0.6},
  "transition": {"type": "fade", "duration": 0.3}
}
```

### Style Énergique
```json
{
  "entrance_animation": {"type": "bounce_in", "duration": 1.2},
  "transition": {"type": "zoom_out_in", "duration": 1.0}
}
```

### Style Élégant
```json
{
  "entrance_animation": {"type": "smoothleft", "duration": 1.2},
  "transition": {"type": "crossfade_blur", "duration": 0.8}
}
```

### Style Ludique
```json
{
  "entrance_animation": {"type": "elastic_in", "duration": 1.5},
  "transition": {"type": "rotate_transition", "duration": 1.5}
}
```

---

## 📞 Besoin d'Aide?

Consultez la documentation complète:
- **ANIMATIONS_CATALOG.md** - Catalogue exhaustif de tous les effets
- **ANIMATIONS_REFERENCE.md** - Référence technique détaillée
- **INTEGRATION_BACKEND_FRONTEND.md** - Guide d'intégration API

---

**Version:** 2.0  
**Dernière mise à jour:** 2025-11-03  
**Support:** Voir ANIMATIONS_CATALOG.md pour plus de détails

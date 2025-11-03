# Référence Complète des Animations et Transitions

Ce document liste toutes les animations et transitions disponibles dans le système whiteboard.

## Table des Matières

1. [Animations d'Entrée (entrance_animation)](#animations-dentrée-entrance_animation)
2. [Animations de Sortie (exit_animation)](#animations-de-sortie-exit_animation)
3. [Transitions entre Scènes](#transitions-entre-scènes)
4. [Modes d'Animation des Couches](#modes-danimation-des-couches)
5. [Correspondance avec les Logiciels Doodle](#correspondance-avec-les-logiciels-doodle)

---

## Animations d'Entrée (entrance_animation)

Ces animations contrôlent comment les éléments (layers) apparaissent dans une scène.

### Fondus

| Nom | Description | Durée Type | Exemple |
|-----|-------------|------------|---------|
| `fade_in` | Apparition progressive depuis blanc | 0.5 - 1.5s | Texte qui apparaît doucement |
| `fadewhite` | Alias pour fade_in | 0.5 - 1.5s | - |
| `fadeblack` | Apparition progressive depuis noir | 0.5 - 1.5s | Effet dramatique |

### Glissements (Slides)

| Nom | Description | Durée Type | Exemple |
|-----|-------------|------------|---------|
| `slide_in_left` | Glisse depuis la gauche | 0.5 - 1.0s | Menu latéral |
| `slide_in_right` | Glisse depuis la droite | 0.5 - 1.0s | Panneau d'info |
| `slide_in_top` | Glisse depuis le haut | 0.5 - 1.0s | Titre qui descend |
| `slide_in_bottom` | Glisse depuis le bas | 0.5 - 1.0s | Footer qui monte |
| `slideleft` | Alias pour slide_in_right | 0.5 - 1.0s | - |
| `slideright` | Alias pour slide_in_left | 0.5 - 1.0s | - |
| `slideup` | Alias pour slide_in_bottom | 0.5 - 1.0s | - |
| `slidedown` | Alias pour slide_in_top | 0.5 - 1.0s | - |

### Glissements Lisses (avec Easing)

| Nom | Description | Durée Type | Exemple |
|-----|-------------|------------|---------|
| `smoothleft` | Glissement lisse depuis droite | 0.8 - 1.5s | Animation professionnelle |
| `smoothright` | Glissement lisse depuis gauche | 0.8 - 1.5s | Animation professionnelle |
| `smoothup` | Glissement lisse depuis bas | 0.8 - 1.5s | Animation professionnelle |
| `smoothdown` | Glissement lisse depuis haut | 0.8 - 1.5s | Animation professionnelle |

### Zooms

| Nom | Description | Durée Type | Exemple |
|-----|-------------|------------|---------|
| `zoom_in` | Zoom depuis 50% à 100% | 0.5 - 1.0s | Logo qui grossit |
| `distance` | Zoom depuis 10% à 100% (très loin) | 1.0 - 2.0s | Effet dramatique |

### Révélations et Balayages

| Nom | Description | Durée Type | Exemple |
|-----|-------------|------------|---------|
| `reveal` | Révélation progressive de haut en bas | 0.8 - 1.5s | Rideau qui tombe |
| `wipeleft` | Balayage de droite à gauche | 0.5 - 1.0s | Page qui tourne |
| `wiperight` | Balayage de gauche à droite | 0.5 - 1.0s | Page qui tourne |
| `wipeup` | Balayage de bas en haut | 0.5 - 1.0s | Store qui monte |
| `wipedown` | Balayage de haut en bas | 0.5 - 1.0s | Store qui descend |

### Effets Circulaires

| Nom | Description | Durée Type | Exemple |
|-----|-------------|------------|---------|
| `circleopen` | Ouverture circulaire depuis centre | 0.8 - 1.2s | Iris de caméra |
| `circlecrop` | Alias pour circleopen | 0.8 - 1.2s | - |
| `circleclose` | Fermeture circulaire vers centre (inverse) | 0.8 - 1.2s | - |
| `rectcrop` | Révélation rectangulaire depuis centre | 0.8 - 1.2s | Zoom rectangulaire |

### Effets avec Main

| Nom | Description | Durée Type | Exemple |
|-----|-------------|------------|---------|
| `push_from_left` | Main pousse l'élément depuis la gauche | 1.0 - 1.5s | Objet poussé |
| `push_from_right` | Main pousse l'élément depuis la droite | 1.0 - 1.5s | Objet poussé |
| `push_from_top` | Main pousse l'élément depuis le haut | 1.0 - 1.5s | Objet poussé |
| `push_from_bottom` | Main pousse l'élément depuis le bas | 1.0 - 1.5s | Objet poussé |

### Instantané

| Nom | Description | Durée Type | Exemple |
|-----|-------------|------------|---------|
| `pop` | Apparition instantanée | 0s | Élément qui apparaît d'un coup |
| `appear` | Alias pour pop | 0s | - |

**Total: 31 types d'animations d'entrée**

### Exemple d'Utilisation

```json
{
  "type": "text",
  "text_config": {
    "text": "Hello World!",
    "font": "Arial",
    "size": 60
  },
  "position": {"x": 960, "y": 540},
  "entrance_animation": {
    "type": "smoothleft",
    "duration": 1.2
  }
}
```

---

## Animations de Sortie (exit_animation)

Ces animations contrôlent comment les éléments disparaissent d'une scène.

### Disponibles

| Nom | Description | Durée Type |
|-----|-------------|------------|
| `fade_out` | Disparition progressive vers blanc | 0.5 - 1.0s |
| `slide_out_left` | Glisse vers la gauche | 0.5 - 1.0s |
| `slide_out_right` | Glisse vers la droite | 0.5 - 1.0s |
| `slide_out_top` | Glisse vers le haut | 0.5 - 1.0s |
| `slide_out_bottom` | Glisse vers le bas | 0.5 - 1.0s |
| `zoom_out` | Zoom vers l'extérieur (150%) | 0.5 - 1.0s |

**Total: 6 types d'animations de sortie**

### Exemple d'Utilisation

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

Ces transitions définissent le passage d'une scène (slide) à la suivante.

### Fondus

| Nom | Description | Durée Type | Exemple |
|-----|-------------|------------|---------|
| `fade` | Fondu croisé standard | 0.3 - 0.8s | Transition douce |
| `fade_to_black` | Fondu au noir puis apparition | 0.5 - 1.0s | Transition dramatique |
| `fadeblack` | Alias pour fade_to_black | 0.5 - 1.0s | - |
| `fade_to_white` | Fondu au blanc puis apparition | 0.5 - 1.0s | Transition lumineuse |
| `fadewhite` | Alias pour fade_to_white | 0.5 - 1.0s | - |

### Poussées (Push)

| Nom | Description | Durée Type | Exemple |
|-----|-------------|------------|---------|
| `push_left` | Pousse la scène vers la gauche | 0.5 - 1.0s | Défilement horizontal |
| `push_right` | Pousse la scène vers la droite | 0.5 - 1.0s | Défilement horizontal |
| `push_up` | Pousse la scène vers le haut | 0.5 - 1.0s | Défilement vertical |
| `push_top` | Alias pour push_up | 0.5 - 1.0s | - |
| `push_down` | Pousse la scène vers le bas | 0.5 - 1.0s | Défilement vertical |
| `push_bottom` | Alias pour push_down | 0.5 - 1.0s | - |

### Balayages (Wipe)

| Nom | Description | Durée Type | Exemple |
|-----|-------------|------------|---------|
| `wipe` | Balayage de gauche à droite | 0.3 - 0.8s | Page qui tourne |
| `wipe_left` | Balayage de droite à gauche | 0.3 - 0.8s | Page qui tourne |
| `wipeleft` | Alias pour wipe_left | 0.3 - 0.8s | - |
| `wipe_right` | Balayage de gauche à droite | 0.3 - 0.8s | Page qui tourne |
| `wiperight` | Alias pour wipe_right | 0.3 - 0.8s | - |
| `wipe_up` | Balayage de bas en haut | 0.3 - 0.8s | Store qui monte |
| `wipeup` | Alias pour wipe_up | 0.3 - 0.8s | - |
| `wipe_down` | Balayage de haut en bas | 0.3 - 0.8s | Store qui descend |
| `wipedown` | Alias pour wipe_down | 0.3 - 0.8s | - |

### Effets Spéciaux

| Nom | Description | Durée Type | Exemple |
|-----|-------------|------------|---------|
| `iris` | Ouverture circulaire (iris de caméra) | 0.5 - 1.0s | Effet cinéma |
| `zoom_out_in` | Zoom arrière puis avant | 0.8 - 1.5s | Changement dynamique |
| `zoom` | Alias pour zoom_out_in | 0.8 - 1.5s | - |
| `reveal` | Révélation progressive de haut en bas | 0.5 - 1.0s | Rideau |
| `slide` | Glissement complet de la scène | 0.5 - 1.0s | Diaporama |
| `scene_slide` | Alias pour slide | 0.5 - 1.0s | - |
| `pan` | Panoramique (fondu avec contexte) | 0.5 - 1.0s | Mouvement de caméra |
| `camera_move` | Alias pour pan | 0.5 - 1.0s | - |

### Aucune Transition

| Nom | Description |
|-----|-------------|
| `none` | Pas de transition, changement instantané |

**Total: 29 types de transitions de scènes**

### Exemple d'Utilisation

```json
{
  "transitions": [
    {
      "after_slide": 0,
      "type": "push_left",
      "duration": 0.6
    },
    {
      "after_slide": 1,
      "type": "zoom_out_in",
      "duration": 1.0
    }
  ]
}
```

---

## Modes d'Animation des Couches

En plus des animations d'entrée, chaque layer peut avoir un mode d'animation qui contrôle comment le contenu est dessiné.

| Mode | Description | Vitesse | Idéal pour |
|------|-------------|---------|------------|
| `draw` | Dessin tile par tile classique | Moyenne | Dessins détaillés, illustrations |
| `erase` | Effacement tile par tile | Moyenne | Effets de révélation inverse |
| `flood_fill` | Remplissage par régions connectées | Rapide | Logos, icônes, formes simples |
| `coloriage` | Coloriage progressif (patterns) | Lente | Dessins à colorier, art coloré |
| `path_follow` | Animation point par point avec main | Variable | Signatures, calligraphie, réaliste |
| `path_follow_then_color` | Contours puis remplissage auto | Variable | SVG, dessins colorés |
| `static` | Affichage instantané | Instantanée | Watermarks, logos statiques |

### Exemple

```json
{
  "type": "image",
  "image_path": "logo.png",
  "mode": "path_follow",
  "skip_rate": 3,
  "entrance_animation": {
    "type": "zoom_in",
    "duration": 1.0
  }
}
```

---

## Correspondance avec les Logiciels Doodle

Tableau de correspondance entre les noms communs dans VideoScribe, Doodly, etc. et les types dans cette API.

### Effets d'Apparition

| Nom Logiciel Doodle | Type API | Catégorie |
|---------------------|----------|-----------|
| Draw / Sketch | `mode: "draw"` | Mode de layer |
| Hand Writing | `mode: "path_follow"` | Mode de layer |
| Move In / Place | `push_from_left/right/top/bottom` | entrance_animation |
| Slide from Left | `slide_in_left` | entrance_animation |
| Slide from Right | `slide_in_right` | entrance_animation |
| Slide from Top | `slide_in_top` | entrance_animation |
| Slide from Bottom | `slide_in_bottom` | entrance_animation |
| Fade In | `fade_in` | entrance_animation |
| Zoom In / Scale Up | `zoom_in` | entrance_animation |
| Pop / Appear | `pop` | entrance_animation |
| Morph / Transform | - | Non implémenté |
| Reveal | `reveal` | entrance_animation |
| Distance | `distance` | entrance_animation |
| Smooth Left/Right/Up/Down | `smoothleft/right/up/down` | entrance_animation |
| Wipe Left/Right/Up/Down | `wipeleft/right/up/down` | entrance_animation |
| Circle Open/Close | `circleopen/circleclose` | entrance_animation |
| Hand Painting | `mode: "draw"` + `push_from_*` | Mode + entrance_animation |

### Transitions de Scènes

| Nom Logiciel Doodle | Type API | Catégorie |
|---------------------|----------|-----------|
| Pan / Camera Move | `pan` | Scene transition |
| Zoom Out & In | `zoom_out_in` | Scene transition |
| Erase | `mode: "erase"` | Mode de layer |
| Fade | `fade` | Scene transition |
| Fade to Black | `fade_to_black` | Scene transition |
| Fade to White | `fade_to_white` | Scene transition |
| Scene Slide | `slide` ou `push_left/right` | Scene transition |
| Cut / None | `none` | Scene transition |
| Wipe | `wipe` ou `wipe_*` | Scene transition |
| Iris | `iris` | Scene transition |
| Push | `push_left/right/up/down` | Scene transition |
| Reveal | `reveal` | Scene transition |

---

## Résumé des Chiffres

- **31** animations d'entrée disponibles
- **6** animations de sortie disponibles
- **29** transitions entre scènes disponibles
- **7** modes d'animation des couches
- **Total: 73** types d'effets différents

---

## Conseils d'Utilisation

### Durées Recommandées

1. **Animations Courtes** (0.3 - 0.5s)
   - Transitions simples
   - Éléments secondaires
   - Pop/Appear instantané

2. **Animations Moyennes** (0.5 - 1.0s)
   - Entrées de texte
   - Glissements standards
   - Fondus

3. **Animations Longues** (1.0 - 2.0s)
   - Effets dramatiques (distance, zoom_out_in)
   - Animations avec main (push_from_*)
   - Effets complexes (smooth*)

### Combinaisons Efficaces

1. **Présentation Professionnelle**
   ```
   - Entrance: smoothleft (1.0s)
   - Transition: fade (0.5s)
   ```

2. **Effet Dynamique**
   ```
   - Entrance: zoom_in (0.8s)
   - Transition: zoom_out_in (1.2s)
   ```

3. **Style Doodle Classique**
   ```
   - Mode: draw
   - Entrance: push_from_left (1.0s)
   - Transition: slide (0.8s)
   ```

4. **Effet Dramatique**
   ```
   - Entrance: distance (1.5s)
   - Transition: fade_to_black (1.0s)
   ```

### Éviter

- ❌ Animations trop rapides (< 0.2s) - difficiles à voir
- ❌ Animations trop longues (> 2.0s) - ennuyeuses
- ❌ Trop d'effets différents - incohérent
- ❌ Effets complexes pour du texte court - exagéré

### Bonnes Pratiques

- ✅ Cohérence: même type d'animation pour éléments similaires
- ✅ Hiérarchie: animations plus importantes pour éléments principaux
- ✅ Timing: laisser respirer entre animations (0.3-0.5s)
- ✅ Simplicité: privilégier fade et slide pour la lisibilité

---

**Version:** 1.0  
**Dernière mise à jour:** 2025-11-03  
**Voir aussi:** [INTEGRATION_BACKEND_FRONTEND.md](INTEGRATION_BACKEND_FRONTEND.md) pour l'intégration complète

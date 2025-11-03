# Guide d'Intégration Backend-Frontend

## Vue d'ensemble

Ce document décrit l'intégration entre le backend (moteur d'animation whiteboard en Python) et le frontend pour créer des animations de type "doodle" ou "video scribing".

## Architecture

```
┌─────────────────┐
│    Frontend     │
│   (Interface)   │
└────────┬────────┘
         │ JSON Config
         ▼
┌─────────────────┐
│  Backend API    │
│ (Python Engine) │
└────────┬────────┘
         │ Video Output
         ▼
┌─────────────────┐
│  Video Storage  │
│   & Delivery    │
└─────────────────┘
```

## 1. Configuration JSON

Le frontend envoie une configuration JSON au backend qui définit toutes les animations.

### Structure de Base

```json
{
  "scene_width": 1920,
  "scene_height": 1080,
  "background": "#FFFFFF",
  "frame_rate": 30,
  "slides": [...],
  "transitions": [...]
}
```

### Slides (Scènes)

Chaque slide représente une scène complète dans la vidéo:

```json
{
  "index": 0,
  "duration": 5,
  "layers": [
    {
      "type": "text",
      "text_config": {...},
      "position": {"x": 960, "y": 540},
      "z_index": 1,
      "entrance_animation": {...}
    }
  ]
}
```

### Layers (Couches)

Les layers sont les éléments individuels dans une scène. Types supportés:
- `text` - Texte animé
- `image` - Images/photos
- `shape` - Formes géométriques
- `svg` - Graphiques vectoriels

## 2. Effets d'Apparition (entrance_animation)

### Types d'Animations Disponibles

#### Animations de Base

| Type | Description | Paramètres |
|------|-------------|------------|
| `fade_in` | Apparition en fondu | `duration` |
| `fadewhite` | Fondu depuis blanc | `duration` |
| `fadeblack` | Fondu depuis noir | `duration` |
| `pop` | Apparition instantanée | - |
| `appear` | Alias pour pop | - |

#### Animations de Glissement

| Type | Description | Paramètres |
|------|-------------|------------|
| `slide_in_left` | Glisse depuis la gauche | `duration` |
| `slide_in_right` | Glisse depuis la droite | `duration` |
| `slide_in_top` | Glisse depuis le haut | `duration` |
| `slide_in_bottom` | Glisse depuis le bas | `duration` |
| `slideleft` | Alias slide_in_right | `duration` |
| `slideright` | Alias slide_in_left | `duration` |
| `slideup` | Alias slide_in_bottom | `duration` |
| `slidedown` | Alias slide_in_top | `duration` |

#### Animations Lisses (avec easing)

| Type | Description | Paramètres |
|------|-------------|------------|
| `smoothleft` | Glissement lisse depuis droite | `duration` |
| `smoothright` | Glissement lisse depuis gauche | `duration` |
| `smoothup` | Glissement lisse depuis bas | `duration` |
| `smoothdown` | Glissement lisse depuis haut | `duration` |

#### Animations de Zoom

| Type | Description | Paramètres |
|------|-------------|------------|
| `zoom_in` | Zoom depuis petit | `duration` |
| `distance` | Zoom depuis très loin | `duration` |

#### Animations de Révélation

| Type | Description | Paramètres |
|------|-------------|------------|
| `reveal` | Révélation progressive (haut vers bas) | `duration` |
| `wipeleft` | Balayage droite vers gauche | `duration` |
| `wiperight` | Balayage gauche vers droite | `duration` |
| `wipeup` | Balayage bas vers haut | `duration` |
| `wipedown` | Balayage haut vers bas | `duration` |

#### Animations Circulaires

| Type | Description | Paramètres |
|------|-------------|------------|
| `circleopen` | Ouverture circulaire depuis centre | `duration` |
| `circlecrop` | Alias circleopen | `duration` |
| `circleclose` | Fermeture circulaire vers centre | `duration` |
| `rectcrop` | Révélation rectangulaire | `duration` |

#### Animations avec Main

| Type | Description | Paramètres |
|------|-------------|------------|
| `push_from_left` | Main pousse depuis gauche | `duration` |
| `push_from_right` | Main pousse depuis droite | `duration` |
| `push_from_top` | Main pousse depuis haut | `duration` |
| `push_from_bottom` | Main pousse depuis bas | `duration` |

### Exemple d'Utilisation

```json
{
  "type": "text",
  "text_config": {
    "text": "Bonjour!",
    "font": "Arial",
    "size": 60,
    "color": [0, 0, 0]
  },
  "position": {"x": 960, "y": 540},
  "entrance_animation": {
    "type": "slide_in_left",
    "duration": 1.0
  }
}
```

## 3. Transitions entre Scènes

Les transitions définissent comment passer d'une scène à la suivante.

### Types de Transitions Disponibles

#### Transitions de Fondu

| Type | Description | Paramètres |
|------|-------------|------------|
| `fade` | Fondu croisé | `duration` |
| `fade_to_black` | Fondu au noir puis apparition | `duration` |
| `fade_to_white` | Fondu au blanc puis apparition | `duration` |
| `fadeblack` | Alias fade_to_black | `duration` |
| `fadewhite` | Alias fade_to_white | `duration` |

#### Transitions de Poussée

| Type | Description | Paramètres |
|------|-------------|------------|
| `push_left` | Pousse vers la gauche | `duration` |
| `push_right` | Pousse vers la droite | `duration` |
| `push_up` | Pousse vers le haut | `duration` |
| `push_down` | Pousse vers le bas | `duration` |
| `push_top` | Alias push_up | `duration` |
| `push_bottom` | Alias push_down | `duration` |

#### Transitions de Balayage

| Type | Description | Paramètres |
|------|-------------|------------|
| `wipe` | Balayage gauche à droite | `duration` |
| `wipe_left` | Balayage droite à gauche | `duration` |
| `wipe_right` | Balayage gauche à droite | `duration` |
| `wipe_up` | Balayage bas vers haut | `duration` |
| `wipe_down` | Balayage haut vers bas | `duration` |
| `wipeleft` | Alias wipe_left | `duration` |
| `wiperight` | Alias wipe_right | `duration` |
| `wipeup` | Alias wipe_up | `duration` |
| `wipedown` | Alias wipe_down | `duration` |

#### Transitions Spéciales

| Type | Description | Paramètres |
|------|-------------|------------|
| `iris` | Cercle qui s'agrandit | `duration` |
| `zoom_out_in` | Zoom arrière puis avant | `duration` |
| `zoom` | Alias zoom_out_in | `duration` |
| `reveal` | Révélation progressive | `duration` |
| `slide` | Glissement de scène | `duration` |
| `scene_slide` | Alias slide | `duration` |
| `pan` | Panoramique (fondu) | `duration` |
| `camera_move` | Alias pan | `duration` |

### Exemple de Configuration

```json
{
  "transitions": [
    {
      "after_slide": 0,
      "type": "fade",
      "duration": 0.5
    },
    {
      "after_slide": 1,
      "type": "push_left",
      "duration": 0.8
    },
    {
      "after_slide": 2,
      "type": "zoom_out_in",
      "duration": 1.0
    }
  ]
}
```

## 4. Modes d'Animation des Couches

Chaque layer peut avoir un mode d'animation différent:

| Mode | Description | Usage |
|------|-------------|-------|
| `draw` | Dessin tile par tile | Dessins détaillés |
| `erase` | Effacement progressif | Révélation inverse |
| `flood_fill` | Remplissage par régions | Logos, icônes |
| `coloriage` | Coloriage progressif | Art coloré |
| `path_follow` | Animation point par point | Signatures, calligraphie |
| `path_follow_then_color` | Contours puis remplissage | SVG colorés |
| `static` | Affichage instantané | Watermarks |

### Exemple

```json
{
  "type": "image",
  "image_path": "logo.png",
  "mode": "draw",
  "skip_rate": 5,
  "entrance_animation": {
    "type": "zoom_in",
    "duration": 1.0
  }
}
```

## 5. Intégration Backend

### Endpoint API (Exemple)

```python
@app.route('/api/generate-video', methods=['POST'])
def generate_video():
    config = request.json
    
    # Validate configuration
    if not validate_config(config):
        return jsonify({'error': 'Invalid configuration'}), 400
    
    # Save config to temp file
    config_path = f"/tmp/{uuid.uuid4()}.json"
    with open(config_path, 'w') as f:
        json.dump(config, f)
    
    # Generate video using whiteboard_animator
    output_path = f"/tmp/{uuid.uuid4()}.mp4"
    
    result = subprocess.run([
        'python', 'whiteboard_animator.py',
        '--config', config_path,
        '--output', output_path
    ], capture_output=True)
    
    if result.returncode == 0:
        # Upload to storage and return URL
        video_url = upload_to_storage(output_path)
        return jsonify({
            'status': 'success',
            'video_url': video_url
        })
    else:
        return jsonify({
            'status': 'error',
            'message': result.stderr.decode()
        }), 500
```

### Validation de Configuration

```python
def validate_config(config):
    """Validate the JSON configuration"""
    required_fields = ['scene_width', 'scene_height', 'slides']
    
    # Check required fields
    for field in required_fields:
        if field not in config:
            return False
    
    # Validate slides
    for slide in config.get('slides', []):
        if 'layers' not in slide:
            return False
        
        for layer in slide['layers']:
            # Validate layer type
            if layer.get('type') not in ['text', 'image', 'shape', 'svg']:
                return False
            
            # Validate entrance animation if present
            if 'entrance_animation' in layer:
                anim = layer['entrance_animation']
                if 'type' not in anim:
                    return False
    
    # Validate transitions
    for transition in config.get('transitions', []):
        if 'after_slide' not in transition or 'type' not in transition:
            return False
    
    return True
```

## 6. Interface Frontend

### Exemple de Formulaire

```html
<div class="animation-config">
  <h3>Layer Animation</h3>
  
  <!-- Type de layer -->
  <select name="layer_type">
    <option value="text">Texte</option>
    <option value="image">Image</option>
    <option value="shape">Forme</option>
  </select>
  
  <!-- Animation d'entrée -->
  <select name="entrance_animation">
    <optgroup label="Fondus">
      <option value="fade_in">Fade In</option>
      <option value="fadeblack">Fade from Black</option>
      <option value="fadewhite">Fade from White</option>
    </optgroup>
    
    <optgroup label="Glissements">
      <option value="slide_in_left">Slide from Left</option>
      <option value="slide_in_right">Slide from Right</option>
      <option value="slide_in_top">Slide from Top</option>
      <option value="slide_in_bottom">Slide from Bottom</option>
    </optgroup>
    
    <optgroup label="Glissements Lisses">
      <option value="smoothleft">Smooth Left</option>
      <option value="smoothright">Smooth Right</option>
      <option value="smoothup">Smooth Up</option>
      <option value="smoothdown">Smooth Down</option>
    </optgroup>
    
    <optgroup label="Zooms">
      <option value="zoom_in">Zoom In</option>
      <option value="distance">Distance (Far Zoom)</option>
    </optgroup>
    
    <optgroup label="Révélations">
      <option value="reveal">Reveal</option>
      <option value="wipeleft">Wipe Left</option>
      <option value="wiperight">Wipe Right</option>
      <option value="wipeup">Wipe Up</option>
      <option value="wipedown">Wipe Down</option>
    </optgroup>
    
    <optgroup label="Circulaires">
      <option value="circleopen">Circle Open</option>
      <option value="circleclose">Circle Close</option>
      <option value="rectcrop">Rectangle Crop</option>
    </optgroup>
    
    <optgroup label="Avec Main">
      <option value="push_from_left">Push from Left</option>
      <option value="push_from_right">Push from Right</option>
      <option value="push_from_top">Push from Top</option>
      <option value="push_from_bottom">Push from Bottom</option>
    </optgroup>
    
    <optgroup label="Instantané">
      <option value="pop">Pop / Appear</option>
    </optgroup>
  </select>
  
  <!-- Durée -->
  <input type="number" name="duration" min="0" max="5" step="0.1" value="1.0">
  <label>Duration (seconds)</label>
</div>

<div class="transition-config">
  <h3>Scene Transition</h3>
  
  <select name="transition_type">
    <optgroup label="Fondus">
      <option value="fade">Fade</option>
      <option value="fade_to_black">Fade to Black</option>
      <option value="fade_to_white">Fade to White</option>
    </optgroup>
    
    <optgroup label="Poussées">
      <option value="push_left">Push Left</option>
      <option value="push_right">Push Right</option>
      <option value="push_up">Push Up</option>
      <option value="push_down">Push Down</option>
    </optgroup>
    
    <optgroup label="Balayages">
      <option value="wipe">Wipe</option>
      <option value="wipe_left">Wipe Left</option>
      <option value="wipe_right">Wipe Right</option>
      <option value="wipe_up">Wipe Up</option>
      <option value="wipe_down">Wipe Down</option>
    </optgroup>
    
    <optgroup label="Spéciales">
      <option value="iris">Iris</option>
      <option value="zoom_out_in">Zoom Out-In</option>
      <option value="reveal">Reveal</option>
      <option value="slide">Scene Slide</option>
      <option value="pan">Pan / Camera Move</option>
    </optgroup>
  </select>
  
  <input type="number" name="transition_duration" min="0" max="3" step="0.1" value="0.5">
  <label>Duration (seconds)</label>
</div>
```

### JavaScript pour Générer la Configuration

```javascript
class AnimationConfigBuilder {
  constructor() {
    this.config = {
      scene_width: 1920,
      scene_height: 1080,
      background: "#FFFFFF",
      frame_rate: 30,
      slides: [],
      transitions: []
    };
  }
  
  addSlide(duration, layers) {
    const slide = {
      index: this.config.slides.length,
      duration: duration,
      layers: layers
    };
    this.config.slides.push(slide);
    return this;
  }
  
  addTextLayer(text, position, entranceAnim) {
    return {
      type: "text",
      text_config: {
        text: text,
        font: "Arial",
        size: 60,
        color: [0, 0, 0],
        style: "bold",
        align: "center"
      },
      position: position,
      z_index: 1,
      entrance_animation: entranceAnim
    };
  }
  
  addTransition(afterSlide, type, duration) {
    const transition = {
      after_slide: afterSlide,
      type: type,
      duration: duration
    };
    this.config.transitions.push(transition);
    return this;
  }
  
  build() {
    return this.config;
  }
}

// Exemple d'utilisation
const builder = new AnimationConfigBuilder();

builder
  .addSlide(3, [
    builder.addTextLayer(
      "Hello World",
      {x: 960, y: 540},
      {type: "fade_in", duration: 1.0}
    )
  ])
  .addTransition(0, "push_left", 0.5)
  .addSlide(3, [
    builder.addTextLayer(
      "Second Slide",
      {x: 960, y: 540},
      {type: "zoom_in", duration: 1.0}
    )
  ]);

const config = builder.build();

// Envoyer au backend
fetch('/api/generate-video', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(config)
})
.then(response => response.json())
.then(data => {
  console.log('Video generated:', data.video_url);
})
.catch(error => {
  console.error('Error:', error);
});
```

## 7. Bonnes Pratiques

### Performance

1. **Durées Recommandées**
   - Entrance animations: 0.5 - 1.5 secondes
   - Transitions: 0.3 - 1.0 secondes
   - Slide duration: 3 - 10 secondes

2. **Optimisation**
   - Utiliser `mode: "static"` pour les éléments qui n'ont pas besoin d'animation
   - Limiter le nombre de layers par slide (< 10)
   - Éviter les animations trop longues (> 2s)

### Cohérence Visuelle

1. **Style d'Animation**
   - Utiliser le même type d'animation pour les éléments similaires
   - Mélanger les transitions pour éviter la monotonie
   - Utiliser `smooth*` pour les animations plus professionnelles

2. **Timing**
   - Laisser 0.5s de pause avant/après les animations importantes
   - Synchroniser les transitions avec le contenu audio si présent

### Accessibilité

1. **Lisibilité**
   - Durée minimale d'affichage du texte: 2 secondes
   - Éviter les animations trop rapides (< 0.3s)
   - Utiliser des contrastes suffisants

## 8. Exemples Complets

### Exemple 1: Présentation Simple

```json
{
  "scene_width": 1920,
  "scene_height": 1080,
  "background": "#FFFFFF",
  "frame_rate": 30,
  "slides": [
    {
      "index": 0,
      "duration": 4,
      "layers": [
        {
          "type": "text",
          "text_config": {
            "text": "Introduction",
            "font": "Arial",
            "size": 80,
            "color": [0, 0, 0],
            "style": "bold"
          },
          "position": {"x": 960, "y": 540},
          "entrance_animation": {
            "type": "fade_in",
            "duration": 1.0
          }
        }
      ]
    },
    {
      "index": 1,
      "duration": 5,
      "layers": [
        {
          "type": "text",
          "text_config": {
            "text": "Point 1",
            "font": "Arial",
            "size": 60,
            "color": [0, 0, 0]
          },
          "position": {"x": 960, "y": 400},
          "entrance_animation": {
            "type": "slide_in_left",
            "duration": 0.8
          }
        },
        {
          "type": "text",
          "text_config": {
            "text": "Description du point 1",
            "font": "Arial",
            "size": 40,
            "color": [100, 100, 100]
          },
          "position": {"x": 960, "y": 600},
          "entrance_animation": {
            "type": "fade_in",
            "duration": 0.5
          }
        }
      ]
    }
  ],
  "transitions": [
    {
      "after_slide": 0,
      "type": "push_left",
      "duration": 0.5
    }
  ]
}
```

### Exemple 2: Animation Dynamique

```json
{
  "scene_width": 1920,
  "scene_height": 1080,
  "slides": [
    {
      "index": 0,
      "duration": 3,
      "layers": [
        {
          "type": "text",
          "text_config": {"text": "Titre Principal", "size": 70},
          "position": {"x": 960, "y": 300},
          "entrance_animation": {"type": "zoom_in", "duration": 1.0}
        },
        {
          "type": "shape",
          "shape_config": {
            "shape": "circle",
            "radius": 100,
            "fill_color": [255, 0, 0]
          },
          "position": {"x": 400, "y": 600},
          "entrance_animation": {"type": "circleopen", "duration": 0.8}
        },
        {
          "type": "shape",
          "shape_config": {
            "shape": "circle",
            "radius": 100,
            "fill_color": [0, 255, 0]
          },
          "position": {"x": 960, "y": 600},
          "entrance_animation": {"type": "circleopen", "duration": 0.8}
        },
        {
          "type": "shape",
          "shape_config": {
            "shape": "circle",
            "radius": 100,
            "fill_color": [0, 0, 255]
          },
          "position": {"x": 1520, "y": 600},
          "entrance_animation": {"type": "circleopen", "duration": 0.8}
        }
      ]
    },
    {
      "index": 1,
      "duration": 4,
      "layers": [
        {
          "type": "text",
          "text_config": {"text": "Merci!", "size": 100, "color": [255, 0, 0]},
          "position": {"x": 960, "y": 540},
          "entrance_animation": {"type": "distance", "duration": 1.5}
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

## 9. Référence Rapide

### Tableau de Correspondance des Effets

| Nom Doodle/VideoScribe | Type dans API | Catégorie |
|-------------------------|---------------|-----------|
| Draw/Sketch | `mode: "draw"` | Mode de layer |
| Hand Writing | `mode: "path_follow"` | Mode de layer |
| Move In/Place | `push_from_*` | Entrance animation |
| Slide | `slide_in_*` | Entrance animation |
| Fade In | `fade_in` | Entrance animation |
| Zoom In | `zoom_in` | Entrance animation |
| Pop/Appear | `pop` | Entrance animation |
| Reveal | `reveal` | Entrance animation |
| Pan | `pan` | Scene transition |
| Zoom Out & In | `zoom_out_in` | Scene transition |
| Erase | `mode: "erase"` | Mode de layer |
| Fade | `fade` | Scene transition |

## 10. Support et Dépannage

### Logs et Debugging

Le backend génère des logs détaillés lors de la génération:

```python
# Activer les logs verbeux
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Erreurs Communes

1. **"Invalid animation type"**
   - Vérifier l'orthographe du type d'animation
   - Consulter la liste des types supportés

2. **"Duration too short"**
   - Augmenter la durée de l'animation (min 0.1s)

3. **"Layer position out of bounds"**
   - Vérifier que position.x < scene_width et position.y < scene_height

### Contact et Ressources

- Documentation complète: `GUIDE_COMPLET.md`
- Exemples: dossier `examples/`
- Issues: GitHub repository

---

**Version:** 1.0  
**Dernière mise à jour:** 2025-11-03

# Guide Configuration Audio pour Texte

Ce guide présente tous les aspects audio disponibles pour les éléments textuels dans Griboo Engine.

## Vue d'ensemble

Le fichier `text_audio_complete_example.json` démontre l'utilisation complète de tous les effets audio applicables au texte. Il couvre :

1. **Audio globale** - Musique de fond
2. **Audio par diapositive** - Narration vocale et effets générés
3. **Audio par couche** - Effets sonores synchronisés avec les éléments texte

## Structure de l'exemple

### Diapositive 1 : Animation caractère par caractère avec effets sonores

```json
{
  "audio": {
    "file_path": "audio/slide1_voiceover.mp3",
    "volume": 0.8
  },
  "layers": [
    {
      "type": "text",
      "text_config": {
        "animation_type": "character_by_character"
      },
      "audio": {
        "sound_effects": [...]
      }
    }
  ]
}
```

**Caractéristiques :**
- Voix off au niveau de la diapositive
- Animation texte caractère par caractère
- Effet sonore sur la couche texte

### Diapositive 2 : Son de machine à écrire (Typewriter)

```json
{
  "audio": {
    "typewriter": {
      "start_time": 0.0,
      "num_characters": 50,
      "char_interval": 0.08,
      "volume": 0.4
    },
    "voice_overs": [...]
  }
}
```

**Caractéristiques :**
- Son de typewriter généré automatiquement
- Synchronisé avec l'animation de texte
- Voix off en parallèle
- Effets sonores de début et fin de frappe

### Diapositive 3 : Son de dessin (Drawing Sound)

```json
{
  "audio": {
    "drawing_sound": {
      "start_time": 0.0,
      "duration": 8.0,
      "volume": 0.25
    },
    "sound_effects": [...]
  }
}
```

**Caractéristiques :**
- Son de dessin généré pour l'effet "handwriting"
- Mode dessin activé sur le texte
- Effets sonores de crayon au début et à la fin
- Texte multiligne avec effets visuels (ombre + contour)

### Diapositive 4 : Multiples couches texte avec audio synchronisée

```json
{
  "layers": [
    {
      "type": "text",
      "text_config": {"text": "Titre Principal"},
      "audio": {"sound_effects": [...]}
    },
    {
      "type": "text",
      "text_config": {"text": "Sous-titre"},
      "audio": {"sound_effects": [...]}
    },
    {
      "type": "text",
      "text_config": {"text": "Points clés"},
      "audio": {"sound_effects": [...]}
    }
  ]
}
```

**Caractéristiques :**
- Trois couches texte avec timing différent
- Effets sonores spécifiques à chaque couche
- Voix off pour toute la diapositive
- Liste à puces avec sons séquentiels

### Diapositive 5 : Combinaison complète

```json
{
  "audio": {
    "typewriter": {...},
    "drawing_sound": {...},
    "voice_overs": [...],
    "sound_effects": [...]
  },
  "layers": [
    {
      "audio": {
        "sound_effects": [
          {"start_time": 0.5, ...},
          {"start_time": 3.0, ...},
          {"start_time": 6.0, ...}
        ]
      }
    }
  ]
}
```

**Caractéristiques :**
- Tous les types d'audio combinés
- Multiples effets sonores séquentiels
- Effets visuels avancés sur le texte

## Types d'audio disponibles

### 1. Audio globale (racine)

```json
{
  "audio": {
    "background_music": {
      "path": "audio/soft_background.mp3",
      "volume": 0.3,
      "loop": true,
      "fade_in": 1.0,
      "fade_out": 2.0
    }
  }
}
```

**Utilisation :** Musique de fond pour toute la vidéo.

### 2. Audio par diapositive

#### a) Voix off simple (recommandé)

```json
{
  "audio": {
    "file_path": "audio/narration.mp3",
    "volume": 0.8,
    "loop": false
  }
}
```

#### b) Voix off avec tableau

```json
{
  "audio": {
    "voice_overs": [
      {
        "path": "audio/narration.mp3",
        "start_time": 0.0,
        "volume": 0.9
      }
    ]
  }
}
```

#### c) Son de machine à écrire

```json
{
  "audio": {
    "typewriter": {
      "start_time": 0.0,
      "num_characters": 50,
      "char_interval": 0.08,
      "volume": 0.4
    }
  }
}
```

**Paramètres :**
- `start_time` : Délai avant de commencer (secondes)
- `num_characters` : Nombre de caractères
- `char_interval` : Intervalle entre chaque frappe (secondes)
- `volume` : Volume (0.0 à 1.0)

#### d) Son de dessin

```json
{
  "audio": {
    "drawing_sound": {
      "start_time": 0.0,
      "duration": 8.0,
      "volume": 0.25
    }
  }
}
```

**Paramètres :**
- `start_time` : Délai avant de commencer
- `duration` : Durée du son de dessin
- `volume` : Volume

#### e) Effets sonores au niveau diapositive

```json
{
  "audio": {
    "sound_effects": [
      {
        "path": "audio/effect.wav",
        "start_time": 2.0,
        "volume": 0.6
      }
    ]
  }
}
```

### 3. Audio par couche (layer)

```json
{
  "type": "text",
  "audio": {
    "sound_effects": [
      {
        "path": "audio/text_pop.wav",
        "start_time": 0.5,
        "volume": 0.7,
        "duration": 0.3
      }
    ]
  }
}
```

**Utilisation :** Effets sonores synchronisés avec l'apparition du texte.

## Types d'animation texte compatibles

### 1. character_by_character

Animation caractère par caractère, idéale avec **typewriter sound**.

```json
{
  "text_config": {
    "animation_type": "character_by_character",
    "char_duration_frames": 5,
    "pause_after_char": 2,
    "pause_after_word": 10
  }
}
```

### 2. word_by_word

Animation mot par mot.

```json
{
  "text_config": {
    "animation_type": "word_by_word",
    "word_duration_frames": 8,
    "pause_after_word": 5
  }
}
```

### 3. handwriting

Animation d'écriture manuscrite, idéale avec **drawing_sound**.

```json
{
  "text_config": {
    "animation_type": "handwriting"
  },
  "mode": "draw"
}
```

## Paramètres audio communs

| Paramètre | Type | Défaut | Description |
|-----------|------|--------|-------------|
| `path` ou `file_path` | string | requis | Chemin vers le fichier audio |
| `volume` | float | 1.0 | Volume (0.0 à 1.0+) |
| `start_time` | float | 0.0 | Quand démarrer (secondes) |
| `duration` | float | null | Durée optionnelle |
| `loop` | boolean | false | Boucler l'audio |

## Timing audio

### Au niveau diapositive
- `start_time` est **relatif** au début de la diapositive
- Exemple : `"start_time": 0.5` = 0.5 secondes après le début de la diapositive

### Au niveau couche
- `start_time` est **relatif** au début de la diapositive
- Utilisé pour synchroniser avec les animations de la couche

### Au niveau global
- `start_time` est **absolu** depuis le début de la vidéo

## Recommandations de volume

| Type d'audio | Volume recommandé |
|--------------|------------------|
| Musique de fond | 0.3 - 0.5 |
| Voix off | 0.7 - 1.0 |
| Effets sonores | 0.5 - 0.7 |
| Son typewriter | 0.3 - 0.4 |
| Son de dessin | 0.2 - 0.3 |

## Formats audio supportés

- **MP3** : Recommandé pour la musique et les voix off
- **WAV** : Recommandé pour les effets sonores courts
- **OGG** : Également supporté

## Exemples d'utilisation

### Texte avec narration simple

```json
{
  "slides": [
    {
      "index": 0,
      "duration": 5,
      "audio": {
        "file_path": "audio/narration.mp3",
        "volume": 0.8
      },
      "layers": [
        {
          "type": "text",
          "text_config": {
            "text": "Mon texte"
          }
        }
      ]
    }
  ]
}
```

### Texte animé avec typewriter

```json
{
  "slides": [
    {
      "index": 0,
      "duration": 8,
      "audio": {
        "typewriter": {
          "start_time": 0.0,
          "num_characters": 30,
          "char_interval": 0.1,
          "volume": 0.35
        }
      },
      "layers": [
        {
          "type": "text",
          "text_config": {
            "text": "Texte avec effet typewriter",
            "animation_type": "character_by_character"
          }
        }
      ]
    }
  ]
}
```

### Texte dessiné à la main

```json
{
  "slides": [
    {
      "index": 0,
      "duration": 10,
      "audio": {
        "drawing_sound": {
          "start_time": 0.0,
          "duration": 7.0,
          "volume": 0.25
        }
      },
      "layers": [
        {
          "type": "text",
          "mode": "draw",
          "text_config": {
            "text": "Texte manuscrit",
            "animation_type": "handwriting"
          }
        }
      ]
    }
  ]
}
```

### Texte avec multiples effets sonores

```json
{
  "layers": [
    {
      "type": "text",
      "text_config": {
        "text": "Mon titre"
      },
      "audio": {
        "sound_effects": [
          {
            "path": "audio/whoosh.wav",
            "start_time": 0.0,
            "volume": 0.7
          },
          {
            "path": "audio/impact.wav",
            "start_time": 1.5,
            "volume": 0.8
          }
        ]
      }
    }
  ]
}
```

## Bonnes pratiques

1. **Synchronisation** : Ajustez `start_time` pour synchroniser les effets avec les animations
2. **Volume** : Équilibrez les volumes pour que la voix off soit claire
3. **Performance** : Utilisez WAV pour les courts effets, MP3 pour les longs audios
4. **Organisation** : Nommez vos fichiers audio de manière descriptive
5. **Timing** : Testez différentes valeurs de `char_interval` pour le typewriter

## Dépendances

```bash
pip install pydub
```

Installer FFmpeg :
- **Ubuntu/Debian** : `sudo apt-get install ffmpeg`
- **macOS** : `brew install ffmpeg`
- **Windows** : Télécharger depuis https://ffmpeg.org/

## Fichiers d'exemple

- `text_audio_complete_example.json` - Exemple complet avec tous les effets
- `example_audio_config.json` - Configuration audio de base
- `text_effects.json` - Effets visuels sur le texte
- `advanced_text_animations.json` - Animations de texte avancées

## Référence API

### Fonctions principales

- `process_audio_config()` - Traite la configuration audio
- `process_slide_audio()` - Traite l'audio au niveau diapositive
- `generate_typewriter_sound()` - Génère le son de typewriter
- `generate_drawing_sound()` - Génère le son de dessin

Voir `docs/AUDIO_CONFIGURATION_GUIDE.md` pour la documentation complète en anglais.

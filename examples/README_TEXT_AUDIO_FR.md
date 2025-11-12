# Configuration Audio pour Texte - Exemple Complet

## Description

Ce fichier JSON (`text_audio_complete_example.json`) démontre **tous les aspects audio applicables au texte** dans Griboo Engine.

## Contenu de l'exemple

### 5 diapositives démontrant :

1. **Diapositive 1** : Animation caractère par caractère + voix off + effets sonores
2. **Diapositive 2** : Son de machine à écrire (typewriter) + narration
3. **Diapositive 3** : Son de dessin (drawing sound) + mode handwriting
4. **Diapositive 4** : Multiples couches texte avec audio synchronisée
5. **Diapositive 5** : Combinaison de tous les effets audio

## Niveaux d'audio

### 1. Audio Globale
```json
"audio": {
  "background_music": {
    "path": "audio/soft_background.mp3",
    "volume": 0.3,
    "loop": true
  }
}
```

### 2. Audio par Diapositive
```json
"slides": [{
  "audio": {
    "file_path": "audio/voiceover.mp3",
    "typewriter": {...},
    "drawing_sound": {...}
  }
}]
```

### 3. Audio par Couche (Layer)
```json
"layers": [{
  "type": "text",
  "audio": {
    "sound_effects": [...]
  }
}]
```

## Types d'audio pour texte

### ✅ Voix off (Voice-over)
- Narration au niveau diapositive
- Format simple : `"file_path": "audio/narration.mp3"`

### ✅ Son de machine à écrire (Typewriter)
- Généré automatiquement
- Synchronisé avec animation `character_by_character`
```json
"typewriter": {
  "num_characters": 50,
  "char_interval": 0.08,
  "volume": 0.4
}
```

### ✅ Son de dessin (Drawing Sound)
- Pour effet d'écriture manuscrite
- Compatible avec `animation_type: "handwriting"`
```json
"drawing_sound": {
  "duration": 8.0,
  "volume": 0.25
}
```

### ✅ Effets sonores (Sound Effects)
- Au niveau diapositive ou couche
- Timing précis avec `start_time`
```json
"sound_effects": [{
  "path": "audio/whoosh.wav",
  "start_time": 0.5,
  "volume": 0.7
}]
```

## Types d'animation texte

- **character_by_character** : Caractère par caractère (idéal avec typewriter)
- **word_by_word** : Mot par mot
- **handwriting** : Écriture manuscrite (idéal avec drawing_sound)

## Utilisation

### Validation du JSON
```bash
python3 -c "import json; json.load(open('examples/text_audio_complete_example.json'))"
```

### Exécution
```bash
python3 griboo-engine.py examples/text_audio_complete_example.json
```

## Structure des fichiers audio

L'exemple suppose la structure suivante :
```
audio/
  ├── soft_background.mp3          # Musique de fond
  ├── slide1_voiceover.mp3         # Narrations
  ├── slide2_narration.mp3
  ├── slide4_explanation.mp3
  ├── final_message.mp3
  ├── text_pop.wav                 # Effets sonores
  ├── typing_start.wav
  ├── typing_end.wav
  ├── pencil_start.wav
  ├── swoosh.wav
  └── ...
```

**Note** : Les fichiers audio ne sont pas inclus dans cet exemple. Remplacez les chemins par vos propres fichiers audio.

## Recommandations de volume

| Type d'audio | Volume recommandé | Raison |
|--------------|-------------------|--------|
| Musique de fond | 0.3 - 0.5 | Ne doit pas couvrir la voix |
| Voix off | 0.7 - 1.0 | Doit être claire |
| Effets sonores | 0.5 - 0.7 | Accentuation sans saturer |
| Typewriter | 0.3 - 0.4 | Son d'ambiance |
| Drawing sound | 0.2 - 0.3 | Son d'ambiance discret |

## Paramètres audio essentiels

| Paramètre | Description | Exemple |
|-----------|-------------|---------|
| `path` / `file_path` | Chemin vers le fichier audio | `"audio/voice.mp3"` |
| `volume` | Volume (0.0 à 1.0) | `0.8` |
| `start_time` | Délai de démarrage (secondes) | `0.5` |
| `duration` | Durée (secondes) | `3.0` |
| `loop` | Boucler l'audio | `true` / `false` |

## Timing

- **Audio au niveau diapositive** : `start_time` relatif au début de la diapositive
- **Audio au niveau couche** : `start_time` relatif au début de la diapositive
- **Audio globale** : `start_time` absolu depuis le début de la vidéo

## Documentation complète

Pour plus de détails, consultez :
- `TEXT_AUDIO_GUIDE_FR.md` - Guide complet en français
- `docs/AUDIO_CONFIGURATION_GUIDE.md` - Documentation complète en anglais
- `docs/AUDIO_INDEX_FR.md` - Index de la documentation audio

## Formats supportés

- **MP3** : Musique, voix off (recommandé pour longs audios)
- **WAV** : Effets sonores (recommandé pour courts audios)
- **OGG** : Alternative supportée

## Dépendances

```bash
pip install pydub
```

FFmpeg requis :
```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg
```

## Exemples liés

- `example_audio_config.json` - Configuration audio de base
- `text_effects.json` - Effets visuels sur le texte
- `advanced_text_animations.json` - Animations de texte avancées
- `multiline_text_example.json` - Texte multiligne

## Support

Pour toute question, consultez la documentation dans le répertoire `docs/`.

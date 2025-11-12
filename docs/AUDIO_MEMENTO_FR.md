# 🎵 Mémento Audio - Guide de Référence Rapide

> Guide de référence rapide pour l'ajout d'audio dans l'éditeur Griboo Engine

---

## ⚡ Installation (Une Seule Fois)

```bash
pip install pydub
```

Vérifier FFmpeg :
```bash
ffmpeg -version
```

---

## 🎼 Musique de Fond

### Ligne de Commande
```bash
python griboo-engine.py image.jpg \
    --background-music audio/musique.mp3 \
    --music-volume 0.5 \
    --music-fade-in 2.0 \
    --music-fade-out 3.0
```

### Configuration JSON
```json
{
  "audio": {
    "background_music": {
      "path": "audio/musique.mp3",
      "volume": 0.5,
      "loop": true,
      "fade_in": 2.0,
      "fade_out": 3.0
    }
  }
}
```

---

## 🔊 Effets Sonores

```json
{
  "audio": {
    "sound_effects": [
      {
        "path": "audio/whoosh.wav",
        "start_time": 2.5,
        "volume": 0.8
      },
      {
        "path": "audio/pop.wav",
        "start_time": 5.0,
        "volume": 0.7
      }
    ]
  }
}
```

---

## 🎤 Narration / Voice-Over

```json
{
  "audio": {
    "voice_overs": [
      {
        "path": "audio/intro.mp3",
        "start_time": 0.0,
        "volume": 1.0
      },
      {
        "path": "audio/section1.mp3",
        "start_time": 8.0,
        "volume": 1.0
      }
    ]
  }
}
```

---

## ⌨️ Son Machine à Écrire

### Ligne de Commande
```bash
python griboo-engine.py image.jpg --enable-typewriter-sound
```

### Configuration JSON
```json
{
  "slides": [
    {
      "index": 0,
      "audio": {
        "typewriter": {
          "start_time": 0.5,
          "num_characters": 50,
          "char_interval": 0.08,
          "volume": 0.3
        }
      },
      "layers": [
        {
          "text": {"text": "Votre texte ici..."},
          "mode": "typing"
        }
      ]
    }
  ]
}
```

---

## ✏️ Son de Dessin

### Ligne de Commande
```bash
python griboo-engine.py image.jpg --enable-drawing-sound
```

### Configuration JSON
```json
{
  "slides": [
    {
      "index": 0,
      "audio": {
        "drawing_sound": {
          "start_time": 0.5,
          "duration": 8.0,
          "volume": 0.2
        }
      },
      "layers": [
        {
          "image_path": "demo/image.jpg",
          "mode": "draw"
        }
      ]
    }
  ]
}
```

---

## 📊 Volumes Recommandés

| Élément Audio | Volume | Usage |
|---------------|--------|-------|
| Musique de fond | 0.3 - 0.5 | En arrière-plan |
| Narration | 0.9 - 1.0 | Principal, clair |
| Effets sonores | 0.5 - 0.8 | Perceptible |
| Son typewriter | 0.2 - 0.4 | Subtil |
| Son dessin | 0.15 - 0.25 | Très subtil |

---

## 🎯 Configuration Complète (Exemple)

```json
{
  "audio": {
    "background_music": {
      "path": "audio/fond.mp3",
      "volume": 0.4,
      "loop": true,
      "fade_in": 2.0,
      "fade_out": 3.0
    },
    "sound_effects": [
      {
        "path": "audio/transition.wav",
        "start_time": 10.0,
        "volume": 0.7
      }
    ],
    "voice_overs": [
      {
        "path": "audio/narration.mp3",
        "start_time": 0.5,
        "volume": 1.0
      }
    ]
  },
  "slides": [
    {
      "index": 0,
      "duration": 8,
      "audio": {
        "typewriter": {
          "start_time": 1.0,
          "num_characters": 45,
          "char_interval": 0.08,
          "volume": 0.3
        }
      },
      "layers": [
        {
          "text": {
            "text": "Titre de la présentation",
            "font": "Arial",
            "size": 60
          },
          "mode": "typing",
          "position": {"x": 100, "y": 100}
        }
      ]
    },
    {
      "index": 1,
      "duration": 10,
      "audio": {
        "drawing_sound": {
          "start_time": 0.5,
          "duration": 8.0,
          "volume": 0.2
        }
      },
      "layers": [
        {
          "image_path": "demo/diagram.jpg",
          "mode": "draw"
        }
      ]
    }
  ]
}
```

---

## 📝 Arguments Ligne de Commande

| Argument | Description | Exemple |
|----------|-------------|---------|
| `--background-music PATH` | Musique de fond | `audio/music.mp3` |
| `--music-volume FLOAT` | Volume musique (0.0-1.0) | `0.5` |
| `--music-fade-in FLOAT` | Fondu entrée (sec) | `2.0` |
| `--music-fade-out FLOAT` | Fondu sortie (sec) | `3.0` |
| `--enable-typewriter-sound` | Active son typewriter | - |
| `--enable-drawing-sound` | Active son dessin | - |
| `--audio-config PATH` | Config audio JSON | `audio.json` |
| `--audio-output PATH` | Export audio seul | `audio.wav` |

---

## 🎬 Calcul des Timings

### Formule de Base
```
start_time = durée_cumulée_slides_précédents + délai_dans_slide
```

### Exemple
```
Slide 1: durée = 8s  → commence à 0s, finit à 8s
Slide 2: durée = 10s → commence à 8s, finit à 18s
Slide 3: durée = 6s  → commence à 18s, finit à 24s

Pour ajouter narration au début de Slide 2:
start_time = 8.0 + 0.5 = 8.5 secondes
```

---

## 🔧 Formats Audio Supportés

| Format | Extension | Recommandé Pour |
|--------|-----------|-----------------|
| MP3 | .mp3 | Musique de fond |
| WAV | .wav | Effets sonores |
| OGG | .ogg | Musique alternative |
| M4A | .m4a | Narration |
| FLAC | .flac | Haute qualité |

---

## ⚠️ Dépannage Rapide

### Erreur "pydub not installed"
```bash
pip install pydub
```

### Erreur "FFmpeg not found"
**Ubuntu/Debian:**
```bash
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**  
Télécharger depuis https://ffmpeg.org/download.html

### Audio ne se lit pas
1. Vérifier les chemins des fichiers
2. Utiliser des chemins absolus
3. Vérifier format audio supporté (MP3, WAV, OGG)

### Audio désynchronisé
1. Générer vidéo sans audio d'abord
2. Noter les durées réelles
3. Ajuster les `start_time`

---

## 📚 Documentation Complète

- **Guide Complet** : [GUIDE_AUDIO_EDITEUR.md](GUIDE_AUDIO_EDITEUR.md)
- **Guide Anglais** : [AUDIO_GUIDE.md](AUDIO_GUIDE.md)
- **Démarrage Rapide** : [AUDIO_QUICKSTART.md](AUDIO_QUICKSTART.md)
- **Détails Techniques** : [AUDIO_IMPLEMENTATION_SUMMARY.md](AUDIO_IMPLEMENTATION_SUMMARY.md)

---

## 💡 Conseils Rapides

1. **Volumes** : Narration (1.0) > Effets (0.6) > Musique (0.4) > Sons générés (0.3)
2. **Timing** : Ajouter 0.5s de marge avant/après les événements
3. **Test** : Toujours tester sur 10-15s avant la version complète
4. **Qualité** : MP3 192+ kbps, WAV pour effets, normaliser le volume
5. **Organisation** : Créer dossiers `audio/musique/`, `audio/effets/`, `audio/narration/`

---

## 🚀 Commandes Fréquentes

### Vidéo Simple avec Musique
```bash
python griboo-engine.py image.jpg \
    --background-music audio/music.mp3 \
    --music-volume 0.5
```

### Avec Sons Auto-générés
```bash
python griboo-engine.py image.jpg \
    --enable-drawing-sound \
    --enable-typewriter-sound
```

### Configuration Complète
```bash
python griboo-engine.py \
    --config slides.json \
    --audio-config audio.json
```

### Export Audio Séparé
```bash
python griboo-engine.py \
    --config slides.json \
    --audio-config audio.json \
    --audio-output audio_final.wav
```

---

## ✅ Checklist Pré-Production

- [ ] pydub installé
- [ ] FFmpeg installé et testé
- [ ] Fichiers audio préparés et testés
- [ ] Chemins vers fichiers vérifiés
- [ ] Volumes équilibrés (narration > musique)
- [ ] Timings calculés correctement
- [ ] Test sur 10-15s réussi
- [ ] Synchronisation vérifiée

---

**🎉 Prêt à créer des vidéos avec audio professionnel !**

Pour plus de détails, consultez le [Guide Complet](GUIDE_AUDIO_EDITEUR.md).

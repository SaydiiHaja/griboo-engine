# HLS Export Guide - HTTP Live Streaming

Ce guide explique comment exporter vos animations whiteboard au format HLS pour le streaming adaptatif.

## Qu'est-ce que HLS ?

HLS (HTTP Live Streaming) est un protocole de streaming développé par Apple qui permet de diffuser des vidéos de manière adaptative sur internet. Il divise la vidéo en petits segments (.ts) et utilise un fichier playlist (.m3u8) pour organiser ces segments.

### Avantages du HLS

- ✅ **Streaming adaptatif**: Ajuste automatiquement la qualité selon la bande passante
- ✅ **Compatible navigateurs**: Fonctionne nativement dans Safari, et via hls.js dans autres navigateurs
- ✅ **Faible latence**: Commence la lecture avant le téléchargement complet
- ✅ **CDN-friendly**: Facile à distribuer via un CDN
- ✅ **Reprise de lecture**: Les segments permettent une reprise facile après interruption

## Utilisation de base

### Export simple

```bash
# Générer une vidéo et l'exporter en HLS
python whiteboard_animator.py image.png --export-formats hls
```

Cela crée:
- Un dossier `vid_YYYYMMDD_HHMMSS_hls/`
- Un fichier playlist `vid_YYYYMMDD_HHMMSS.m3u8`
- Plusieurs segments vidéo `vid_YYYYMMDD_HHMMSS_000.ts`, `_001.ts`, etc.

### Export avec sortie personnalisée

```bash
# Utiliser un répertoire de sortie personnalisé
python whiteboard_animator.py image.png --output-dir my_videos --export-formats hls
```

### Export multiple formats

```bash
# Exporter en MP4, GIF et HLS simultanément
python whiteboard_animator.py image.png --export-formats gif hls
```

## Structure des fichiers HLS

Après l'export, vous aurez cette structure:

```
my_videos/
├── vid_20241102_123456.mp4           # Vidéo MP4 originale
└── vid_20241102_123456_hls/          # Dossier HLS
    ├── vid_20241102_123456.m3u8      # Fichier playlist
    ├── vid_20241102_123456_000.ts    # Segment 1
    ├── vid_20241102_123456_001.ts    # Segment 2
    ├── vid_20241102_123456_002.ts    # Segment 3
    └── ...
```

## Lecture des vidéos HLS

### Dans un navigateur web (HTML)

```html
<!DOCTYPE html>
<html>
<head>
    <title>HLS Video Player</title>
    <script src="https://cdn.jsdelivr.net/npm/hls.js@latest"></script>
</head>
<body>
    <video id="video" controls width="640" height="360"></video>
    
    <script>
        var video = document.getElementById('video');
        var videoSrc = 'path/to/vid_20241102_123456_hls/vid_20241102_123456.m3u8';
        
        if (Hls.isSupported()) {
            var hls = new Hls();
            hls.loadSource(videoSrc);
            hls.attachMedia(video);
        }
        // Safari natif
        else if (video.canPlayType('application/vnd.apple.mpegurl')) {
            video.src = videoSrc;
        }
    </script>
</body>
</html>
```

### Avec Video.js

```html
<!DOCTYPE html>
<html>
<head>
    <link href="https://vjs.zencdn.net/8.0.4/video-js.css" rel="stylesheet" />
    <script src="https://vjs.zencdn.net/8.0.4/video.min.js"></script>
</head>
<body>
    <video id="my-video" class="video-js" controls preload="auto" 
           width="640" height="360" data-setup="{}">
        <source src="path/to/vid_20241102_123456_hls/vid_20241102_123456.m3u8" 
                type="application/x-mpegURL">
    </video>
</body>
</html>
```

## Configuration avancée

### Paramètres HLS personnalisables

L'export HLS utilise les paramètres suivants par défaut:

- **Durée des segments**: 6 secondes
- **Codec vidéo**: H.264
- **Codec audio**: AAC
- **Type de playlist**: VOD (Video on Demand)
- **Qualité (CRF)**: 23

Ces paramètres peuvent être modifiés dans `docs/export_formats.py` si nécessaire.

### Modifier la durée des segments

Pour changer la durée des segments (dans `export_formats.py`):

```python
# Segments de 10 secondes au lieu de 6
result = export_hls(video_path, segment_duration=10)
```

## Intégration avec les services de streaming

### Upload vers un CDN

1. Générez votre vidéo HLS:
```bash
python whiteboard_animator.py animation.png --export-formats hls --output-dir videos
```

2. Uploadez le dossier HLS complet vers votre CDN (AWS S3, Cloudflare, etc.)

3. Configurez les en-têtes CORS si nécessaire:
```
Access-Control-Allow-Origin: *
Access-Control-Allow-Methods: GET, HEAD
```

4. Utilisez l'URL du CDN dans votre lecteur:
```javascript
var videoSrc = 'https://cdn.example.com/videos/my_video_hls/my_video.m3u8';
```

### Compatibilité mobile

HLS est nativement supporté sur:
- iOS Safari
- Android Chrome (via hls.js)
- Smart TVs

## Dépannage

### Problème: "ffmpeg not found"

**Solution**: Installez FFmpeg
```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg

# Windows
# Télécharger depuis https://ffmpeg.org/download.html
```

### Problème: Segments trop gros ou trop petits

**Solution**: Ajustez la durée des segments dans la fonction d'export

### Problème: Lecteur ne charge pas la vidéo

**Solution**: 
1. Vérifiez que tous les fichiers .ts sont accessibles
2. Vérifiez les en-têtes CORS sur le serveur
3. Ouvrez la console du navigateur pour voir les erreurs
4. Vérifiez que le chemin vers le .m3u8 est correct

## Exemples d'utilisation

### Preview rapide pour streaming

```bash
# Générer une preview basse qualité en HLS
python whiteboard_animator.py image.png --preview --export-formats hls
```

### Production haute qualité

```bash
# Générer une version haute qualité avec plusieurs formats
python whiteboard_animator.py image.png \
    --quality 18 \
    --aspect-ratio 16:9 \
    --export-formats mp4 hls gif
```

### Configuration complète avec JSON

**config.json**:
```json
{
  "save_path": "streaming_videos",
  "slides": [
    {
      "index": 0,
      "duration": 5,
      "layers": [
        {
          "image_path": "animation.png",
          "mode": "draw",
          "skip_rate": 8
        }
      ]
    }
  ]
}
```

```bash
python whiteboard_animator.py --config config.json --export-formats hls
```

## Ressources

- [HLS Specification](https://datatracker.ietf.org/doc/html/rfc8216)
- [hls.js Documentation](https://github.com/video-dev/hls.js/)
- [Video.js Documentation](https://videojs.com/)
- [FFmpeg HLS Documentation](https://ffmpeg.org/ffmpeg-formats.html#hls-2)

## Performance

L'export HLS ajoute un temps de traitement supplémentaire après la génération de la vidéo principale:
- ~10-30 secondes pour une vidéo de 1 minute
- ~1-2 minutes pour une vidéo de 10 minutes

Le temps dépend de:
- La durée de la vidéo
- La résolution
- La puissance du CPU
- Les paramètres de qualité

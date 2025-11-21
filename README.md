# Griboo Engine

Moteur de rendu vidéo whiteboard (tableau blanc) haute performance.

## 🚀 Fonctionnalités Principales

- **Animation de dessin** (main qui dessine)
- **Suivi de chemin SVG** (objets qui suivent un tracé)
- **Mode Ultra-Rapide** (`--fast`) pour le prototypage
- **Support Audio** complet (musique de fond, effets sonores, voix off)
- **Export Multi-formats** (MP4, JSON)
- **Optimisation Multi-threading**

## 🛠️ Usage

### Commande de base

```bash
python3 griboo-engine.py image1.png image2.png --output-dir rendu
```

### Mode Ultra-Rapide (Nouveau!)

Pour des rendus très rapides lors du prototypage (basse résolution, 15 FPS, pas d'audio) :

```bash
python3 griboo-engine.py image.png --fast
```

### Gestion de l'Audio

Désactiver l'audio explicitement :

```bash
python3 griboo-engine.py image.png --no-audio
```

### Configuration Avancée

Utiliser un fichier de configuration JSON pour des scènes complexes (couches, animations spécifiques) :

```bash
python3 griboo-engine.py --config config.json
```

## ⚙️ Arguments CLI

| Argument | Description |
|----------|-------------|
| `--fast` | Active le mode rendu ultra-rapide (basse résolution, 15 FPS, pas d'audio). |
| `--no-audio` | Désactive complètement le traitement audio. |
| `--preview` | Mode preview (qualité réduite pour tests rapides). |
| `--output-dir` | Répertoire de sortie pour les vidéos. |
| `--frame-rate` | Images par seconde (défaut: 30). |
| `--skip-rate` | Vitesse de dessin (plus grand = plus rapide). |

## 📋 Prérequis

- Python 3.8+
- OpenCV (`opencv-python`)
- NumPy
- FFmpeg (recommandé pour l'encodage rapide)

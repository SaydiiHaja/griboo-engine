# Custom Save Path Configuration

Cette fonctionnalité vous permet de personnaliser le répertoire d'exportation des vidéos générées.

## Méthodes de Configuration

Il existe deux façons de configurer un chemin de sauvegarde personnalisé :

### 1. Via l'argument en ligne de commande `--output-dir`

Vous pouvez spécifier un répertoire personnalisé directement depuis la ligne de commande :

```bash
# Chemin relatif (par rapport au répertoire du projet)
python whiteboard_animator.py image.png --output-dir my_videos

# Chemin absolu
python whiteboard_animator.py image.png --output-dir /home/user/projects/videos

# Avec plusieurs options
python whiteboard_animator.py image.png --output-dir custom_output --frame-rate 60 --quality 18
```

### 2. Via le fichier de configuration JSON

Vous pouvez définir le `save_path` dans votre fichier de configuration JSON :

```json
{
  "save_path": "my_custom_videos",
  "slides": [
    {
      "index": 0,
      "duration": 3,
      "skip_rate": 10,
      "layers": [
        {
          "image_path": "examples/layer1.png",
          "position": {"x": 0, "y": 0},
          "z_index": 1,
          "skip_rate": 8,
          "mode": "draw"
        }
      ]
    }
  ]
}
```

Puis utilisez-le avec :

```bash
python whiteboard_animator.py --config examples/custom_save_path_config.json
```

## Priorité de Configuration

Lorsque plusieurs méthodes sont utilisées simultanément, la priorité est la suivante :

1. **Argument CLI `--output-dir`** (priorité la plus élevée)
2. **Configuration JSON `save_path`**
3. **Valeur par défaut** : `save_videos` (si aucune configuration n'est fournie)

### Exemple de priorité

```bash
# La vidéo sera sauvegardée dans "cli_output" (priorité CLI)
# même si le JSON spécifie un autre save_path
python whiteboard_animator.py --config config.json --output-dir cli_output
```

## Types de Chemins

### Chemins Relatifs

Les chemins relatifs sont interprétés par rapport au répertoire racine du projet :

```json
{
  "save_path": "output/videos"
}
```

Cela créera le répertoire `<projet>/output/videos/`

### Chemins Absolus

Les chemins absolus sont utilisés tels quels :

```json
{
  "save_path": "/home/user/my_project/videos"
}
```

ou en ligne de commande :

```bash
python whiteboard_animator.py image.png --output-dir /tmp/whiteboard_videos
```

## Création Automatique du Répertoire

Le répertoire spécifié sera créé automatiquement s'il n'existe pas. Vous n'avez pas besoin de le créer manuellement.

## Exemples Pratiques

### Exemple 1 : Organisation par projet

```bash
# Projet A
python whiteboard_animator.py projectA.png --output-dir projects/projectA/videos

# Projet B
python whiteboard_animator.py projectB.png --output-dir projects/projectB/videos
```

### Exemple 2 : Organisation par date

```bash
# Utiliser la date du jour
python whiteboard_animator.py image.png --output-dir "videos/$(date +%Y-%m-%d)"
```

### Exemple 3 : Plusieurs configurations avec chemins différents

**config_youtube.json** :
```json
{
  "save_path": "output/youtube",
  "slides": [...]
}
```

**config_tiktok.json** :
```json
{
  "save_path": "output/tiktok",
  "slides": [...]
}
```

```bash
python whiteboard_animator.py --config config_youtube.json
python whiteboard_animator.py --config config_tiktok.json
```

## Notes

- Le répertoire par défaut reste `save_videos` pour maintenir la compatibilité avec les scripts existants
- Les fichiers JSON d'animation exportés (avec `--export-json`) seront également sauvegardés dans le même répertoire
- Les formats supplémentaires (GIF, WebM, etc.) seront également exportés dans ce répertoire

## Voir Aussi

- [README.md](README.md) - Documentation principale
- [EXAMPLES_USAGE.md](EXAMPLES_USAGE.md) - Exemples d'utilisation
- [examples/custom_save_path_config.json](examples/custom_save_path_config.json) - Exemple de configuration

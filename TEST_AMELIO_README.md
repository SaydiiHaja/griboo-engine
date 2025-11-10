# Tests Amelio - Guide d'utilisation

Ce document explique comment utiliser les tests pour les fonctionnalités amelio.

## Fichiers de Test

### test_amelio_features.py

Script de test principal qui valide:
1. Sélection de scènes (--from-scene, --to-scene)
2. Génération de configuration de polices (--generate-font-config)
3. Liste des polices (--list-fonts)

### test_scene_selection.json

Configuration de test avec 4 scènes pour tester la sélection de scènes.

## Exécution des Tests

### Test Complet

```bash
# Exécuter tous les tests
python test_amelio_features.py
```

### Tests Individuels

#### Test de Sélection de Scènes

```bash
# Toutes les scènes
python whiteboard_animator.py --config test_scene_selection.json --preview

# À partir de la scène 1
python whiteboard_animator.py --config test_scene_selection.json --from-scene 1 --preview

# Plage de scènes 1-2
python whiteboard_animator.py --config test_scene_selection.json --from-scene 1 --to-scene 2 --preview

# Une seule scène
python whiteboard_animator.py --config test_scene_selection.json --from-scene 2 --to-scene 2 --preview
```

#### Test de Configuration de Polices

```bash
# Lister les polices disponibles
python whiteboard_animator.py --list-fonts

# Générer la configuration
python whiteboard_animator.py --generate-font-config
```

## Résultats Attendus

### Sélection de Scènes

#### Test 1: Toutes les scènes
```
🎬 TRAITEMENT DE 4 SLIDE(S) DEPUIS LA CONFIGURATION
✅ 4 vidéos générées
```

#### Test 2: De la scène 1 à la fin
```
🎯 Mode Sélection de Scène: [1-end]
   Scènes sélectionnées: 3 sur 4
🎬 TRAITEMENT DE 3 SLIDE(S) DEPUIS LA CONFIGURATION
✅ 3 vidéos générées avec transitions
```

#### Test 3: Plage 1-2
```
🎯 Mode Sélection de Scène: [1-2]
   Scènes sélectionnées: 2 sur 4
🎬 TRAITEMENT DE 2 SLIDE(S) DEPUIS LA CONFIGURATION
✅ 2 vidéos générées avec transitions
```

#### Test 4: Scène unique
```
🎯 Mode Sélection de Scène: [2-2]
   Scènes sélectionnées: 1 sur 4
🎬 TRAITEMENT DE 1 SLIDE(S) DEPUIS LA CONFIGURATION
✅ 1 vidéo générée
```

### Configuration de Polices

#### Liste des Polices
```
📝 Available Fonts:
============================================================
  Bebas Neue                               [normal]
  DejaVu Sans                              [italic, normal, bold]
  Lato                                     [italic, bold_italic, bold, normal]
  ... (autres polices)
============================================================
Total: 21 fonts
```

#### Génération de Configuration
```
🔧 Generating font configuration...
  🔍 Scanning system for fonts...
  ✅ Added: Lato (italic, bold_italic, bold, normal)
  ✅ Added: DejaVu Sans (italic, normal, bold)
  ... (autres polices)
  🔍 Scanning local fonts directory: /path/to/fonts
  ✅ Added local: Pacifico (normal)
  ✅ Added local: Bebas Neue (normal)

  ✅ Font configuration saved to: fonts.json
  📊 Total fonts: 21 (19 new)
```

## Validation des Résultats

### Vérification Manuelle

#### Scènes Générées

Les vidéos générées sont dans `save_videos/`:
```bash
ls -lh save_videos/whiteboard_animation_*.mp4
```

Vérifier que:
- ✅ Le nombre de vidéos correspond à la sélection
- ✅ Les transitions sont préservées entre scènes
- ✅ Le contenu des scènes est correct

#### Configuration de Polices

Vérifier `fonts.json`:
```bash
cat fonts.json | jq .
```

Vérifier que:
- ✅ La structure JSON est valide
- ✅ Les polices locales sont incluses (chemins relatifs)
- ✅ Les polices système sont incluses (chemins absolus)
- ✅ Les styles sont correctement détectés

## Dépannage

### Erreur: Module 'cv2' not found

```bash
pip install opencv-python numpy pillow fonttools
```

### Erreur: Font file not found

Vérifier que les polices locales existent:
```bash
ls -l fonts/*/
```

### Erreur: No scenes selected

Vérifier les indices de scènes dans la configuration:
```bash
cat test_scene_selection.json | jq '.slides[].index'
```

### Vidéos non générées

Vérifier les permissions du répertoire de sortie:
```bash
ls -ld save_videos/
mkdir -p save_videos
```

## Nettoyage

### Supprimer les Vidéos de Test

```bash
rm -f save_videos/whiteboard_animation_*.mp4
```

### Restaurer la Configuration Originale

```bash
# Sauvegarder la configuration générée
cp fonts.json fonts.json.generated

# Restaurer l'originale (si sauvegardée)
cp fonts.json.backup fonts.json
```

## Intégration Continue

### Script CI/CD

```bash
#!/bin/bash
set -e

echo "Running amelio feature tests..."

# Install dependencies
pip install opencv-python numpy pillow fonttools

# Run tests
python test_amelio_features.py

# Check exit code
if [ $? -eq 0 ]; then
    echo "✅ All tests passed"
    exit 0
else
    echo "❌ Tests failed"
    exit 1
fi
```

## Performances

### Temps d'Exécution Typiques

| Test | Mode | Durée |
|------|------|-------|
| 4 scènes | Normal | ~2-3 min |
| 4 scènes | Preview | ~30-45 sec |
| 2 scènes | Preview | ~15-20 sec |
| 1 scène | Preview | ~5-10 sec |
| Font config | - | ~2-5 sec |

### Optimisations

Pour des tests plus rapides:
- Utiliser `--preview` pour basse résolution
- Réduire `--frame-rate` (ex: 10 fps)
- Tester des plages de scènes réduites
- Utiliser `--quality-preset preview`

## Support

Pour toute question ou problème:
1. Consulter [AMELIO_IMPROVEMENTS.md](AMELIO_IMPROVEMENTS.md)
2. Vérifier [SECURITY_SUMMARY_AMELIO.md](SECURITY_SUMMARY_AMELIO.md)
3. Lire [MULTITHREADING_GUIDE.md](MULTITHREADING_GUIDE.md)

## Maintenance

### Mise à Jour des Tests

Quand ajouter de nouveaux tests:
- Nouvelles fonctionnalités de sélection de scènes
- Nouveaux formats de configuration de polices
- Cas limites identifiés
- Régressions détectées

### Exécution Régulière

Recommandations:
- ✅ Exécuter avant chaque commit important
- ✅ Inclure dans le pipeline CI/CD
- ✅ Tester après mise à jour des dépendances
- ✅ Valider après modifications de configuration

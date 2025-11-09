# Fix: path_config stocké dans le layer au lieu de shape_config.points

## Problème résolu

Lorsqu'un `path_config` était fourni via auto-extraction SVG ou path_template, les points étaient stockés dans `shape_config['points']` pour créer un polygon. Cependant, le système s'attendait à trouver un `path_config` au niveau du layer pour les animations `path_follow`.

### Symptômes
- Les animations `path_follow` ne fonctionnaient pas avec les points auto-extraits
- Les points étaient accessibles uniquement via `shape_config['points']`
- Confusion entre la configuration du rendu (shape_config) et les données de chemin (path_config)

## Solution implémentée

### Changements principaux dans `whiteboard_animator.py`

#### 1. Extraction SVG (ligne ~6772)
```python
# AVANT: Les points étaient dans shape_config
shape_config = {
    'shape': 'polygon',
    'points': points,  # ❌ Points dans shape_config
    'color': ...,
}

# APRÈS: Les points sont dans layer.path_config
layer['path_config'] = points  # ✅ Points dans layer
shape_config = {
    'shape': 'polygon',  # ✅ Pas de points ici
    'color': ...,
}
```

#### 2. Path template (ligne ~6808)
Même traitement : `layer['path_config'] = points` au lieu de `shape_config['points'] = points`

#### 3. Path_config prédéfini (ligne ~6920)
Les points fournis directement sont maintenant stockés dans `layer['path_config']` uniquement.

#### 4. Rendu des formes (lignes ~6954, ~8368, ~8717)
Le code récupère temporairement les points depuis `layer['path_config']` pour le rendu:

```python
# Pour polygon shapes, ajouter temporairement les points pour le rendu
render_config = shape_config.copy()
if shape_type == 'polygon' and 'path_config' in layer:
    render_config['points'] = layer['path_config']

layer_img = render_shape_to_image(render_config, width, height)
```

## Avantages de cette approche

1. **Séparation des responsabilités**: 
   - `shape_config` contient les métadonnées de rendu (couleur, épaisseur, etc.)
   - `layer['path_config']` contient les points du chemin

2. **Compatibilité avec path_follow**: 
   - Les animations `path_follow` trouvent maintenant le `path_config` au bon endroit

3. **Cohérence**: 
   - Tous les chemins (SVG, template, prédéfini) sont traités de la même manière

4. **Pas de duplication**: 
   - Les points ne sont plus dupliqués entre `shape_config` et `layer`

## Tests validés

✅ **test-layer.json**: Configuration avec path_config prédéfini
- 283 points chargés correctement
- Vidéo générée: 8.83s, 265 frames

✅ **path_follow_demo.json**: Animation path_follow sur image
- 1396 points de tracé
- Animation fonctionnelle

✅ **layer-by-layer-demo.json**: Multi-couches avec formes
- 9 couches animées progressivement
- Toutes les formes rendues correctement

## Migration pour les utilisateurs

### Si vous aviez du code qui accédait à shape_config['points']

```python
# AVANT
points = layer['shape_config']['points']

# APRÈS
points = layer['path_config']
```

### Format de configuration JSON (inchangé)

La configuration JSON reste identique:

```json
{
  "layers": [
    {
      "type": "shape",
      "path_config": [
        {"x": 10, "y": 10},
        {"x": 50, "y": 50}
      ],
      "shape_config": {
        "color": "#000000",
        "stroke_width": 2
      }
    }
  ]
}
```

## Rétrocompatibilité

Une logique de fallback existe pour la rétrocompatibilité (ligne ~7516):
- Si `path_config` n'existe pas mais que `shape_config['points']` existe
- Le système convertira automatiquement `shape_config['points']` en `path_config`

Cependant, le nouveau code ne créera plus de points dans `shape_config`.

## Fichiers modifiés

- `whiteboard_animator.py`: Modifications principales
- `test_path_config_layer.py`: Tests de validation

## Commit

Hash: 2cf28c1e801199b971904e6a6da5b84d89f50aa2
Date: 2025-11-09
Message: "Changes before error encountered"

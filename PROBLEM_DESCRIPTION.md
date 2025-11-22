# Problème : Désalignement du remplissage SVG avec le contour

## Contexte
Dans `griboo-engine.py`, lors du rendu d'une couche de type `shape` avec un SVG en mode `draw` :
- Le **contour** (stroke) est dessiné point par point en suivant les coordonnées du path extrait
- Le **remplissage** (fill) est appliqué en rasterisant le SVG complet

## Symptôme
Le contour orange et le remplissage bleu ne sont **pas alignés** - il y a un décalage visible entre les deux.

![Désalignement visible](file:///home/armel/.gemini/antigravity/brain/03863708-7945-470e-a275-894a8db0f9e4/uploaded_image_1763794979900.png)

## Cause racine
**Deux systèmes de coordonnées différents** :

1. **Contour (stroke)** :
   - Utilise les points du `path_config` extraits du SVG
   - Ces points sont **transformés** selon les dimensions de la couche (`width`, `height`) et sa position
   - Exemple : points mis à l'échelle de 693×693 vers 1664×1664 et décalés à (688, 258)

2. **Remplissage (fill)** - AVANT le fix :
   - Calculait une **bounding box** à partir des points dessinés : 619×564px
   - Rasterisait le SVG à cette taille
   - Le positionnait selon la bbox, pas selon la position de la couche

**Conséquence** : Le SVG rasterisé (619×564) ne correspondait pas à la taille transformée de la couche (1664×1664), causant le désalignement.

## Solution implémentée

### 1. Stockage des dimensions transformées
Lors de l'extraction du SVG (lignes 9122-9127 et 9223-9236) :
```python
# Stocker les dimensions et position APRÈS transformation
layer['_scaled_width'] = layer_width      # Ex: 1664
layer['_scaled_height'] = layer_height    # Ex: 1664
layer['_scaled_position'] = (x, y)        # Ex: (688, 258)
```

### 2. Passage des dimensions dans la chaîne d'appels
Ajout de paramètres à :
- `draw_path_follow()` (ligne 7255)
- `draw_masked_object()` (ligne 8292)
- Appel depuis `process_layer()` (ligne 10254)

### 3. Rasterisation avec dimensions exactes
Dans `draw_path_follow()` (lignes 7944-7952) :
```python
if svg_layer_width is not None:
    # Utiliser les dimensions EXACTES de la couche transformée
    svg_width = int(svg_layer_width)    # 1664 au lieu de 619
    svg_height = int(svg_layer_height)  # 1664 au lieu de 564
    svg_x = int(svg_layer_x)            # 688
    svg_y = int(svg_layer_y)            # 258
    
    # Rasteriser à la taille exacte
    svg_rgba = _rasterize_svg(svg_path, svg_width, svg_height)
    
    # Positionner à l'endroit exact
    variables.drawn_frame[dst_y1:dst_y2, dst_x1:dst_x2] = blended
```

## Résultat
✅ **Alignement parfait** :
- SVG rasterisé à **1664×1664px** (taille exacte de la couche)
- Positionné à **(688, 258)** (position exacte transformée)  
- **490,306 pixels** remplis (au lieu de 59,105)
- Contour et remplissage parfaitement superposés

## Fichiers modifiés
- `griboo-engine.py` : Lignes 7243-7259, 7944-8010, 8288-8342, 9122-9127, 9223-9236, 10254-10277

## Configuration de test
```json
{
  "type": "shape",
  "mode": "draw",
  "svg_path": "docs/img/up-arrow-with-scribble-svgrepo-com.svg",
  "width": 693.67,
  "height": 693.67,
  "position": {"x": 286.84, "y": 107.84},
  "final_fill_color": "#00CCFF",
  "shape_config": {
    "color": "#FFAA33"
  }
}
```

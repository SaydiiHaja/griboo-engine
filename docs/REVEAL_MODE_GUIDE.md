# Mode Révélation Path Follow - Guide d'utilisation

## 📖 Présentation

Le mode révélation (`reveal_mode`) est une amélioration du mode `path_follow` qui permet de révéler progressivement l'image SVG originale au lieu de tracer une ligne synthétique.

### Différence avec le mode classique

**Mode classique** (`reveal_mode: false`) :
- Le stylo suit les points du tracé SVG
- Une ligne synthétique est dessinée point par point
- La couleur est extraite de l'image originale mais le tracé est recréé

**Mode révélation** (`reveal_mode: true`) :
- Le stylo suit les mêmes points du tracé SVG
- L'image SVG originale est révélée progressivement
- Un cercle de révélation suit la pointe du stylo
- L'effet visuel est comme un "grattage" qui révèle l'image en dessous

## 🎯 Cas d'usage

Le mode révélation est idéal pour :
- Révéler des dessins SVG complexes avec leurs couleurs et textures originales
- Créer des animations de type "scratch card" (carte à gratter)
- Préserver la qualité et les détails de l'image SVG originale
- Animations artistiques où le tracé doit révéler une œuvre complète

## ⚙️ Configuration

### Paramètres disponibles

```json
{
  "layers": [
    {
      "image_path": "image.svg",
      "mode": "path_follow",
      "reveal_mode": true,
      "reveal_radius": 15,
      "skip_rate": 3,
      "position": "center"
    }
  ]
}
```

#### `reveal_mode` (booléen)
- **Valeur par défaut** : `false`
- **Description** : Active le mode révélation
- **Valeurs** :
  - `true` : Mode révélation activé (révèle l'image SVG originale)
  - `false` : Mode classique (trace une ligne synthétique)

#### `reveal_radius` (entier)
- **Valeur par défaut** : `15`
- **Description** : Rayon du cercle de révélation en pixels
- **Conseils** :
  - Petit rayon (5-10px) : Révélation fine et précise
  - Rayon moyen (15-20px) : Équilibre entre précision et couverture
  - Grand rayon (25-40px) : Révélation large et rapide

## 📝 Exemples

### Exemple 1 : Révélation d'une flèche SVG

```json
{
  "slides": [
    {
      "duration": 8,
      "background": "#ffffff",
      "layers": [
        {
          "image_path": "doodle/arrow.svg",
          "mode": "path_follow",
          "reveal_mode": true,
          "reveal_radius": 15,
          "skip_rate": 3,
          "position": "center"
        }
      ]
    }
  ]
}
```

### Exemple 2 : Mode classique (rétrocompatibilité)

```json
{
  "slides": [
    {
      "duration": 6,
      "background": "#ffffff",
      "layers": [
        {
          "image_path": "doodle/arrow.svg",
          "mode": "path_follow",
          "reveal_mode": false,
          "skip_rate": 3,
          "position": "center"
        }
      ]
    }
  ]
}
```

### Exemple 3 : Révélation rapide avec grand rayon

```json
{
  "layers": [
    {
      "image_path": "logo.svg",
      "mode": "path_follow",
      "reveal_mode": true,
      "reveal_radius": 30,
      "skip_rate": 2
    }
  ]
}
```

## 🔧 Détails techniques

### Algorithme de révélation

1. **Initialisation** :
   - Création d'un masque de révélation (noir = masqué, blanc = révélé)
   - Frame de dessin initialisée avec fond blanc

2. **Pour chaque point du tracé** :
   - Si c'est le premier point : dessiner un cercle dans le masque
   - Sinon : dessiner une ligne continue entre les points dans le masque
   - Copier les pixels de l'image SVG originale vers la frame de dessin
   - Uniquement pour les zones révélées (masque > 0)

3. **Finalisation** :
   - Afficher l'image SVG complète à la fin de l'animation

### Compatibilité

- ✅ Compatible avec tous les formats SVG
- ✅ Support des tracés avec pen_up (ruptures de tracé)
- ✅ Compatible avec path_config prédéfini
- ✅ Rétrocompatible : si `reveal_mode` n'est pas spécifié, le mode classique est utilisé

## 🧪 Tests

### Test de configuration

```bash
python3 test_reveal_mode.py
```

### Test de la logique de révélation

```bash
python3 test_simple_reveal.py
```

### Génération d'une vidéo de test

```bash
python3 whiteboard_animator.py \
  --config examples/path_follow_reveal_demo.json \
  --output /tmp/reveal_demo.mp4
```

## 🎨 Conseils d'utilisation

### Choisir le bon rayon

- **Images simples** (logos, formes géométriques) : `reveal_radius: 10-15`
- **Illustrations détaillées** : `reveal_radius: 15-20`
- **Animations rapides** : `reveal_radius: 25-35`

### Optimiser la vitesse

- Ajuster `skip_rate` pour contrôler la vitesse d'animation
- `skip_rate: 1` = animation très lente (tous les points)
- `skip_rate: 5` = animation rapide (un point sur 5)

### Qualité visuelle

- Utilisez des SVG de haute qualité pour un meilleur rendu
- Le mode révélation préserve tous les détails de l'image originale
- Idéal pour les SVG avec des dégradés, textures ou effets complexes

## 🐛 Dépannage

### L'image n'apparaît pas

- Vérifiez que `reveal_mode: true` est bien dans la configuration
- Vérifiez le chemin du fichier SVG
- Assurez-vous que le SVG contient des tracés visibles

### La révélation est trop lente/rapide

- Ajustez `skip_rate` (plus petit = plus lent, plus grand = plus rapide)
- Ajustez `reveal_radius` (plus grand = révélation plus rapide)

### Le mode classique ne fonctionne plus

- La fonctionnalité est rétrocompatible
- Si `reveal_mode` n'est pas spécifié ou est `false`, le mode classique est utilisé
- Testez avec `examples/path_follow_classic_demo.json`

## 📚 Ressources

- Configuration complète : `examples/path_follow_reveal_demo.json`
- Test de rétrocompatibilité : `examples/path_follow_classic_demo.json`
- Tests unitaires : `test_reveal_mode.py` et `test_simple_reveal.py`

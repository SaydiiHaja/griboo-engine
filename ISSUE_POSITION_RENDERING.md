# Problème de positionnement et d’alignement des couches dans la génération vidéo

## Description
## À propos du fichier test-layer.json

Le fichier `test-layer.json` est utilisé pour décrire la scène à générer : il contient la liste des éléments (textes, images) à afficher, avec leurs coordonnées (`x`, `y`), leur taille, leur alignement, etc.

Ce fichier sert de référence pour tester le positionnement : en modifiant les valeurs dans le JSON, on devrait voir les éléments bouger dans la vidéo générée. Or, à cause du bug, les changements dans `test-layer.json` n’ont pas d’effet visible : les éléments restent centrés ou mal placés, ce qui permet de reproduire et d’illustrer le problème facilement.

Exemple d’extrait du fichier :
```json
{
	"slides": [
		{
			"layers": [
				{
					"type": "text",
					"text": "Votre texte ici",
					"x": 200,
					"y": 100,
					"font_size": 36,
					"align": "center"
				},
				{
					"type": "image",
					"path": "assets/personne.png",
					"x": 0,
					"y": 50,
					"width": 120,
					"height": 120
				},
				{
					"type": "image",
					"path": "assets/bulle.png",
					"x": 400,
					"y": 60,
					"width": 180,
					"height": 100
				}
			]
		}
	]
}
```

Ce fichier permet donc de vérifier si le positionnement fonctionne correctement : si le bug est présent, les éléments ne respectent pas les coordonnées du JSON.

Lors de la génération d’une scène à partir d’un fichier JSON (ex: `test-layer.json`), les éléments (textes, images) ne sont pas positionnés correctement sur le canvas. Le code mélange la gestion des coordonnées (`position: {x, y}`) et l’alignement (`align: "center"`, `"right"`), ce qui fausse le placement :
- Les éléments sont souvent centrés ou décalés, au lieu d’être placés à la position exacte indiquée dans le JSON.
- Les images et textes ne respectent pas le point d’origine (`x`, `y`) comme coin supérieur gauche.

## Comportement attendu

- Chaque couche doit être positionnée sur la scène à la coordonnée (`x`, `y`) donnée dans le JSON, qui doit correspondre au coin supérieur gauche de l’élément.
- L’alignement (`center`, `right`, `left`) doit seulement influencer la disposition interne du texte, pas déplacer le point d’origine.
- Les images doivent être placées à la position exacte sans recentrage automatique.

## Exemples visuels
### Exemple 1 : Texte centré

#### Image de l’éditeur
Le texte est parfaitement positionné et aligné :
— Le texte “Votre texte ici” apparaît exactement à la position définie dans le JSON (par exemple, centré horizontalement ou à une coordonnée précise).
— L’alignement (gauche, centre, droite) est respecté à l’intérieur de la boîte du texte.
— La disposition correspond exactement à ce qui est prévu dans la configuration.

#### Image de la vidéo générée
Le texte est mal placé :
— Le texte est systématiquement centré sur la scène, peu importe la position demandée dans le JSON.
— Changer les coordonnées dans le JSON ne change rien : le texte reste au centre.
— L’alignement ne s’applique pas correctement, la disposition ne correspond pas à l’éditeur.

### Exemple visuel détaillé

#### Image de l’éditeur
Les éléments sont parfaitement positionnés :
— L’image de la personne est bien à gauche.
— La bulle est bien à droite.
— Le texte “Votre texte ici” est centré entre les deux images.
La disposition respecte exactement les coordonnées et l’organisation définies dans le JSON.

#### Image de la vidéo générée
Les éléments sont mal placés :
— L’image de la personne est trop centrée, pas collée à gauche.
— La bulle est trop grande et trop centrée, pas à droite.
— Le texte est décalé, il n’est plus au centre entre les deux images.
La composition ne correspond pas à ce qui est prévu dans l’éditeur.

## Cause technique

Le code ne respecte pas les coordonnées absolues (`x`, `y`) du JSON pour chaque élément. Il applique un centrage ou une mise à l’échelle automatique qui fausse la disposition. Résultat : la scène finale ne ressemble pas à la maquette de l’éditeur.

## Commande de génération

Pour générer la vidéo à partir du JSON :
```bash
python whiteboard_animator.py --config examples/test-layer.json --output output_video.mp4
```

## Proposition de correction

- Modifier la logique de rendu pour utiliser la position du JSON comme référence absolue.
- Appliquer l’alignement uniquement au rendu interne du texte, sans déplacer le point d’origine.
- Vérifier que les images sont placées à la position exacte sans recentrage.

---

**Cette issue vise à garantir que la composition de la scène respecte fidèlement la structure décrite dans le JSON, pour un placement précis et intuitif des éléments.**

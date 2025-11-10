import json
import math
from pathlib import Path
from typing import Dict, List, Tuple, Optional

class PathConfigTemplate:
    """
    Système de template pour path_config permettant le scaling automatique
    et les transformations géométriques.
    
    Usage:
        # 1. Créer un template une seule fois
        template = PathConfigTemplate.from_svg('fin.svg', base_width=640, base_height=640)
        template.save('fin_template.json')
        
        # 2. Réutiliser le template avec différentes tailles
        template = PathConfigTemplate.load('fin_template.json')
        scaled_config = template.scale_to(width=800, height=450)
        
        # 3. Appliquer des transformations
        rotated = template.transform('rotate', angle=45)
        flipped = template.transform('flip_x')
    """
    
    def __init__(self, path_config: List[Dict], base_width: float, base_height: float, 
                 metadata: Optional[Dict] = None):
        """
        Initialise un template de path_config.
        
        Args:
            path_config: Liste des points du chemin
            base_width: Largeur de référence
            base_height: Hauteur de référence
            metadata: Métadonnées optionnelles (couleurs, fermeture, etc.)
        """
        self.path_config = path_config
        self.base_width = base_width
        self.base_height = base_height
        self.metadata = metadata or {}
        
        # Calculer les bounds du path original
        self._calculate_bounds()
    
    def _calculate_bounds(self):
        """Calcule les dimensions réelles du path."""
        if not self.path_config:
            self.bounds = {'min_x': 0, 'max_x': 0, 'min_y': 0, 'max_y': 0}
            return
        
        xs = [p['x'] for p in self.path_config]
        ys = [p['y'] for p in self.path_config]
        
        self.bounds = {
            'min_x': min(xs),
            'max_x': max(xs),
            'min_y': min(ys),
            'max_y': max(ys),
            'width': max(xs) - min(xs),
            'height': max(ys) - min(ys)
        }
    
    # ============================================================================
    # TRANSFORMATIONS GÉOMÉTRIQUES
    # ============================================================================
    
    @staticmethod
    def _preserve_metadata(point: Dict, new_x: float, new_y: float) -> Dict:
        """Helper pour préserver les métadonnées d'un point lors des transformations."""
        new_point = {
            'x': round(new_x, 2),
            'y': round(new_y, 2)
        }
        for key in ['pen_up', 'path_id', 'is_closed']:
            if key in point:
                new_point[key] = point[key]
        return new_point
    
    @staticmethod
    def translate(points: List[Dict], dx: float, dy: float) -> List[Dict]:
        """Déplace le path (translation)."""
        return [PathConfigTemplate._preserve_metadata(p, p['x'] + dx, p['y'] + dy) 
                for p in points]
    
    @staticmethod
    def rotate(points: List[Dict], angle_degrees: float, 
               center_x: Optional[float] = None, 
               center_y: Optional[float] = None) -> List[Dict]:
        """
        Rotation du path autour d'un point.
        
        Args:
            angle_degrees: Angle en degrés (positif = horaire)
            center_x, center_y: Centre de rotation (par défaut: centre du path)
        """
        if not points:
            return points
        
        # Calculer le centre si non fourni
        if center_x is None or center_y is None:
            xs = [p['x'] for p in points]
            ys = [p['y'] for p in points]
            center_x = (min(xs) + max(xs)) / 2
            center_y = (min(ys) + max(ys)) / 2
        
        angle_rad = math.radians(angle_degrees)
        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)
        
        rotated = []
        for p in points:
            # Translater vers l'origine
            x = p['x'] - center_x
            y = p['y'] - center_y
            
            # Appliquer la rotation
            new_x = x * cos_a - y * sin_a + center_x
            new_y = x * sin_a + y * cos_a + center_y
            
            rotated.append(PathConfigTemplate._preserve_metadata(p, new_x, new_y))
        
        return rotated
    
    @staticmethod
    def flip_x(points: List[Dict], axis_x: Optional[float] = None) -> List[Dict]:
        """
        Miroir horizontal (flip autour d'un axe vertical).
        
        Args:
            axis_x: Position de l'axe vertical (par défaut: centre du path)
        """
        if not points:
            return points
        
        if axis_x is None:
            xs = [p['x'] for p in points]
            axis_x = (min(xs) + max(xs)) / 2
        
        return [PathConfigTemplate._preserve_metadata(p, 2 * axis_x - p['x'], p['y']) 
                for p in points]
    
    @staticmethod
    def flip_y(points: List[Dict], axis_y: Optional[float] = None) -> List[Dict]:
        """
        Miroir vertical (flip autour d'un axe horizontal).
        
        Args:
            axis_y: Position de l'axe horizontal (par défaut: centre du path)
        """
        if not points:
            return points
        
        if axis_y is None:
            ys = [p['y'] for p in points]
            axis_y = (min(ys) + max(ys)) / 2
        
        return [PathConfigTemplate._preserve_metadata(p, p['x'], 2 * axis_y - p['y']) 
                for p in points]
    
    @staticmethod
    def skew(points: List[Dict], skew_x: float = 0, skew_y: float = 0) -> List[Dict]:
        """
        Cisaillement (skew/shear) du path.
        
        Args:
            skew_x: Inclinaison horizontale en degrés
            skew_y: Inclinaison verticale en degrés
        """
        if not points:
            return points
        
        tan_x = math.tan(math.radians(skew_x))
        tan_y = math.tan(math.radians(skew_y))
        
        return [PathConfigTemplate._preserve_metadata(
                    p, 
                    p['x'] + p['y'] * tan_x,
                    p['y'] + p['x'] * tan_y
                ) for p in points]
    
    @staticmethod
    def scale_non_uniform(points: List[Dict], scale_x: float, scale_y: float,
                         center_x: Optional[float] = None,
                         center_y: Optional[float] = None) -> List[Dict]:
        """
        Scale avec des facteurs différents sur X et Y.
        
        Args:
            scale_x: Facteur de scale horizontal
            scale_y: Facteur de scale vertical
            center_x, center_y: Centre du scale (par défaut: centre du path)
        """
        if not points:
            return points
        
        if center_x is None or center_y is None:
            xs = [p['x'] for p in points]
            ys = [p['y'] for p in points]
            center_x = (min(xs) + max(xs)) / 2
            center_y = (min(ys) + max(ys)) / 2
        
        return [PathConfigTemplate._preserve_metadata(
                    p,
                    center_x + (p['x'] - center_x) * scale_x,
                    center_y + (p['y'] - center_y) * scale_y
                ) for p in points]
    
    @staticmethod
    def matrix_transform(points: List[Dict], a: float, b: float, c: float, 
                        d: float, e: float, f: float) -> List[Dict]:
        """
        Transformation matricielle 2D complète.
        
        Matrix: [a c e]
                [b d f]
                [0 0 1]
        
        Exemples de matrices:
            - Identité: (1, 0, 0, 1, 0, 0)
            - Translation: (1, 0, 0, 1, tx, ty)
            - Scale: (sx, 0, 0, sy, 0, 0)
            - Rotation: (cos, sin, -sin, cos, 0, 0)
        """
        if not points:
            return points
        
        return [PathConfigTemplate._preserve_metadata(
                    p,
                    a * p['x'] + c * p['y'] + e,
                    b * p['x'] + d * p['y'] + f
                ) for p in points]
    
    @staticmethod
    def wave_distortion(points: List[Dict], amplitude: float = 10, 
                       frequency: float = 0.01, axis: str = 'x') -> List[Dict]:
        """
        Applique une déformation en vague.
        
        Args:
            amplitude: Amplitude de la vague
            frequency: Fréquence de la vague
            axis: 'x' ou 'y' - axe le long duquel la vague se propage
        """
        if not points:
            return points
        
        if axis == 'x':
            return [PathConfigTemplate._preserve_metadata(
                        p,
                        p['x'],
                        p['y'] + amplitude * math.sin(p['x'] * frequency)
                    ) for p in points]
        else:  # axis == 'y'
            return [PathConfigTemplate._preserve_metadata(
                        p,
                        p['x'] + amplitude * math.sin(p['y'] * frequency),
                        p['y']
                    ) for p in points]
    
    @staticmethod
    def polar_warp(points: List[Dict], strength: float = 1.0,
                  center_x: Optional[float] = None,
                  center_y: Optional[float] = None) -> List[Dict]:
        """
        Déformation polaire (effet d'enroulement).
        
        Args:
            strength: Force de la déformation
            center_x, center_y: Centre de la déformation
        """
        if not points:
            return points
        
        if center_x is None or center_y is None:
            xs = [p['x'] for p in points]
            ys = [p['y'] for p in points]
            center_x = (min(xs) + max(xs)) / 2
            center_y = (min(ys) + max(ys)) / 2
        
        warped = []
        for p in points:
            dx = p['x'] - center_x
            dy = p['y'] - center_y
            
            distance = math.sqrt(dx * dx + dy * dy)
            if distance > 0:
                angle = math.atan2(dy, dx)
                new_distance = distance * (1 + strength * math.sin(angle * 2))
                
                warped.append(PathConfigTemplate._preserve_metadata(
                    p,
                    center_x + new_distance * math.cos(angle),
                    center_y + new_distance * math.sin(angle)
                ))
            else:
                warped.append(p.copy())
        
        return warped
    
    @staticmethod
    def fit_to_bounds(points: List[Dict], x: float, y: float, 
                     width: float, height: float,
                     maintain_aspect: bool = True) -> List[Dict]:
        """
        Redimensionne et positionne le path dans un rectangle.
        
        Args:
            x, y: Position du rectangle
            width, height: Dimensions du rectangle
            maintain_aspect: Garder le ratio d'aspect
        """
        if not points:
            return points
        
        xs = [p['x'] for p in points]
        ys = [p['y'] for p in points]
        
        path_width = max(xs) - min(xs)
        path_height = max(ys) - min(ys)
        
        if path_width == 0 or path_height == 0:
            return points
        
        if maintain_aspect:
            scale = min(width / path_width, height / path_height)
            scale_x = scale_y = scale
        else:
            scale_x = width / path_width
            scale_y = height / path_height
        
        # Scale depuis l'origine du path
        min_x, min_y = min(xs), min(ys)
        scaled = [PathConfigTemplate._preserve_metadata(
                      p,
                      (p['x'] - min_x) * scale_x,
                      (p['y'] - min_y) * scale_y
                  ) for p in points]
        
        # Centrer dans le rectangle
        xs_scaled = [p['x'] for p in scaled]
        ys_scaled = [p['y'] for p in scaled]
        offset_x = x + (width - (max(xs_scaled) - min(xs_scaled))) / 2
        offset_y = y + (height - (max(ys_scaled) - min(ys_scaled))) / 2
        
        return PathConfigTemplate.translate(scaled, offset_x, offset_y)
    
    def transform(self, transformation: str, **kwargs) -> List[Dict]:
        """
        Applique une transformation au path_config.
        
        Transformations disponibles:
            - 'translate': dx, dy
            - 'rotate': angle_degrees, center_x?, center_y?
            - 'flip_x': axis_x?
            - 'flip_y': axis_y?
            - 'skew': skew_x?, skew_y?
            - 'scale_non_uniform': scale_x, scale_y, center_x?, center_y?
            - 'matrix': a, b, c, d, e, f
            - 'wave': amplitude?, frequency?, axis?
            - 'polar_warp': strength?, center_x?, center_y?
            - 'fit_to_bounds': x, y, width, height, maintain_aspect?
        
        Exemples:
            points = template.transform('rotate', angle_degrees=45)
            points = template.transform('flip_x')
            points = template.transform('wave', amplitude=20, frequency=0.02)
            points = template.transform('fit_to_bounds', x=100, y=50, width=400, height=300)
        """
        transform_methods = {
            'translate': self.translate,
            'rotate': self.rotate,
            'flip_x': self.flip_x,
            'flip_y': self.flip_y,
            'skew': self.skew,
            'scale_non_uniform': self.scale_non_uniform,
            'matrix': self.matrix_transform,
            'wave': self.wave_distortion,
            'polar_warp': self.polar_warp,
            'fit_to_bounds': self.fit_to_bounds
        }
        
        if transformation not in transform_methods:
            available = ', '.join(transform_methods.keys())
            raise ValueError(
                f"Transformation '{transformation}' inconnue. "
                f"Disponibles: {available}"
            )
        
        method = transform_methods[transformation]
        return method(self.path_config, **kwargs)
    
    # ============================================================================
    # MÉTHODES PRINCIPALES
    # ============================================================================
    
    @classmethod
    def from_svg(cls, svg_path: str, base_width: float, base_height: float, 
                 sampling_rate: int = 10, simplify_epsilon: float = 2.0) -> 'PathConfigTemplate':
        """
        Crée un template depuis un fichier SVG.
        
        Args:
            svg_path: Chemin vers le SVG
            base_width: Largeur de référence
            base_height: Hauteur de référence
            sampling_rate: Distance entre points
            simplify_epsilon: Facteur de simplification
        """
        # Import local pour éviter les dépendances circulaires
        import sys
        import os
        
        # Ajouter le dossier du script d'extraction au path
        script_dir = Path(__file__).parent
        docs_dir = script_dir / 'docs'
        
        # Add both script dir and docs dir to path
        for dir_path in [str(script_dir), str(docs_dir)]:
            if dir_path not in sys.path:
                sys.path.insert(0, dir_path)
        
        try:
            from path_extractor import extract_path_points, extract_svg_colors
            
            print(f"📸 Création du template depuis {svg_path}")
            print(f"   Taille de référence: {base_width}x{base_height}")
            
            # Extraire les points
            points, closure_info = extract_path_points(
                svg_path, 
                sampling_rate=sampling_rate,
                simplify_epsilon=simplify_epsilon,
                auto_close=True
            )
            
            # Extraire les couleurs
            colors = extract_svg_colors(svg_path)
            
            # Créer les métadonnées
            metadata = {
                'original_file': str(svg_path),
                'colors': colors,
                'closure_info': closure_info,
                'is_closed': any(info.get('is_truly_closed', False) for info in closure_info) if closure_info else False,
                'sampling_rate': sampling_rate,
                'simplify_epsilon': simplify_epsilon
            }
            
            return cls(points, base_width, base_height, metadata)
            
        except ImportError as e:
            raise ImportError(
                "Le module path_extractor est requis. "
                "Assure-toi que path_extractor.py est dans le même dossier."
            ) from e
    
    @classmethod
    def from_existing_config(cls, config_path: str, base_width: float, base_height: float) -> 'PathConfigTemplate':
        """
        Crée un template depuis un path_config existant.
        
        Args:
            config_path: Chemin vers le fichier JSON
            base_width: Largeur de référence
            base_height: Hauteur de référence
        """
        with open(config_path, 'r') as f:
            data = json.load(f)
        
        path_config = data.get('path_config', [])
        metadata = data.get('metadata', {})
        
        return cls(path_config, base_width, base_height, metadata)
    
    def get_path_config(self, width: float, height: float,
                       scale_factor: Optional[float] = None,
                       maintain_aspect: bool = True,
                       center: bool = True,
                       position: Optional[Tuple[float, float]] = None,
                       reverse: bool = False) -> List[Dict]:
        """
        Retourne UNIQUEMENT le path_config (liste de points) scalé.
        Fonction simple et directe pour obtenir juste les points.
        
        Args:
            width: Largeur cible
            height: Hauteur cible
            scale_factor: Facteur de scale optionnel (ex: 0.5 = 50%)
            maintain_aspect: Garder le ratio d'aspect
            center: Centrer le path (ignoré si position est fournie)
            position: Position (x, y) optionnelle pour placer le path
            reverse: Inverser l'ordre des points (animation dans le sens inverse)
            
        Returns:
            List[Dict]: Liste des points [{x, y, pen_up?, path_id?, is_closed?}, ...]
            
        Exemples:
            # Points centrés automatiquement
            points = template.get_path_config(800, 450)
            
            # Points à une position spécifique
            points = template.get_path_config(800, 450, position=(100, 50))
            
            # Points inversés (animation en sens inverse)
            points = template.get_path_config(800, 450, reverse=True)
            
            # Points à 50% avec position personnalisée et inversés
            points = template.get_path_config(640, 640, scale_factor=0.5, position=(200, 100), reverse=True)
        """
        scaled = self.scale_to(width, height, maintain_aspect, center, scale_factor)
        points = scaled['path_config']
        
        # Inverser l'ordre des points si demandé
        if reverse:
            # When reversing, we need to handle segments properly to preserve pen_up and is_closed markers
            # on the correct points (segment endpoints)
            reversed_points = []
            segment_start = 0
            
            for i, point in enumerate(points):
                if point.get('pen_up', False):
                    # Found end of a segment - extract and reverse this segment
                    segment = points[segment_start:i+1]
                    
                    # Store the metadata from the last point
                    last_point_metadata = {
                        'pen_up': segment[-1].get('pen_up', False),
                        'is_closed': segment[-1].get('is_closed', False),
                        'path_id': segment[-1].get('path_id')
                    }
                    
                    # Reverse the segment
                    reversed_segment = segment[::-1]
                    
                    # Remove metadata from first point (was last before reversal)
                    reversed_segment[0] = {k: v for k, v in reversed_segment[0].items() 
                                          if k not in ['pen_up', 'is_closed']}
                    if 'path_id' in last_point_metadata and last_point_metadata['path_id'] is not None:
                        reversed_segment[0]['path_id'] = last_point_metadata['path_id']
                    
                    # Add metadata to the new last point
                    if last_point_metadata['pen_up']:
                        reversed_segment[-1]['pen_up'] = True
                    if last_point_metadata['is_closed']:
                        reversed_segment[-1]['is_closed'] = True
                    if 'path_id' in last_point_metadata and last_point_metadata['path_id'] is not None:
                        reversed_segment[-1]['path_id'] = last_point_metadata['path_id']
                    
                    reversed_points.extend(reversed_segment)
                    segment_start = i + 1
            
            # Handle any remaining points (segment without pen_up at the end)
            if segment_start < len(points):
                remaining = points[segment_start:]
                reversed_points.extend(remaining[::-1])
            
            points = reversed_points
        
        # Si une position est spécifiée, recalculer les coordonnées
        if position is not None:
            # Calculer les bounds actuels des points
            xs = [p['x'] for p in points]
            ys = [p['y'] for p in points]
            min_x, min_y = min(xs), min(ys)
            
            # Calculer l'offset pour placer à la position désirée
            offset_x = position[0] - min_x
            offset_y = position[1] - min_y
            
            # Appliquer l'offset à tous les points
            points = self.translate(points, offset_x, offset_y)
        
        return points
    
    def scale_to(self, width: float, height: float, 
                 maintain_aspect: bool = False,
                 center: bool = True,
                 scale_factor: Optional[float] = None) -> Dict:
        """
        Scale le path_config vers une nouvelle taille.
        
        Args:
            width: Nouvelle largeur cible
            height: Nouvelle hauteur cible
            maintain_aspect: Garder le ratio d'aspect
            center: Centrer le path dans les nouvelles dimensions
            scale_factor: Facteur de scale manuel (ex: 0.5 = 50% de la taille)
            
        Returns:
            Dict contenant le path_config scalé et les infos de transformation
        """
        # Calculer les ratios de scale
        if scale_factor is not None:
            # Utiliser le facteur de scale manuel
            scale_x = scale_y = scale_factor
        else:
            scale_x = width / self.base_width
            scale_y = height / self.base_height
        
        if maintain_aspect and scale_factor is None:
            # Utiliser le plus petit ratio pour garder tout visible
            scale = min(scale_x, scale_y)
            scale_x = scale_y = scale
        
        # Scale tous les points
        scaled_points = []
        for point in self.path_config:
            scaled_point = {
                'x': round(point['x'] * scale_x, 2),
                'y': round(point['y'] * scale_y, 2)
            }
            
            # Préserver les métadonnées du point
            if 'pen_up' in point:
                scaled_point['pen_up'] = point['pen_up']
            if 'path_id' in point:
                scaled_point['path_id'] = point['path_id']
            if 'is_closed' in point:
                scaled_point['is_closed'] = point['is_closed']
            
            scaled_points.append(scaled_point)
        
        # Centrer si demandé
        if center:
            # Calculer les nouvelles bounds
            xs = [p['x'] for p in scaled_points]
            ys = [p['y'] for p in scaled_points]
            
            scaled_width = max(xs) - min(xs)
            scaled_height = max(ys) - min(ys)
            
            # Calculer les offsets pour centrer
            offset_x = (width - scaled_width) / 2 - min(xs)
            offset_y = (height - scaled_height) / 2 - min(ys)
            
            # Appliquer les offsets
            for point in scaled_points:
                point['x'] = round(point['x'] + offset_x, 2)
                point['y'] = round(point['y'] + offset_y, 2)
        
        return {
            'path_config': scaled_points,
            'transformation': {
                'scale_x': scale_x,
                'scale_y': scale_y,
                'target_width': width,
                'target_height': height,
                'base_width': self.base_width,
                'base_height': self.base_height,
                'maintain_aspect': maintain_aspect,
                'centered': center
            },
            'metadata': self.metadata.copy()
        }
    
    def generate_layer_config(self, width: float, height: float, 
                             position: Optional[Tuple[float, float]] = None,
                             **layer_options) -> Dict:
        """
        Génère une configuration de layer complète pour les slides.
        
        Args:
            width: Largeur du layer
            height: Hauteur du layer
            position: Position (x, y) optionnelle
            **layer_options: Options supplémentaires (skip_rate, opacity, etc.)
        """
        scaled = self.scale_to(width, height, maintain_aspect=True, center=True)
        
        # Configuration par défaut
        layer_config = {
            "type": "shape",
            "z_index": 0,
            "mode": "draw",
            "width": width,
            "height": height,
            "opacity": 1,
            "skip_rate": 6,
            "reveal_radius": 1,
            "apply_final_fill": True,
            "reveal_mode": True,
            "is_closed": self.metadata.get('is_closed', True),
            "path_config": scaled['path_config']
        }
        
        # Ajouter la position si fournie
        if position:
            layer_config["position"] = {
                "x": position[0],
                "y": position[1]
            }
        
        # Ajouter les couleurs si disponibles
        colors = self.metadata.get('colors')
        if colors:
            if colors.get('fill'):
                layer_config["final_fill_color"] = colors['fill']
            
            layer_config["shape_config"] = {
                "color": colors.get('stroke', '#222222'),
                "width": width,
                "height": height
            }
        
        # Fusionner les options personnalisées
        layer_config.update(layer_options)
        
        return layer_config
    
    def save(self, output_path: str):
        """Sauvegarde le template dans un fichier JSON."""
        template_data = {
            '_template_version': '1.0',
            '_comment': 'Path config template - utilise scale_to() pour adapter à différentes tailles',
            'base_dimensions': {
                'width': self.base_width,
                'height': self.base_height
            },
            'bounds': self.bounds,
            'path_config': self.path_config,
            'metadata': self.metadata
        }
        
        with open(output_path, 'w') as f:
            json.dump(template_data, f, indent=2)
        
        print(f"✅ Template sauvegardé: {output_path}")
        print(f"   Points: {len(self.path_config)}")
        print(f"   Dimensions de base: {self.base_width}x{self.base_height}")
        print(f"   Bounds: {self.bounds['width']:.1f}x{self.bounds['height']:.1f}")
    
    @classmethod
    def load(cls, template_path: str) -> 'PathConfigTemplate':
        """Charge un template depuis un fichier JSON."""
        with open(template_path, 'r') as f:
            data = json.load(f)
        
        base_dims = data['base_dimensions']
        
        return cls(
            path_config=data['path_config'],
            base_width=base_dims['width'],
            base_height=base_dims['height'],
            metadata=data.get('metadata', {})
        )


# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def create_template_from_svg(svg_path: str, output_path: str, 
                            base_width: float, base_height: float,
                            sampling_rate: int = 10,
                            simplify_epsilon: float = 2.0):
    """
    Fonction helper pour créer rapidement un template depuis un SVG.
    
    Exemple:
        create_template_from_svg(
            'fin.svg', 
            'fin_template.json',
            base_width=640,
            base_height=640
        )
    """
    template = PathConfigTemplate.from_svg(
        svg_path, 
        base_width, 
        base_height,
        sampling_rate=sampling_rate,
        simplify_epsilon=simplify_epsilon
    )
    template.save(output_path)
    return template


def get_path_config_from_template(template_path: str, width: float, height: float,
                                  scale_factor: Optional[float] = None,
                                  maintain_aspect: bool = True,
                                  center: bool = True,
                                  position: Optional[Tuple[float, float]] = None,
                                  reverse: bool = False) -> List[Dict]:
    """
    Fonction helper simple qui retourne JUSTE le path_config.
    
    Args:
        template_path: Chemin vers le template JSON
        width: Largeur cible
        height: Hauteur cible
        scale_factor: Facteur de scale optionnel (ex: 0.5 = 50%)
        maintain_aspect: Garder le ratio d'aspect
        center: Centrer le path (ignoré si position fournie)
        position: Tuple (x, y) pour positionner le path
        reverse: Inverser l'ordre des points (animation en sens inverse)
        
    Returns:
        Liste des points du path_config
        
    Exemples:
        # Centré automatiquement
        points = get_path_config_from_template('fin_template.json', 800, 450)
        
        # À une position spécifique
        points = get_path_config_from_template('fin_template.json', 800, 450, position=(100, 50))
        
        # Animation inversée
        points = get_path_config_from_template('fin_template.json', 800, 450, reverse=True)
        
        # 50% de la taille, inversé, à une position donnée
        points = get_path_config_from_template('fin_template.json', 640, 640, 
                                               scale_factor=0.5, position=(200, 100), reverse=True)
    """
    template = PathConfigTemplate.load(template_path)
    return template.get_path_config(width, height, scale_factor, maintain_aspect, center, position, reverse)


def scale_template(template_path: str, width: float, height: float,
                  output_path: Optional[str] = None,
                  maintain_aspect: bool = True,
                  center: bool = True,
                  scale_factor: Optional[float] = None) -> Dict:
    """
    Fonction helper pour scale rapidement un template.
    
    Exemples:
        # Scale pour remplir 800x450
        scaled = scale_template('fin_template.json', 800, 450)
        
        # Scale à 50% de la taille du template (320x320 si base=640x640)
        scaled = scale_template('fin_template.json', 640, 640, scale_factor=0.5)
        
        # Scale à 75% dans un canvas 800x450
        scaled = scale_template('fin_template.json', 800, 450, scale_factor=0.75)
    """
    template = PathConfigTemplate.load(template_path)
    scaled_config = template.scale_to(width, height, maintain_aspect, center, scale_factor)
    
    if output_path:
        with open(output_path, 'w') as f:
            json.dump(scaled_config, f, indent=2)
        print(f"✅ Config scalé sauvegardé: {output_path}")
    
    return scaled_config


def transform_template(template_path: str, transformation: str, 
                      output_path: Optional[str] = None, 
                      width: Optional[float] = None,
                      height: Optional[float] = None,
                      scale_factor: Optional[float] = None,
                      position: Optional[Tuple[float, float]] = None,
                      reverse: bool = False,
                      **kwargs) -> List[Dict]:
    """
    Fonction helper pour appliquer une transformation à un template.
    Peut combiner avec scaling/positionnement/reverse.
    
    Exemples:
        # Rotation de 45°
        rotated = transform_template('fin_template.json', 'rotate', angle_degrees=45)
        
        # Flip horizontal avec positionnement
        flipped = transform_template('fin_template.json', 'flip_x', 
                                     width=800, height=450, position=(100, 50))
        
        # Déformation en vague + scale
        waved = transform_template('fin_template.json', 'wave', 
                                   amplitude=20, frequency=0.02,
                                   width=640, height=640, scale_factor=0.5)
    """
    template = PathConfigTemplate.load(template_path)
    
    # Étape 1: Appliquer la transformation géométrique
    transformed = template.transform(transformation, **kwargs)
    
    # Étape 2: Appliquer scale/position/reverse si demandé
    if width is not None and height is not None:
        # Créer un template temporaire avec les points transformés
        temp_template = PathConfigTemplate(
            transformed, 
            template.base_width, 
            template.base_height,
            template.metadata
        )
        # Appliquer get_path_config avec tous les paramètres
        transformed = temp_template.get_path_config(
            width, height, 
            scale_factor=scale_factor,
            position=position,
            reverse=reverse
        )
    elif reverse:
        # Juste inverser sans scale
        transformed = transformed[::-1]
    elif position is not None:
        # Juste positionner sans scale
        xs = [p['x'] for p in transformed]
        ys = [p['y'] for p in transformed]
        min_x, min_y = min(xs), min(ys)
        offset_x = position[0] - min_x
        offset_y = position[1] - min_y
        transformed = PathConfigTemplate.translate(transformed, offset_x, offset_y)
    
    if output_path:
        with open(output_path, 'w') as f:
            json.dump(transformed, f, indent=2)
        print(f"✅ Path transformé sauvegardé: {output_path}")
    
    return transformed


# ============================================================================
# EXEMPLE D'UTILISATION
# ============================================================================

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("""
╔══════════════════════════════════════════════════════════════╗
║          Path Config Template System v2.0                     ║
║          Avec transformations géométriques                    ║
╚══════════════════════════════════════════════════════════════╝

CRÉER UN TEMPLATE (une seule fois):
  python path_template.py create <svg_path> <output> <width> <height>
  
  <svg_path> peut être:
    - Un chemin de fichier local: fin.svg
    - Une URL (doit être entre guillemets): "http://example.com/shape.svg"
  
  Exemples:
    python path_template.py create fin.svg fin_template.json 640 640
    python path_template.py create "http://localhost:9000/shapes/fin.svg?token=xyz" fin_template.json 640 640

OBTENIR JUSTE LE PATH_CONFIG:
  python path_template.py get <template> <width> <height> [options]
  
  Exemples:
    # Centré automatiquement
    python path_template.py get fin_template.json 800 450
    
    # À une position spécifique (x=100, y=50)
    python path_template.py get fin_template.json 800 450 --position 100 50
    
    # Animation inversée (dessine dans l'autre sens)
    python path_template.py get fin_template.json 800 450 --reverse
    
    # 50% de la taille, inversé, à une position donnée
    python path_template.py get fin_template.json 640 640 --factor 0.5 --position 200 100 --reverse

SCALE UN TEMPLATE:
  python path_template.py scale <template> <width> <height> [output] [options]
  
  Exemples:
    # Scale pour remplir 800x450
    python path_template.py scale fin_template.json 800 450 fin_scaled.json
    
    # Scale à 50% de la taille du template
    python path_template.py scale fin_template.json 640 640 --factor 0.5

APPLIQUER UNE TRANSFORMATION:
  python path_template.py transform <template> <transformation> [output] [options]
  
  Transformations disponibles:
    - rotate: --angle <degrés> [--center_x <x> --center_y <y>]
    - flip_x: [--axis_x <x>]
    - flip_y: [--axis_y <y>]
    - skew: [--skew_x <degrés>] [--skew_y <degrés>]
    - scale_non_uniform: --scale_x <facteur> --scale_y <facteur>
    - wave: [--amplitude <n>] [--frequency <n>] [--axis x|y]
    - polar_warp: [--strength <n>]
    - fit_to_bounds: --x <x> --y <y> --width <w> --height <h>
  
  Options combinables:
    --width <w> --height <h>  Scale après transformation
    --factor <n>              Facteur de scale après transformation
    --position <x> <y>        Position après transformation
    --reverse                 Inverser l'ordre des points
  
  Exemples:
    # Rotation de 45°
    python path_template.py transform fin_template.json rotate --angle 45
    
    # Flip horizontal + positionnement
    python path_template.py transform fin_template.json flip_x --width 800 --height 450 --position 100 50
    
    # Rotation + scale à 50% + position
    python path_template.py transform fin_template.json rotate --angle 90 --width 640 --height 640 --factor 0.5 --position 200 100
    
    # Déformation en vague + scale + reverse
    python path_template.py transform fin_template.json wave --amplitude 20 --frequency 0.02 --width 800 --height 450 --reverse
    
    # Skew + position spécifique
    python path_template.py transform fin_template.json skew --skew_x 15 --position 300 200

GÉNÉRER UNE LAYER CONFIG COMPLÈTE:
  python path_template.py layer <template> <width> <height> [output]
  
  Exemple:
    python path_template.py layer fin_template.json 640 640 layer_config.json

Options globales:
  --sampling N          Distance entre points (défaut: 10)
  --simplify N          Facteur de simplification (défaut: 2.0)
  --factor N            Facteur de scale (ex: 0.5 = 50%, 1.5 = 150%)
  --position X Y        Position du path (coin supérieur gauche)
  --reverse             Inverser l'ordre des points
  --no-aspect          Ne pas maintenir le ratio d'aspect
  --no-center          Ne pas centrer le path
        """)
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "create":
        if len(sys.argv) < 6:
            print("❌ Usage: create <svg_path> <output> <width> <height>")
            sys.exit(1)
        
        svg_path = sys.argv[2]
        output_path = sys.argv[3]
        base_width = float(sys.argv[4])
        base_height = float(sys.argv[5])
        
        # Options
        sampling_rate = 10
        simplify_epsilon = 2.0
        
        i = 6
        while i < len(sys.argv):
            if sys.argv[i] == '--sampling' and i + 1 < len(sys.argv):
                sampling_rate = int(sys.argv[i + 1])
                i += 2
            elif sys.argv[i] == '--simplify' and i + 1 < len(sys.argv):
                simplify_epsilon = float(sys.argv[i + 1])
                i += 2
            else:
                i += 1
        
        create_template_from_svg(
            svg_path, output_path, base_width, base_height,
            sampling_rate, simplify_epsilon
        )
    
    elif command == "get":
        if len(sys.argv) < 5:
            print("❌ Usage: get <template> <width> <height> [options]")
            sys.exit(1)
        
        template_path = sys.argv[2]
        width = float(sys.argv[3])
        height = float(sys.argv[4])
        
        maintain_aspect = '--no-aspect' not in sys.argv
        center = '--no-center' not in sys.argv
        reverse = '--reverse' in sys.argv
        scale_factor = None
        position = None
        
        # Parser les options
        i = 5
        while i < len(sys.argv):
            if sys.argv[i] == '--factor' and i + 1 < len(sys.argv):
                scale_factor = float(sys.argv[i + 1])
                i += 2
            elif sys.argv[i] == '--position' and i + 2 < len(sys.argv):
                position = (float(sys.argv[i + 1]), float(sys.argv[i + 2]))
                i += 3
            else:
                i += 1
        
        path_config = get_path_config_from_template(
            template_path, width, height, scale_factor, maintain_aspect, center, position, reverse
        )
        
        # Afficher juste le path_config (pas de wrapper)
        print(json.dumps(path_config, indent=2))
    
    elif command == "scale":
        if len(sys.argv) < 5:
            print("❌ Usage: scale <template> <width> <height> [output] [options]")
            sys.exit(1)
        
        template_path = sys.argv[2]
        width = float(sys.argv[3])
        height = float(sys.argv[4])
        output_path = sys.argv[5] if len(sys.argv) > 5 and not sys.argv[5].startswith('--') else None
        
        maintain_aspect = '--no-aspect' not in sys.argv
        center = '--no-center' not in sys.argv
        scale_factor = None
        
        # Chercher le facteur de scale
        i = 5
        while i < len(sys.argv):
            if sys.argv[i] == '--factor' and i + 1 < len(sys.argv):
                scale_factor = float(sys.argv[i + 1])
                i += 2
            else:
                i += 1
        
        scaled = scale_template(
            template_path, width, height, output_path,
            maintain_aspect, center, scale_factor
        )
        
        print(f"\n📊 Transformation appliquée:")
        print(f"   Scale X: {scaled['transformation']['scale_x']:.3f}")
        print(f"   Scale Y: {scaled['transformation']['scale_y']:.3f}")
        print(f"   Points: {len(scaled['path_config'])}")
        
        if scale_factor:
            print(f"   Facteur manuel: {scale_factor} ({scale_factor*100:.0f}%)")
    
    elif command == "transform":
        if len(sys.argv) < 4:
            print("❌ Usage: transform <template> <transformation> [output] [options]")
            sys.exit(1)
        
        template_path = sys.argv[2]
        transformation = sys.argv[3]
        
        # Déterminer si l'argument suivant est un fichier de sortie ou une option
        output_path = None
        start_idx = 4
        if len(sys.argv) > 4 and not sys.argv[4].startswith('--'):
            output_path = sys.argv[4]
            start_idx = 5
        
        # Paramètres spéciaux pour scale/position/reverse
        width = None
        height = None
        scale_factor = None
        position = None
        reverse = False
        
        # Parser les options selon la transformation
        kwargs = {}
        i = start_idx
        while i < len(sys.argv):
            arg = sys.argv[i]
            
            if arg == '--reverse':
                reverse = True
                i += 1
            elif arg == '--width' and i + 1 < len(sys.argv):
                width = float(sys.argv[i + 1])
                i += 2
            elif arg == '--height' and i + 1 < len(sys.argv):
                height = float(sys.argv[i + 1])
                i += 2
            elif arg == '--factor' and i + 1 < len(sys.argv):
                scale_factor = float(sys.argv[i + 1])
                i += 2
            elif arg == '--position' and i + 2 < len(sys.argv):
                position = (float(sys.argv[i + 1]), float(sys.argv[i + 2]))
                i += 3
            elif arg.startswith('--'):
                param_name = arg[2:]
                
                # Paramètres qui nécessitent une valeur
                if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith('--'):
                    value = sys.argv[i + 1]
                    
                    # Convertir en nombre si possible
                    try:
                        if '.' in value:
                            kwargs[param_name] = float(value)
                        else:
                            kwargs[param_name] = int(value)
                    except ValueError:
                        kwargs[param_name] = value
                    
                    i += 2
                else:
                    # Paramètre booléen
                    kwargs[param_name] = True
                    i += 1
            else:
                i += 1
        
        # Valider les paramètres selon la transformation
        if transformation == 'rotate' and 'angle_degrees' not in kwargs and 'angle' in kwargs:
            kwargs['angle_degrees'] = kwargs.pop('angle')
        
        # Retirer les paramètres de scale/position/reverse de kwargs s'ils y sont
        for key in ['width', 'height', 'factor', 'position', 'reverse']:
            kwargs.pop(key, None)
        
        try:
            transformed = transform_template(
                template_path, transformation, output_path,
                width=width, height=height, scale_factor=scale_factor,
                position=position, reverse=reverse,
                **kwargs
            )
            
            if not output_path:
                print(json.dumps(transformed, indent=2))
            
            print(f"\n✨ Transformation '{transformation}' appliquée", file=sys.stderr)
            print(f"   Points: {len(transformed)}", file=sys.stderr)
            if kwargs:
                print(f"   Paramètres transformation: {kwargs}", file=sys.stderr)
            if width or height or scale_factor or position or reverse:
                extras = []
                if width and height:
                    extras.append(f"scale: {width}x{height}")
                if scale_factor:
                    extras.append(f"factor: {scale_factor}")
                if position:
                    extras.append(f"position: {position}")
                if reverse:
                    extras.append("reverse")
                print(f"   Paramètres supplémentaires: {', '.join(extras)}", file=sys.stderr)
        
        except ValueError as e:
            print(f"❌ Erreur: {e}")
            sys.exit(1)
        except TypeError as e:
            print(f"❌ Paramètres manquants ou invalides pour '{transformation}'")
            print(f"   Erreur: {e}")
            sys.exit(1)
    
    elif command == "layer":
        if len(sys.argv) < 5:
            print("❌ Usage: layer <template> <width> <height> [output]")
            sys.exit(1)
        
        template_path = sys.argv[2]
        width = float(sys.argv[3])
        height = float(sys.argv[4])
        output_path = sys.argv[5] if len(sys.argv) > 5 else None
        
        template = PathConfigTemplate.load(template_path)
        layer_config = template.generate_layer_config(width, height)
        
        if output_path:
            with open(output_path, 'w') as f:
                json.dump(layer_config, f, indent=2)
            print(f"✅ Layer config sauvegardé: {output_path}")
        else:
            print(json.dumps(layer_config, indent=2))
    
    else:
        print(f"❌ Commande inconnue: {command}")
        print("Commandes disponibles: create, get, scale, transform, layer")
        sys.exit(1)
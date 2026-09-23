"""
MandalaMuse Sacred Geometry Engine v3.0
========================================
Precision Geometric Architect - Mathematical Construct Generator

Core Constraints:
- Universal Constant: All radial relationships governed by φ (1.618...)
- Symmetry Protocol: Polar Coordinate System with n-fold rotations
- Intersection Integrity: All lines snap to calculated vertices
- Path Minimalism: Closed vector paths with Boolean operations
- Stroke Hierarchy: 3:1 ratio primary/secondary for high-contrast legibility

v3.0 Enforcement Rules:
- Numerical Hierarchy: n-fold symmetry dictates ALL internal subdivisions
- Vertex Snapping: Internal patterns snap centers to containing shape vertices
- Contrast Preservation: Minimum 3:1 contrast ratio for geometry skeleton
- Glyph Library: Defined alchemical symbols, not generative noise
"""

import math
import svgwrite
from typing import List, Tuple, Optional, Dict, Set, Any
from dataclasses import dataclass, field
from enum import Enum
import io
import base64
import cairosvg  # For PNG rasterization

# ============== MATHEMATICAL CONSTANTS ==============
PHI = (1 + math.sqrt(5)) / 2  # Golden Ratio ≈ 1.618033988749895
PHI_SQ = PHI * PHI  # φ² ≈ 2.618033988749895
PHI_INV = 1 / PHI  # 1/φ ≈ 0.618033988749895
PHI_INV_SQ = PHI_INV * PHI_INV  # 1/φ² ≈ 0.381966011250105
TAU = 2 * math.pi  # Full circle in radians
VERTEX_SNAP_TOLERANCE = 0.0001  # Snap tolerance for vertex alignment

# ============== STROKE HIERARCHY SYSTEM (v3.3) ==============
# 
# Mathematical Stroke Weight Rules for High-Contrast Sigils
# Based on φ (Golden Ratio) for harmonic visual hierarchy
#
# Weight Formula:
#   Wp (Primary)   = 2.5% of canvas width
#   Ws (Secondary) = Wp / φ     ≈ 1.55% of canvas
#   Wg (Grid)      = Wp / φ²    ≈ 0.95% of canvas
#
# Usage:
#   Primary (Wp)   : Outermost boundary, duality symbols, main silhouette
#   Secondary (Ws) : Nested geometry, internal circles, petals, stars
#   Scaffolding (Wg): Construction lines, axis markers, ghost geometry

# ============== OUTPUT PROFILE SYSTEM ==============
# Sigil Mode: Bold hierarchical strokes for logo/brand impact
# Blueprint Mode: Hairline technical strokes for mathematical clarity

class OutputProfile:
    """
    Output profile switcher for Sigil vs Blueprint rendering.
    
    SIGIL MODE (Logo/Icon) - PATH DELETION PROTOCOL:
    - Solid filled shapes (not wireframes)
    - High contrast (2-3 colors max)
    - Central anchor for visual hierarchy
    - Simplified geometry (pass squint test)
    - Goal: Instant legibility at any scale (billboard to favicon)
    
    BLUEPRINT MODE (Technical Draft):
    - Uniform hairline strokes (1px)
    - Multi-colored layers for differentiation
    - All scaffolding visible
    - Full geometric complexity
    - Goal: Scientific clarity and mathematical proof
    
    KEY DIFFERENCE:
    - Blueprint = ALL paths visible as strokes
    - Sigil = Filled regions with minimal boundary strokes
    """
    
    SIGIL = "sigil"
    BLUEPRINT = "blueprint"
    
    # Blueprint layer colors (for technical clarity)
    BLUEPRINT_COLORS = {
        'primary': '#1a1a2e',       # Dark blue-gray for main elements
        'secondary': '#4169e1',     # Royal blue for arcs/curves
        'axis': '#dc143c',          # Crimson for axis markers
        'construction': '#808080',   # Gray for construction lines
        'scaffolding': '#a9a9a9',   # Light gray for scaffolding
        'guide': '#2e8b57',         # Sea green for guides
        'boundary': '#000000',      # Black for boundaries
        'eye': '#ff6b6b',           # Coral red for duality eyes
        'radial_array': '#9370db',  # Medium purple for radial array elements
    }
    
    # Sigil simplification settings
    SIGIL_SETTINGS = {
        'max_rings': 2,              # Maximum rings for Flower of Life (vs 3+ in blueprint)
        'max_secondary_elements': 6,  # Max secondary circles (reduce visual noise)
        'use_fills': True,            # Use solid fills instead of just strokes
        'hide_construction': True,    # Hide all construction lines
        'center_anchor': True,        # Add prominent central anchor shape
    }
    
    @classmethod
    def get_profile(cls, profile_type: str, canvas_size: int = 1024) -> Dict[str, Any]:
        """Get stroke parameters for the specified output profile."""
        if profile_type == cls.BLUEPRINT:
            return {
                'primary_width': 1.0,      # Hairline
                'secondary_width': 1.0,    # Hairline
                'scaffolding_width': 0.5,  # Ultra-fine
                'show_scaffolding': True,
                'opacity': 0.9,
                'use_layer_colors': True,
                'colors': cls.BLUEPRINT_COLORS,
                'enforce_radial_array': True,      # Blueprint constraint
                'enforce_vertex_lines': True,       # Blueprint constraint
                'use_fills': False,                 # Blueprint = strokes only
                'simplify': False,                  # Blueprint = full complexity
            }
        else:  # SIGIL mode (default)
            # Use φ-based hierarchical weights
            wp = max(canvas_size * 0.025, 2.0)  # Primary: 2.5% of canvas
            ws = max(wp * PHI_INV, 1.0)          # Secondary: Wp / φ
            wg = max(wp * PHI_INV_SQ, 0.5)       # Scaffolding: Wp / φ²
            return {
                'primary_width': wp,
                'secondary_width': ws,
                'scaffolding_width': wg,
                'show_scaffolding': False,
                'opacity': 1.0,
                'use_layer_colors': False,
                'colors': None,  # Use tradition-based colors
                'enforce_radial_array': False,
                'enforce_vertex_lines': False,
                'use_fills': True,                  # Sigil = solid fills
                'simplify': True,                   # Sigil = reduced complexity
                **cls.SIGIL_SETTINGS,               # Include sigil-specific settings
            }
    
    @classmethod
    def get_layer_color(cls, layer_type: str) -> str:
        """Get color for a specific layer type in blueprint mode."""
        return cls.BLUEPRINT_COLORS.get(layer_type, cls.BLUEPRINT_COLORS['secondary'])


class RadialArray:
    """
    Radial Array generator for Blueprint mode compliance.
    
    BLUEPRINT CONSTRAINT: All secondary circles and "eyes" must be 
    instantiated through a Radial Array at n points (where n is the 
    symmetry order), rather than manual placement.
    
    This ensures mathematical precision and reproducibility.
    """
    
    def __init__(self, center: 'Point', n_fold: int):
        self.center = center
        self.n_fold = n_fold
        self.angle_step = TAU / n_fold
    
    def generate_points(self, radius: float, start_angle: float = 0) -> List['Point']:
        """
        Generate n_fold points in a radial array at given radius.
        
        Args:
            radius: Distance from center
            start_angle: Starting angle in radians (default 0 = right/east)
            
        Returns:
            List of n_fold Points arranged in radial symmetry
        """
        points = []
        for i in range(self.n_fold):
            angle = start_angle + i * self.angle_step
            x = self.center.x + radius * math.cos(angle)
            y = self.center.y + radius * math.sin(angle)
            points.append(Point(x, y))
        return points
    
    def generate_circles(self, distance: float, circle_radius: float, 
                        start_angle: float = 0) -> List[Tuple['Point', float]]:
        """
        Generate n_fold circles in a radial array.
        
        Args:
            distance: Distance of circle centers from main center
            circle_radius: Radius of each circle
            start_angle: Starting angle in radians
            
        Returns:
            List of (center, radius) tuples
        """
        centers = self.generate_points(distance, start_angle)
        return [(c, circle_radius) for c in centers]
    
    def generate_eyes(self, distance: float, eye_radius: float,
                     offset_angle: float = 0) -> List[Tuple['Point', float]]:
        """
        Generate "eyes" (duality circles) using radial array.
        
        For yin-yang style duality, use n_fold=2 with appropriate offset.
        
        Args:
            distance: Distance from center to eye centers
            eye_radius: Radius of each eye circle
            offset_angle: Angular offset from 0° (default 0 = top/bottom for n=2)
            
        Returns:
            List of (center, radius) tuples for eye circles
        """
        # For eyes, typically use 2-fold symmetry (top/bottom or left/right)
        eye_points = []
        for i in range(self.n_fold):
            angle = offset_angle + i * self.angle_step
            x = self.center.x + distance * math.cos(angle)
            y = self.center.y + distance * math.sin(angle)
            eye_points.append((Point(x, y), eye_radius))
        return eye_points
    
    def generate_vertex_constrained_lines(self, inner_radius: float, 
                                          outer_radius: float,
                                          start_angle: float = 0) -> List[Tuple['Point', 'Point']]:
        """
        Generate construction lines that originate and terminate at defined vertices.
        
        BLUEPRINT CONSTRAINT: All construction lines must connect vertex to vertex.
        
        Args:
            inner_radius: Radius of inner vertex ring
            outer_radius: Radius of outer vertex ring
            start_angle: Starting angle
            
        Returns:
            List of (start_point, end_point) tuples
        """
        inner_vertices = self.generate_points(inner_radius, start_angle)
        outer_vertices = self.generate_points(outer_radius, start_angle)
        
        # Connect each inner vertex to corresponding outer vertex
        lines = []
        for inner, outer in zip(inner_vertices, outer_vertices):
            lines.append((inner, outer))
        
        return lines
    
    def generate_star_lines(self, radius: float, skip: int = 2,
                           start_angle: float = 0) -> List[Tuple['Point', 'Point']]:
        """
        Generate star pattern lines connecting vertices with a skip factor.
        
        Args:
            radius: Radius of the vertex ring
            skip: Number of vertices to skip (2 = pentagram style, etc.)
            start_angle: Starting angle
            
        Returns:
            List of (start_point, end_point) tuples forming a star
        """
        vertices = self.generate_points(radius, start_angle)
        lines = []
        
        for i in range(self.n_fold):
            start = vertices[i]
            end = vertices[(i + skip) % self.n_fold]
            lines.append((start, end))
        
        return lines


class PolarGeometry:
    """
    POLAR GEOMETRY UTILITIES
    
    Enforces true radial symmetry using polar coordinates (r, θ) instead of
    Cartesian XY mirroring. This is CRITICAL for 6-fold Hermetic blueprints.
    
    Key Principle: In Sacred Geometry, n-fold symmetry means EVERY element 
    must exist in multiples of n, placed at exact θ = 360°/n intervals.
    
    RULES:
    1. Polar Array Override: Disable XY mirroring. All secondary shapes use polar placement.
    2. Intersection Ray: Lines extend to boundary intersections, not arbitrary lengths.
    """
    
    def __init__(self, center: 'Point', n_fold: int, boundary_radius: float):
        self.center = center
        self.n_fold = n_fold
        self.angle_step = TAU / n_fold  # e.g., 60° for 6-fold
        self.boundary_radius = boundary_radius
    
    @staticmethod
    def ray_circle_intersection(ray_origin: 'Point', ray_direction: Tuple[float, float],
                                 circle_center: 'Point', circle_radius: float) -> List['Point']:
        """
        THE INTERSECTION RAY RULE:
        Calculate exact (x, y) where a ray intersects a circle.
        
        Treat construction lines as infinite rays. Find intersection with boundary.
        
        Args:
            ray_origin: Starting point of the ray
            ray_direction: Normalized direction vector (dx, dy)
            circle_center: Center of the bounding circle
            circle_radius: Radius of the bounding circle
            
        Returns:
            List of intersection Points (0, 1, or 2 points)
        """
        # Ray: P(t) = origin + t * direction
        # Circle: |P - center|² = radius²
        # Substitute and solve quadratic: at² + bt + c = 0
        
        dx, dy = ray_direction
        ox, oy = ray_origin.x - circle_center.x, ray_origin.y - circle_center.y
        
        a = dx * dx + dy * dy
        b = 2 * (ox * dx + oy * dy)
        c = ox * ox + oy * oy - circle_radius * circle_radius
        
        discriminant = b * b - 4 * a * c
        
        if discriminant < 0:
            return []  # No intersection
        
        sqrt_disc = math.sqrt(discriminant)
        t1 = (-b - sqrt_disc) / (2 * a)
        t2 = (-b + sqrt_disc) / (2 * a)
        
        intersections = []
        for t in [t1, t2]:
            if t >= 0:  # Only forward intersections (ray, not line)
                x = ray_origin.x + t * dx
                y = ray_origin.y + t * dy
                intersections.append(Point(x, y))
        
        return intersections
    
    @staticmethod
    def line_circle_intersection(p1: 'Point', p2: 'Point',
                                  circle_center: 'Point', circle_radius: float) -> List['Point']:
        """
        Calculate intersection points between a line segment and a circle.
        
        Args:
            p1, p2: Line segment endpoints
            circle_center: Circle center
            circle_radius: Circle radius
            
        Returns:
            List of intersection Points on the segment
        """
        dx = p2.x - p1.x
        dy = p2.y - p1.y
        length = math.sqrt(dx * dx + dy * dy)
        
        if length < 1e-10:
            return []
        
        # Normalize direction
        dx_norm, dy_norm = dx / length, dy / length
        
        # Get ray intersections
        intersections = PolarGeometry.ray_circle_intersection(
            p1, (dx_norm, dy_norm), circle_center, circle_radius
        )
        
        # Filter to only points on the segment
        segment_intersections = []
        for pt in intersections:
            # Check if point is within segment bounds
            t = ((pt.x - p1.x) * dx + (pt.y - p1.y) * dy) / (length * length)
            if 0 <= t <= 1:
                segment_intersections.append(pt)
        
        return segment_intersections
    
    def extend_line_to_boundary(self, p1: 'Point', p2: 'Point') -> Tuple['Point', 'Point']:
        """
        INTERSECTION RAY RULE IMPLEMENTATION:
        Extend a line segment so both endpoints lie exactly on the boundary circle.
        
        Instead of using arbitrary lengths, treat the line as an infinite ray
        and find its intersections with the outermost bounding circle.
        
        Args:
            p1, p2: Original line endpoints
            
        Returns:
            Tuple of (new_p1, new_p2) lying on the boundary
        """
        dx = p2.x - p1.x
        dy = p2.y - p1.y
        length = math.sqrt(dx * dx + dy * dy)
        
        if length < 1e-10:
            return p1, p2
        
        # Normalize direction
        dx_norm, dy_norm = dx / length, dy / length
        
        # Find intersections in both directions
        forward_intersections = self.ray_circle_intersection(
            p1, (dx_norm, dy_norm), self.center, self.boundary_radius
        )
        backward_intersections = self.ray_circle_intersection(
            p1, (-dx_norm, -dy_norm), self.center, self.boundary_radius
        )
        
        # Get the farthest forward and backward points
        new_p1 = p1
        new_p2 = p2
        
        if backward_intersections:
            new_p1 = backward_intersections[-1]  # Farthest backward
        if forward_intersections:
            new_p2 = forward_intersections[-1]   # Farthest forward
        
        return new_p1, new_p2
    
    def generate_polar_array(self, template_point: 'Point', start_angle_offset: float = 0) -> List['Point']:
        """
        THE POLAR ARRAY OVERRIDE:
        Generate n_fold copies of a point using pure polar coordinates.
        
        RULE: Disable XY mirroring. All secondary shapes calculated using (r, θ).
        Once initial shape is drawn at radius r and angle θ, loop instantiation
        at θ + 60°, θ + 120°, etc. for 6-fold symmetry.
        
        Args:
            template_point: The original point to be arrayed
            start_angle_offset: Additional angular offset for the array
            
        Returns:
            List of n_fold points arranged in true radial symmetry
        """
        # Convert template point to polar coordinates
        rel_x = template_point.x - self.center.x
        rel_y = template_point.y - self.center.y
        r = math.sqrt(rel_x * rel_x + rel_y * rel_y)
        theta = math.atan2(rel_y, rel_x)
        
        # Generate n_fold copies at angular intervals
        points = []
        for i in range(self.n_fold):
            new_theta = theta + start_angle_offset + i * self.angle_step
            x = self.center.x + r * math.cos(new_theta)
            y = self.center.y + r * math.sin(new_theta)
            points.append(Point(x, y))
        
        return points
    
    def generate_polar_circles(self, distance: float, circle_radius: float,
                               start_angle: float = 0) -> List[Tuple['Point', float]]:
        """
        Generate n_fold circles using true polar placement.
        
        For 6-fold symmetry, this produces exactly 6 circles at 60° intervals.
        NOT 4 circles from bilateral mirroring.
        
        Args:
            distance: Distance from center to circle centers
            circle_radius: Radius of each circle
            start_angle: Starting angle in radians
            
        Returns:
            List of (center, radius) tuples for exactly n_fold circles
        """
        circles = []
        for i in range(self.n_fold):
            angle = start_angle + i * self.angle_step
            x = self.center.x + distance * math.cos(angle)
            y = self.center.y + distance * math.sin(angle)
            circles.append((Point(x, y), circle_radius))
        
        return circles
    
    def generate_polar_lines_to_boundary(self, inner_radius: float, 
                                         start_angle: float = 0) -> List[Tuple['Point', 'Point']]:
        """
        Generate radial lines that extend from inner_radius to the boundary.
        
        INTERSECTION RAY RULE: Lines terminate exactly on the bounding circle,
        not at arbitrary coordinates.
        
        Args:
            inner_radius: Starting radius for lines
            start_angle: Starting angle
            
        Returns:
            List of (inner_point, boundary_point) tuples
        """
        lines = []
        for i in range(self.n_fold):
            angle = start_angle + i * self.angle_step
            
            # Inner point
            inner_x = self.center.x + inner_radius * math.cos(angle)
            inner_y = self.center.y + inner_radius * math.sin(angle)
            inner_pt = Point(inner_x, inner_y)
            
            # Outer point - exactly on boundary
            outer_x = self.center.x + self.boundary_radius * math.cos(angle)
            outer_y = self.center.y + self.boundary_radius * math.sin(angle)
            outer_pt = Point(outer_x, outer_y)
            
            lines.append((inner_pt, outer_pt))
        
        return lines


class StrokeHierarchy:
    """
    Professional stroke weight system for high-contrast sigil output.
    
    The hierarchy ensures:
    1. Primary meaning stands out (main symbol)
    2. Sacred geometry scaffolding supports but doesn't overwhelm
    3. Construction lines remain visible but subtle
    """
    
    # Weight percentages relative to canvas size
    PRIMARY_PERCENT = 0.025      # 2.5% of canvas width
    SECONDARY_FACTOR = PHI_INV   # Wp / φ
    GRID_FACTOR = PHI_INV_SQ     # Wp / φ²
    
    # Minimum weights to ensure visibility
    MIN_PRIMARY = 2.0
    MIN_SECONDARY = 1.0
    MIN_GRID = 0.5
    
    def __init__(self, canvas_size: int = 1024):
        self.canvas_size = canvas_size
        self._calculate_weights()
    
    def _calculate_weights(self):
        """Calculate weights based on canvas size."""
        # Primary weight: 2.5% of canvas
        self.primary = max(
            self.canvas_size * self.PRIMARY_PERCENT,
            self.MIN_PRIMARY
        )
        
        # Secondary: Wp / φ
        self.secondary = max(
            self.primary * self.SECONDARY_FACTOR,
            self.MIN_SECONDARY
        )
        
        # Grid/Scaffolding: Wp / φ²
        self.grid = max(
            self.primary * self.GRID_FACTOR,
            self.MIN_GRID
        )
    
    def get_weight(self, path_type: str) -> float:
        """
        Get stroke weight for a given path type.
        
        Path Types:
            'boundary'    → Primary (outer silhouette)
            'duality'     → Primary (yin-yang, libra, central sigils)
            'spiral_arc'  → Primary (main spiral curves)
            'nested'      → Secondary (internal geometry, petals)
            'construction'→ Grid (scaffolding, guidelines)
            'axis'        → Grid (axis markers)
        """
        weight_map = {
            'boundary': self.primary,
            'duality': self.primary,
            'spiral_arc': self.primary,
            'primary': self.primary,
            
            'nested': self.secondary,
            'petal': self.secondary,
            'internal': self.secondary,
            'secondary': self.secondary,
            
            'construction': self.grid,
            'axis': self.grid,
            'guide': self.grid,
            'scaffolding': self.grid,
            'grid': self.grid,
        }
        return weight_map.get(path_type, self.secondary)
    
    @property
    def weights_dict(self) -> Dict[str, float]:
        """Return all weights as a dictionary."""
        return {
            'primary': self.primary,
            'secondary': self.secondary,
            'grid': self.grid,
        }


class StrokeStyle:
    """
    Stroke styling for different aesthetic traditions.
    
    Hermetic/Organic: round caps and joins for flowing feel
    Minimalist/Modern: miter/butt for sharp precision
    """
    
    HERMETIC = {
        'linecap': 'round',
        'linejoin': 'round',
    }
    
    MINIMALIST = {
        'linecap': 'butt',
        'linejoin': 'miter',
    }
    
    ART_NOUVEAU = {
        'linecap': 'round',
        'linejoin': 'round',
    }
    
    @classmethod
    def get_style(cls, tradition: str) -> Dict[str, str]:
        """Get stroke style for a tradition."""
        style_map = {
            'hermetic': cls.HERMETIC,
            'vedic': cls.HERMETIC,
            'minimalist': cls.MINIMALIST,
            'art_nouveau': cls.ART_NOUVEAU,
            'cosmic': cls.HERMETIC,
        }
        return style_map.get(tradition, cls.HERMETIC)


class LogoPolish:
    """
    Final pass processor for professional SVG output.
    
    The Logo Polish pass ensures:
    1. High contrast strokes (pure black/navy on light backgrounds)
    2. Proper cap and join styles based on tradition
    3. Clean intersections (conceptual - full boolean union requires external tools)
    """
    
    # High contrast colors
    CONTRAST_DARK = {
        'pure_black': '#000000',
        'deep_navy': '#0a192f',
        'rich_black': '#0d0d0d',
    }
    
    CONTRAST_LIGHT = {
        'pure_white': '#ffffff',
        'warm_white': '#fefefe',
        'parchment': '#f5f0e6',
    }
    
    @classmethod
    def apply_contrast_colors(cls, colors: Dict, tradition: str) -> Dict:
        """
        Apply high-contrast color rules based on tradition.
        
        For maximum readability:
        - Light backgrounds get pure black strokes
        - Dark backgrounds get pure white/gold strokes
        """
        is_dark_bg = cls._is_dark_background(colors.get('background', '#ffffff'))
        
        if is_dark_bg:
            # Dark backgrounds: keep accent colors (gold, cyan, etc.)
            return colors
        else:
            # Light backgrounds: force high-contrast strokes
            return {
                **colors,
                'primary': cls.CONTRAST_DARK['pure_black'],
                'secondary': cls.CONTRAST_DARK['deep_navy'],
            }
    
    @staticmethod
    def _is_dark_background(hex_color: str) -> bool:
        """Check if background is dark based on luminance."""
        hex_color = hex_color.lstrip('#')
        if len(hex_color) != 6:
            return False
        r, g, b = int(hex_color[:2], 16), int(hex_color[2:4], 16), int(hex_color[4:], 16)
        # Relative luminance formula
        luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
        return luminance < 0.5


# Legacy constants for backward compatibility
# BOOLEAN FINALIZATION: Final "inked" paths are 3x the "pencil" construction lines
STROKE_PRIMARY = 3.0      # Final symbol strokes (THE SIGIL)
STROKE_SECONDARY = 1.0    # Construction lines (pencil/scaffold)
STROKE_TERTIARY = 0.5     # Ghost/guide lines

# Minimum contrast ratio (WCAG-inspired for geometry visibility)
MIN_CONTRAST_RATIO = 3.0

# COORDINATE SNAPPING: Zero tolerance for tangency failures
# A 1-pixel gap is a geometric failure
SNAP_TOLERANCE = 0.0001  # Extremely tight snapping
TANGENCY_TOLERANCE = 0.001  # For curve-to-vertex alignment


# ============== COMPOSITIONAL FRAME SYSTEM ==============

class CompositionalFrame:
    """
    Ensures all sigils are centered, self-contained objects.
    
    THE COMPOSITIONAL FRAME RULE:
    - All designs must have a clear center at (0,0) relative to canvas
    - No element should extend beyond the defined frame boundary
    - The sigil must be a self-contained object, not a "cropped corner"
    
    Frame Boundaries:
    - Inner safe zone: 85% of canvas (main artwork)
    - Outer bleed zone: 95% of canvas (boundary elements)
    - Absolute limit: 100% of canvas (nothing beyond)
    """
    
    def __init__(self, canvas_size: int, center: 'Point', max_stroke_width: float = 25.6):
        self.canvas_size = canvas_size
        self.center = center
        
        # STROKE CLIPPING FIX:
        # Account for stroke width expanding outward from path
        # The stroke expands by stroke_width/2 on each side
        stroke_margin = max_stroke_width / 2
        
        # Frame boundaries as radii from center (with stroke margin)
        self.inner_radius = canvas_size * 0.35  # Main artwork area
        self.safe_radius = canvas_size * 0.425 - stroke_margin  # Safe zone (85%) minus stroke
        self.bleed_radius = canvas_size * 0.475 - stroke_margin  # Bleed zone (95%) minus stroke
        self.max_radius = canvas_size * 0.5 - stroke_margin     # Absolute limit minus stroke
        
        # Store stroke margin for reference
        self.stroke_margin = stroke_margin
    
    def is_within_frame(self, point: 'Point') -> bool:
        """Check if a point is within the compositional frame."""
        dist = point.distance_to(self.center)
        return dist <= self.bleed_radius
    
    def is_circle_within_frame(self, circle_center: 'Point', circle_radius: float) -> bool:
        """
        BOUNDING BOX REGRESSION FIX:
        Check if a circle (including its full extent) stays within the frame.
        
        The canvas must scale based on the FURTHEST REACHING ARC, not just
        the circle's anchor point.
        
        Logic: Max_X = circle_center_x + circle_radius must be <= boundary
        """
        dist_to_center = circle_center.distance_to(self.center)
        # The outermost point of the circle is center + radius away from canvas center
        furthest_extent = dist_to_center + circle_radius
        return furthest_extent <= self.bleed_radius
    
    def scale_circle_to_fit(self, circle_center: 'Point', circle_radius: float) -> float:
        """
        Scale a circle's radius to ensure it fits within the frame.
        
        Returns a new radius that ensures the circle's outermost arc
        doesn't exceed the boundary.
        """
        dist_to_center = circle_center.distance_to(self.center)
        max_allowed_radius = self.bleed_radius - dist_to_center
        return min(circle_radius, max(0, max_allowed_radius))
    
    def clamp_to_frame(self, point: 'Point') -> 'Point':
        """Clamp a point to stay within the frame boundary."""
        dist = point.distance_to(self.center)
        if dist <= self.bleed_radius:
            return point
        
        # Scale back to boundary
        angle = self.center.angle_to(point)
        return Point(
            self.center.x + self.bleed_radius * math.cos(angle),
            self.center.y + self.bleed_radius * math.sin(angle)
        )
    
    def get_centered_radius(self, proportion: float) -> float:
        """Get a radius that maintains centered composition."""
        return self.inner_radius * proportion
    
    def validate_composition(self, elements: List['Point']) -> bool:
        """Validate that all elements create a centered composition."""
        if not elements:
            return True
        
        # Calculate centroid of all elements
        sum_x = sum(p.x for p in elements)
        sum_y = sum(p.y for p in elements)
        centroid = Point(sum_x / len(elements), sum_y / len(elements))
        
        # Centroid should be very close to center
        drift = centroid.distance_to(self.center)
        return drift < SNAP_TOLERANCE * 1000  # Allow minimal drift


class CoordinateSnapper:
    """
    Forces exact coordinate alignment for perfect tangency.
    
    THE TANGENCY RULE:
    In sacred geometry, if a curve is supposed to be tangent to a line,
    a 1-pixel gap is considered a geometric FAILURE.
    
    This class ensures:
    - Curves anchor exactly at calculated intersection points
    - No "aiming" - only exact mathematical placement
    - All coordinates snap to calculated vertices
    """
    
    def __init__(self, tolerance: float = SNAP_TOLERANCE):
        self.tolerance = tolerance
        self.anchor_points: Dict[Tuple[float, float], 'Point'] = {}
    
    def register_anchor(self, point: 'Point') -> 'Point':
        """Register an anchor point for exact alignment."""
        key = (round(point.x, 4), round(point.y, 4))
        
        # Check if we already have a very close point
        for existing_key, existing_point in self.anchor_points.items():
            if (abs(existing_key[0] - key[0]) < self.tolerance and 
                abs(existing_key[1] - key[1]) < self.tolerance):
                return existing_point  # Return existing to ensure exact match
        
        self.anchor_points[key] = point
        return point
    
    def snap_to_anchor(self, point: 'Point') -> 'Point':
        """Snap a point to the nearest registered anchor."""
        key = (round(point.x, 4), round(point.y, 4))
        
        for existing_key, existing_point in self.anchor_points.items():
            if (abs(existing_key[0] - key[0]) < self.tolerance * 10 and 
                abs(existing_key[1] - key[1]) < self.tolerance * 10):
                return existing_point
        
        return point
    
    def calculate_tangent_point(self, circle_center: 'Point', circle_radius: float,
                                 line_start: 'Point', line_end: 'Point') -> Optional['Point']:
        """
        Calculate the exact point where a circle is tangent to a line.
        No approximation - exact mathematical calculation.
        """
        # Line direction vector
        dx = line_end.x - line_start.x
        dy = line_end.y - line_start.y
        line_length = math.sqrt(dx*dx + dy*dy)
        
        if line_length < self.tolerance:
            return None
        
        # Normalized direction
        nx = dx / line_length
        ny = dy / line_length
        
        # Vector from line start to circle center
        cx = circle_center.x - line_start.x
        cy = circle_center.y - line_start.y
        
        # Project center onto line
        proj = cx * nx + cy * ny
        
        # Closest point on line to circle center
        closest_x = line_start.x + proj * nx
        closest_y = line_start.y + proj * ny
        
        # Distance from center to line
        dist_to_line = math.sqrt(
            (circle_center.x - closest_x)**2 + 
            (circle_center.y - closest_y)**2
        )
        
        # If circle is tangent, dist_to_line should equal radius
        if abs(dist_to_line - circle_radius) < self.tolerance * 100:
            return self.register_anchor(Point(closest_x, closest_y))
        
        return None
    
    def force_vertex_alignment(self, curve_endpoint: 'Point', 
                                target_vertex: 'Point') -> 'Point':
        """
        Force a curve endpoint to align EXACTLY with a target vertex.
        No gaps allowed - this is the anti-drift mechanism.
        """
        return self.register_anchor(target_vertex)


class BooleanFinalization:
    """
    Implements Boolean Finalization for visual hierarchy.
    
    THE VISUAL HIERARCHY RULE:
    - Final symbol strokes ("ink") are 3x the weight of construction lines ("pencil")
    - Construction lines are visible but subordinate
    - Ghost/guide lines are barely visible
    
    This prevents the "math" from overwhelming the "symbol".
    
    Note: This is a legacy helper class. The main StrokeHierarchy class (above)
    provides φ-based dynamic weights. This class provides quick boolean decisions.
    """
    
    # Layer types with their stroke weights
    CONSTRUCTION = "construction"  # Pencil lines - mathematical scaffolding
    FINAL = "final"               # Inked lines - the actual sigil
    GHOST = "ghost"               # Guide lines - barely visible
    
    WEIGHTS = {
        FINAL: STROKE_PRIMARY,        # 3.0 - THE SIGIL
        CONSTRUCTION: STROKE_SECONDARY,  # 1.0 - math/scaffold
        GHOST: STROKE_TERTIARY,       # 0.5 - guides
    }
    
    @classmethod
    def get_weight(cls, layer_type: str) -> float:
        """Get stroke weight for a layer type."""
        return cls.WEIGHTS.get(layer_type, STROKE_SECONDARY)
    
    @classmethod
    def finalize_stroke(cls, is_final: bool) -> float:
        """
        Boolean Finalization: Return 3x weight for final paths.
        """
        return STROKE_PRIMARY if is_final else STROKE_SECONDARY


# ============== SYMMETRY ENFORCEMENT SYSTEM ==============

class SymmetryEnforcer:
    """
    Enforces strict numerical hierarchy for n-fold symmetry.
    
    Rule: The number of symmetry points (n) dictates ALL internal subdivisions.
    - n=4: squares (4), octagons (8), 16-gons - multiples of 4 only
    - n=6: hexagons (6), 12-gons, stars of david - multiples of 6 only
    - n=8: octagons (8), 16-gons - multiples of 8 only
    - n=12: dodecagons, 24-gons - multiples of 12 only
    
    NO MIXING: A 4-fold design must NEVER contain hexagonal elements.
    """
    
    # Compatible subdivisions for each symmetry type
    COMPATIBLE_SUBDIVISIONS = {
        4: [4, 8, 16, 32],      # Square-based: 4, 8, 16, 32...
        6: [6, 12, 18, 24],     # Hex-based: 6, 12, 18, 24...
        8: [8, 16, 24, 32],     # Octagon-based: 8, 16, 24, 32...
        12: [12, 24, 36, 48],   # Dodecagon-based: 12, 24, 36, 48...
    }
    
    # Base shapes for each symmetry
    BASE_SHAPES = {
        4: "square",
        6: "hexagon", 
        8: "octagon",
        12: "dodecagon"
    }
    
    # Internal division angles (in degrees)
    DIVISION_ANGLES = {
        4: 90,   # 360/4
        6: 60,   # 360/6
        8: 45,   # 360/8
        12: 30,  # 360/12
    }
    
    @classmethod
    def validate_symmetry(cls, n_fold: int) -> int:
        """Validate and normalize symmetry value to supported types."""
        supported = [4, 6, 8, 12]
        if n_fold not in supported:
            # Find closest supported symmetry
            closest = min(supported, key=lambda x: abs(x - n_fold))
            return closest
        return n_fold
    
    @classmethod
    def get_compatible_subdivisions(cls, n_fold: int) -> List[int]:
        """Get all subdivisions compatible with the given symmetry."""
        n_fold = cls.validate_symmetry(n_fold)
        return cls.COMPATIBLE_SUBDIVISIONS.get(n_fold, [n_fold])
    
    @classmethod
    def is_subdivision_compatible(cls, n_fold: int, subdivision: int) -> bool:
        """Check if a subdivision is compatible with the symmetry."""
        n_fold = cls.validate_symmetry(n_fold)
        # A subdivision is compatible if it's a multiple of n_fold
        return subdivision % n_fold == 0
    
    @classmethod
    def get_internal_polygon_sides(cls, n_fold: int, level: int = 0) -> int:
        """
        Get the number of sides for internal polygons at a given nesting level.
        Level 0 = outer shape, Level 1 = first internal, etc.
        """
        n_fold = cls.validate_symmetry(n_fold)
        compatible = cls.COMPATIBLE_SUBDIVISIONS.get(n_fold, [n_fold])
        
        # For internal shapes, use the base symmetry or double it
        if level < len(compatible):
            return compatible[level]
        return n_fold  # Fall back to base symmetry
    
    @classmethod
    def get_angle_step(cls, n_fold: int) -> float:
        """Get the angle step in radians for the given symmetry."""
        n_fold = cls.validate_symmetry(n_fold)
        return TAU / n_fold
    
    @classmethod
    def enforce_vertex_count(cls, n_fold: int, requested_vertices: int) -> int:
        """
        Enforce that vertex count is compatible with symmetry.
        Returns the closest compatible vertex count.
        """
        n_fold = cls.validate_symmetry(n_fold)
        compatible = cls.COMPATIBLE_SUBDIVISIONS.get(n_fold, [n_fold])
        
        # Find closest compatible count
        if requested_vertices in compatible:
            return requested_vertices
        
        # Find nearest compatible value
        return min(compatible, key=lambda x: abs(x - requested_vertices))


class VertexSnappingRegistry:
    """
    Maintains a registry of calculated vertices for snapping internal patterns.
    
    Rule: Internal patterns (like Flower of Life circles) must snap their
    centers to the vertices of the containing shape.
    """
    
    def __init__(self, snap_tolerance: float = VERTEX_SNAP_TOLERANCE):
        self.vertices: Set[Tuple[float, float]] = set()
        self.snap_tolerance = snap_tolerance
    
    def register_vertex(self, point: 'Point') -> 'Point':
        """Register a vertex and return the snapped point."""
        snapped = self._snap_to_existing(point)
        self.vertices.add((round(snapped.x, 6), round(snapped.y, 6)))
        return snapped
    
    def register_vertices(self, points: List['Point']) -> List['Point']:
        """Register multiple vertices."""
        return [self.register_vertex(p) for p in points]
    
    def _snap_to_existing(self, point: 'Point') -> 'Point':
        """Snap point to nearest existing vertex if within tolerance."""
        for vx, vy in self.vertices:
            if abs(point.x - vx) < self.snap_tolerance and abs(point.y - vy) < self.snap_tolerance:
                return Point(vx, vy)
        return point
    
    def get_nearest_vertex(self, point: 'Point') -> Optional['Point']:
        """Get the nearest registered vertex to a point."""
        if not self.vertices:
            return None
        
        min_dist = float('inf')
        nearest = None
        for vx, vy in self.vertices:
            dist = math.sqrt((point.x - vx)**2 + (point.y - vy)**2)
            if dist < min_dist:
                min_dist = dist
                nearest = Point(vx, vy)
        return nearest
    
    def snap_center_to_vertex(self, center: 'Point') -> 'Point':
        """
        Snap a pattern center to the nearest registered vertex.
        Used for internal patterns like Flower of Life circles.
        """
        nearest = self.get_nearest_vertex(center)
        if nearest and center.distance_to(nearest) < self.snap_tolerance * 1000:
            return nearest
        return center


class ContrastValidator:
    """
    Ensures minimum contrast ratio for geometry visibility.
    
    Rule: Sacred Geometry Skeleton must maintain minimum 3:1 contrast ratio
    against background textures.
    """
    
    @staticmethod
    def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to RGB tuple."""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    @staticmethod
    def relative_luminance(rgb: Tuple[int, int, int]) -> float:
        """Calculate relative luminance per WCAG 2.0."""
        def adjust(c):
            c = c / 255
            return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        
        r, g, b = [adjust(c) for c in rgb]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    
    @classmethod
    def contrast_ratio(cls, color1: str, color2: str) -> float:
        """Calculate contrast ratio between two hex colors."""
        l1 = cls.relative_luminance(cls.hex_to_rgb(color1))
        l2 = cls.relative_luminance(cls.hex_to_rgb(color2))
        
        lighter = max(l1, l2)
        darker = min(l1, l2)
        
        return (lighter + 0.05) / (darker + 0.05)
    
    @classmethod
    def validate_contrast(cls, stroke_color: str, background_color: str, 
                          min_ratio: float = MIN_CONTRAST_RATIO) -> bool:
        """Check if contrast meets minimum requirement."""
        return cls.contrast_ratio(stroke_color, background_color) >= min_ratio
    
    @classmethod
    def adjust_stroke_for_contrast(cls, stroke_color: str, background_color: str,
                                    min_ratio: float = MIN_CONTRAST_RATIO) -> str:
        """Adjust stroke color to meet minimum contrast if needed."""
        if cls.validate_contrast(stroke_color, background_color, min_ratio):
            return stroke_color
        
        # Determine if background is light or dark
        bg_lum = cls.relative_luminance(cls.hex_to_rgb(background_color))
        
        # Use pure black or white for maximum contrast
        if bg_lum > 0.5:
            return '#000000'
        else:
            return '#FFFFFF'


# ============== ALCHEMICAL GLYPH LIBRARY ==============

class AlchemicalGlyphs:
    """
    Library of defined alchemical and sacred symbols.
    
    Rule: Use defined glyphs rather than generative noise for sigils/text.
    Each glyph is a precise SVG path data string.
    """
    
    # All paths are designed for a 100x100 unit box, centered at 50,50
    GLYPHS = {
        # Planetary symbols
        'sun': 'M 50,20 A 30,30 0 1,1 50,80 A 30,30 0 1,1 50,20 M 50,35 A 15,15 0 1,1 50,65 A 15,15 0 1,1 50,35',
        'moon': 'M 65,50 A 25,25 0 1,1 65,50.01 M 55,50 A 15,15 0 1,0 55,50.01',
        'mercury': 'M 50,15 A 15,15 0 1,1 50,45 A 15,15 0 1,1 50,15 M 50,45 L 50,75 M 35,60 L 65,60 M 35,85 A 15,10 0 0,0 65,85',
        'venus': 'M 50,20 A 20,20 0 1,1 50,60 A 20,20 0 1,1 50,20 M 50,60 L 50,90 M 35,75 L 65,75',
        'mars': 'M 50,30 A 20,20 0 1,1 50,70 A 20,20 0 1,1 50,30 M 65,35 L 80,20 M 70,20 L 80,20 L 80,30',
        'jupiter': 'M 25,50 L 75,50 M 55,30 L 55,70 M 25,30 A 20,20 0 0,1 45,50',
        'saturn': 'M 30,25 L 30,75 M 30,40 A 15,15 0 1,1 45,55 L 30,70 M 20,25 L 40,25',
        
        # Elemental symbols
        'fire': 'M 50,20 L 70,80 L 50,60 L 30,80 Z',  # Upward triangle
        'water': 'M 50,80 L 70,20 L 50,40 L 30,20 Z',  # Downward triangle
        'air': 'M 50,20 L 70,80 L 50,60 L 30,80 Z M 30,50 L 70,50',  # Triangle with line
        'earth': 'M 50,80 L 70,20 L 50,40 L 30,20 Z M 30,50 L 70,50',  # Inverted triangle with line
        
        # Sacred geometry symbols
        'vesica': 'M 35,50 A 25,25 0 1,1 65,50 A 25,25 0 1,1 35,50',
        'triquetra': 'M 50,25 A 20,20 0 0,1 70,60 A 20,20 0 0,1 30,60 A 20,20 0 0,1 50,25',
        'ankh': 'M 50,30 A 15,15 0 1,1 50,30.01 M 50,45 L 50,85 M 30,60 L 70,60',
        'infinity': 'M 25,50 C 25,35 40,35 50,50 C 60,65 75,65 75,50 C 75,35 60,35 50,50 C 40,65 25,65 25,50',
        
        # Astrological
        'aries': 'M 30,70 C 30,40 50,30 50,50 C 50,30 70,40 70,70',
        'taurus': 'M 30,40 C 30,25 70,25 70,40 M 50,40 A 20,20 0 1,1 50,80',
        'gemini': 'M 30,30 L 70,30 M 30,70 L 70,70 M 40,30 L 40,70 M 60,30 L 60,70',
        
        # Eye of providence / All seeing eye
        'eye': 'M 20,50 Q 50,20 80,50 Q 50,80 20,50 M 50,40 A 10,10 0 1,1 50,60 A 10,10 0 1,1 50,40',
        
        # Pentagram (for 5-fold only)
        'pentagram': 'M 50,15 L 61,40 L 88,40 L 67,55 L 76,82 L 50,65 L 24,82 L 33,55 L 12,40 L 39,40 Z',
        
        # Hexagram / Star of David (for 6-fold)
        'hexagram': 'M 50,15 L 75,70 L 25,70 Z M 50,85 L 25,30 L 75,30 Z',
    }
    
    @classmethod
    def get_glyph(cls, name: str) -> Optional[str]:
        """Get SVG path data for a named glyph."""
        return cls.GLYPHS.get(name.lower())
    
    @classmethod
    def get_glyph_scaled(cls, name: str, scale: float, offset_x: float, offset_y: float) -> Optional[str]:
        """Get glyph path data scaled and translated."""
        path = cls.get_glyph(name)
        if not path:
            return None
        
        # This is a simplified transform - for production, use proper SVG transforms
        return path  # Return as-is, apply transform in SVG group
    
    @classmethod
    def list_glyphs(cls) -> List[str]:
        """List all available glyph names."""
        return list(cls.GLYPHS.keys())
    
    @classmethod
    def get_compatible_glyphs(cls, n_fold: int) -> List[str]:
        """Get glyphs compatible with the given symmetry."""
        n_fold = SymmetryEnforcer.validate_symmetry(n_fold)
        
        # Universal glyphs work with any symmetry
        universal = ['sun', 'moon', 'vesica', 'ankh', 'infinity', 'eye']
        
        # Symmetry-specific
        if n_fold == 6:
            return universal + ['hexagram', 'triquetra', 'mercury', 'venus']
        elif n_fold == 4:
            return universal + ['earth', 'water', 'fire', 'air', 'mars', 'jupiter']
        elif n_fold == 8:
            return universal + ['saturn', 'earth', 'water']
        elif n_fold == 12:
            return universal + ['hexagram', 'aries', 'taurus', 'gemini']
        
        return universal


class RadialMirror:
    """
    Enforces radial symmetry by automatically mirroring placed elements.
    
    THE RADIAL MIRROR RULE:
    If an object is placed at coordinates (x, y) relative to center,
    it must be automatically mirrored to maintain n-fold symmetry.
    
    For 4-fold symmetry:
    - (x, y)   → Original (0°)
    - (-x, y)  → Mirror across Y axis (90°)
    - (-x, -y) → Mirror across both (180°)
    - (x, -y)  → Mirror across X axis (270°)
    
    For n-fold symmetry:
    - Rotate by (360/n)° for each copy
    
    This eliminates random/asymmetric elements that don't respect the symmetry.
    """
    
    def __init__(self, center: 'Point', n_fold: int = 4):
        self.center = center
        self.n_fold = SymmetryEnforcer.validate_symmetry(n_fold)
        self.angle_step = TAU / self.n_fold
    
    def get_mirrored_points(self, point: 'Point') -> List['Point']:
        """
        Get all mirrored positions for a point based on n-fold symmetry.
        
        Returns n points including the original, properly rotated around center.
        """
        # Convert to relative coordinates (from center)
        rel_x = point.x - self.center.x
        rel_y = point.y - self.center.y
        
        # Convert to polar
        r = math.sqrt(rel_x**2 + rel_y**2)
        theta = math.atan2(rel_y, rel_x)
        
        # Generate n-fold rotated copies
        mirrored = []
        for i in range(self.n_fold):
            new_theta = theta + (i * self.angle_step)
            new_x = self.center.x + r * math.cos(new_theta)
            new_y = self.center.y + r * math.sin(new_theta)
            mirrored.append(Point(new_x, new_y).snap_to_grid())
        
        return mirrored
    
    def mirror_4fold(self, x: float, y: float) -> List[Tuple[float, float]]:
        """
        Classic 4-fold mirror: (x,y) → (-x,y), (-x,-y), (x,-y)
        Coordinates are relative to center (0,0).
        """
        return [
            (x, y),      # Original
            (-x, y),     # Mirror across Y axis
            (-x, -y),    # Mirror across both axes (180°)
            (x, -y),     # Mirror across X axis
        ]
    
    def mirror_element(self, element_center: 'Point', 
                       create_element_func: callable,
                       **element_kwargs) -> List[Any]:
        """
        Create mirrored copies of an element.
        
        Args:
            element_center: Center point of the element to mirror
            create_element_func: Function to create the SVG element
            **element_kwargs: Additional arguments for the element
        
        Returns:
            List of created elements at all mirrored positions
        """
        mirrored_points = self.get_mirrored_points(element_center)
        elements = []
        
        for pt in mirrored_points:
            elem = create_element_func(pt, **element_kwargs)
            if elem is not None:
                elements.append(elem)
        
        return elements
    
    def validate_placement(self, point: 'Point', existing_points: Set[Tuple[float, float]],
                          tolerance: float = 0.01) -> bool:
        """
        Check if placing an element at this point would violate symmetry.
        
        An element can only be placed if either:
        1. It's on the center (r ≈ 0)
        2. All its mirror positions are also being placed
        3. It's part of an already-complete symmetric set
        
        Returns True if placement is valid for symmetry.
        """
        rel_x = point.x - self.center.x
        rel_y = point.y - self.center.y
        r = math.sqrt(rel_x**2 + rel_y**2)
        
        # Center placement is always valid
        if r < tolerance:
            return True
        
        # Check if all mirror positions exist or will exist
        mirror_points = self.get_mirrored_points(point)
        
        for mp in mirror_points:
            key = (round(mp.x, 2), round(mp.y, 2))
            if key not in existing_points:
                # This mirror position doesn't exist - check if it's the same as point
                if abs(mp.x - point.x) > tolerance or abs(mp.y - point.y) > tolerance:
                    return False  # Missing mirror point - symmetry violated
        
        return True
    
    def enforce_symmetric_placement(self, point: 'Point', 
                                    existing_set: Set[Tuple[float, float]]) -> List['Point']:
        """
        Enforce symmetric placement by returning all points that must be placed together.
        
        If you want to place something at (x, y), this returns all the mirror
        positions that MUST also be placed to maintain symmetry.
        """
        return self.get_mirrored_points(point)


class HermeticQuadrantMirror:
    """
    Implements the Hermetic Law of Correspondence for quadrant mirroring.
    
    "As above, so below; as below, so above."
    
    Any object placed in one quadrant (+x, +y) must be instantiated as an
    identical instance in all other quadrants:
    - (-x, +y) → Mirror across Y axis
    - (+x, -y) → Mirror across X axis  
    - (-x, -y) → Mirror across both axes (180° rotation)
    
    This creates true 4-fold bilateral symmetry respecting both horizontal
    and vertical reflection planes.
    """
    
    def __init__(self, center: 'Point'):
        self.center = center
    
    def mirror_point(self, point: 'Point') -> List['Point']:
        """
        Get all 4 quadrant positions for a point.
        
        Returns 4 points (including original) for complete quadrant mirroring.
        For points on axes, may return fewer unique points.
        """
        # Convert to relative coordinates (from center)
        rel_x = point.x - self.center.x
        rel_y = point.y - self.center.y
        
        # Generate all 4 quadrant positions
        quadrants = [
            Point(self.center.x + rel_x, self.center.y + rel_y),   # (+x, +y) Original
            Point(self.center.x - rel_x, self.center.y + rel_y),   # (-x, +y) Y-axis mirror
            Point(self.center.x - rel_x, self.center.y - rel_y),   # (-x, -y) 180° rotation
            Point(self.center.x + rel_x, self.center.y - rel_y),   # (+x, -y) X-axis mirror
        ]
        
        return quadrants
    
    def mirror_circle(self, center: 'Point', radius: float) -> List[Tuple['Point', float]]:
        """Mirror a circle to all 4 quadrants. Returns list of (center, radius) tuples."""
        return [(pt, radius) for pt in self.mirror_point(center)]
    
    def mirror_line(self, p1: 'Point', p2: 'Point') -> List[Tuple['Point', 'Point']]:
        """
        Mirror a line segment to all 4 quadrants.
        Returns list of (start, end) point tuples.
        """
        p1_mirrors = self.mirror_point(p1)
        p2_mirrors = self.mirror_point(p2)
        
        return list(zip(p1_mirrors, p2_mirrors))
    
    def mirror_arc(self, center: 'Point', radius: float, 
                   start_angle: float, end_angle: float) -> List[Dict]:
        """
        Mirror an arc to all 4 quadrants.
        Returns list of arc parameters for each quadrant.
        
        Note: Angles are mirrored appropriately for each quadrant.
        """
        arcs = []
        center_mirrors = self.mirror_point(center)
        
        # Quadrant angle transformations
        angle_transforms = [
            (1, 1),    # (+x, +y) - no change
            (-1, 1),   # (-x, +y) - flip horizontal: angle = π - angle
            (-1, -1),  # (-x, -y) - 180° rotation: angle = angle + π
            (1, -1),   # (+x, -y) - flip vertical: angle = -angle
        ]
        
        for i, (c, (flip_x, flip_y)) in enumerate(zip(center_mirrors, angle_transforms)):
            if flip_x == -1 and flip_y == 1:
                # Mirror across Y axis
                new_start = math.pi - end_angle
                new_end = math.pi - start_angle
            elif flip_x == -1 and flip_y == -1:
                # 180° rotation
                new_start = start_angle + math.pi
                new_end = end_angle + math.pi
            elif flip_x == 1 and flip_y == -1:
                # Mirror across X axis
                new_start = -end_angle
                new_end = -start_angle
            else:
                # Original
                new_start = start_angle
                new_end = end_angle
            
            arcs.append({
                'center': c,
                'radius': radius,
                'start_angle': new_start,
                'end_angle': new_end
            })
        
        return arcs
    
    def get_unique_points(self, point: 'Point', tolerance: float = 0.001) -> List['Point']:
        """
        Get unique mirrored points (filtering duplicates for on-axis points).
        """
        all_points = self.mirror_point(point)
        unique = []
        
        for pt in all_points:
            is_duplicate = False
            for existing in unique:
                if abs(pt.x - existing.x) < tolerance and abs(pt.y - existing.y) < tolerance:
                    is_duplicate = True
                    break
            if not is_duplicate:
                unique.append(pt)
        
        return unique


class GeometryFramework(Enum):
    SEED_OF_LIFE = "seed_of_life"
    FLOWER_OF_LIFE = "flower_of_life"
    GOLDEN_SPIRAL = "golden_spiral"
    METATRON = "metatron"
    VESICA_PISCIS = "vesica_piscis"
    YIN_YANG = "yin_yang"
    SRI_YANTRA = "sri_yantra"
    SIGIL_HEXAGONAL = "sigil_hexagonal"
    SIGIL_CORE = "sigil_core"  # The reference mathematical sigil
    NESTED_MANDALA = "nested_mandala"
    TORUS_KNOT = "torus_knot"


@dataclass
class Point:
    """2D point with precise coordinate handling and snapping"""
    x: float
    y: float
    
    def __add__(self, other: 'Point') -> 'Point':
        return Point(self.x + other.x, self.y + other.y)
    
    def __sub__(self, other: 'Point') -> 'Point':
        return Point(self.x - other.x, self.y - other.y)
    
    def __mul__(self, scalar: float) -> 'Point':
        return Point(self.x * scalar, self.y * scalar)
    
    def __eq__(self, other: 'Point') -> bool:
        """Equality with snap tolerance"""
        if not isinstance(other, Point):
            return False
        return (abs(self.x - other.x) < VERTEX_SNAP_TOLERANCE and 
                abs(self.y - other.y) < VERTEX_SNAP_TOLERANCE)
    
    def __hash__(self):
        """Hash for set operations with snapping"""
        return hash((round(self.x, 4), round(self.y, 4)))
    
    def rotate(self, angle: float, center: 'Point' = None) -> 'Point':
        """Rotate point around center by angle (radians)"""
        if center is None:
            center = Point(0, 0)
        dx = self.x - center.x
        dy = self.y - center.y
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        return Point(
            center.x + dx * cos_a - dy * sin_a,
            center.y + dx * sin_a + dy * cos_a
        )
    
    def distance_to(self, other: 'Point') -> float:
        return math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)
    
    def angle_to(self, other: 'Point') -> float:
        """Get angle from this point to other point"""
        return math.atan2(other.y - self.y, other.x - self.x)
    
    def to_tuple(self) -> Tuple[float, float]:
        return (round(self.x, 6), round(self.y, 6))
    
    def snap_to_grid(self, grid_size: float = 0.001) -> 'Point':
        """Snap to grid for vertex alignment"""
        return Point(
            round(self.x / grid_size) * grid_size,
            round(self.y / grid_size) * grid_size
        )


@dataclass
class Circle:
    """Circle with intersection calculations"""
    center: Point
    radius: float
    
    def point_at_angle(self, angle: float) -> Point:
        """Get point on circle at given angle (radians)"""
        return Point(
            self.center.x + self.radius * math.cos(angle),
            self.center.y + self.radius * math.sin(angle)
        )
    
    def intersect(self, other: 'Circle') -> Optional[Tuple[Point, Point]]:
        """Calculate intersection points with another circle"""
        d = self.center.distance_to(other.center)
        
        # No intersection cases
        if d > self.radius + other.radius + VERTEX_SNAP_TOLERANCE:
            return None
        if d < abs(self.radius - other.radius) - VERTEX_SNAP_TOLERANCE:
            return None
        if d < VERTEX_SNAP_TOLERANCE and abs(self.radius - other.radius) < VERTEX_SNAP_TOLERANCE:
            return None
        
        a = (self.radius**2 - other.radius**2 + d**2) / (2 * d)
        h_sq = self.radius**2 - a**2
        if h_sq < 0:
            h_sq = 0  # Handle floating point errors
        h = math.sqrt(h_sq)
        
        px = self.center.x + a * (other.center.x - self.center.x) / d
        py = self.center.y + a * (other.center.y - self.center.y) / d
        
        p1 = Point(
            px + h * (other.center.y - self.center.y) / d,
            py - h * (other.center.x - self.center.x) / d
        ).snap_to_grid()
        p2 = Point(
            px - h * (other.center.y - self.center.y) / d,
            py + h * (other.center.x - self.center.x) / d
        ).snap_to_grid()
        
        return (p1, p2)
    
    def intersect_line(self, p1: Point, p2: Point) -> Optional[Tuple[Point, Point]]:
        """Calculate intersection points with a line"""
        dx = p2.x - p1.x
        dy = p2.y - p1.y
        fx = p1.x - self.center.x
        fy = p1.y - self.center.y
        
        a = dx*dx + dy*dy
        b = 2*(fx*dx + fy*dy)
        c = fx*fx + fy*fy - self.radius*self.radius
        
        discriminant = b*b - 4*a*c
        if discriminant < 0:
            return None
        
        discriminant = math.sqrt(discriminant)
        t1 = (-b - discriminant) / (2*a)
        t2 = (-b + discriminant) / (2*a)
        
        int1 = Point(p1.x + t1*dx, p1.y + t1*dy).snap_to_grid()
        int2 = Point(p1.x + t2*dx, p1.y + t2*dy).snap_to_grid()
        
        return (int1, int2)


@dataclass 
class Arc:
    """Arc segment for boolean operations"""
    center: Point
    radius: float
    start_angle: float  # radians
    end_angle: float    # radians
    
    def to_svg_path(self) -> str:
        """Convert to SVG path data"""
        start = Point(
            self.center.x + self.radius * math.cos(self.start_angle),
            self.center.y + self.radius * math.sin(self.start_angle)
        )
        end = Point(
            self.center.x + self.radius * math.cos(self.end_angle),
            self.center.y + self.radius * math.sin(self.end_angle)
        )
        
        angle_diff = self.end_angle - self.start_angle
        if angle_diff < 0:
            angle_diff += TAU
        
        large_arc = 1 if angle_diff > math.pi else 0
        sweep = 1  # Always clockwise for consistency
        
        return f'M {start.x:.6f},{start.y:.6f} A {self.radius:.6f},{self.radius:.6f} 0 {large_arc},{sweep} {end.x:.6f},{end.y:.6f}'


class SigilCoreEngine:
    """
    Precision Geometric Architect v3.3
    
    Output is a mathematical construct defined by Sacred Geometry laws.
    
    Core Constraints:
    1. Universal Constant: All radial relationships governed by φ
    2. Symmetry Protocol: Polar Coordinate System with n-fold rotations
    3. Intersection Integrity: All lines snap to calculated vertices
    4. Path Minimalism: Closed vector paths with Boolean operations
    5. Stroke Hierarchy: φ-based weight system (Primary/Secondary/Grid)
    
    v3.3 Stroke Hierarchy System:
    - Primary (Wp)   = 2.5% canvas : Boundary, duality, main spirals
    - Secondary (Ws) = Wp/φ       : Nested geometry, petals, internal circles
    - Grid (Wg)      = Wp/φ²      : Construction lines, axis markers
    
    Logo Polish Features:
    - Tradition-based cap/join styles (round for Hermetic, miter for Minimalist)
    - High-contrast color enforcement
    - Professional vector output
    """
    
    def __init__(
        self,
        canvas_size: int = 1024,
        base_radius: float = None,
        colors: Dict[str, str] = None,
        n_fold: int = 6,  # Default symmetry
        tradition: str = 'hermetic',  # For stroke styling
        output_profile: str = 'sigil',  # 'sigil' or 'blueprint'
        stroke_linecap: str = 'round',  # 'butt', 'round', 'square'
        stroke_linejoin: str = 'round'  # 'miter', 'round', 'bevel'
    ):
        self.canvas_size = canvas_size
        self.center = Point(canvas_size / 2, canvas_size / 2)
        self.tradition = tradition
        self.output_profile = output_profile
        self.stroke_linecap = stroke_linecap
        self.stroke_linejoin = stroke_linejoin
        
        # OUTPUT PROFILE: Sigil vs Blueprint stroke profiles
        self.profile_params = OutputProfile.get_profile(output_profile, canvas_size)
        
        # STROKE HIERARCHY v3.3: φ-based weight system (or hairline for blueprint)
        self.stroke_hierarchy = StrokeHierarchy(canvas_size)
        self.stroke_style = StrokeStyle.get_style(tradition)
        
        # Override stroke style with custom linecap/linejoin if provided
        self.stroke_style = {
            'linecap': stroke_linecap,
            'linejoin': stroke_linejoin
        }
        
        # COMPOSITIONAL FRAME: Use frame-aware radius with stroke margin
        # STROKE CLIPPING FIX: Account for stroke width in boundary calculations
        max_stroke_width = self.profile_params.get('primary_width', 25.6)
        self.frame = CompositionalFrame(canvas_size, self.center, max_stroke_width)
        self.base_radius = base_radius or self.frame.inner_radius
        
        # Enforce valid symmetry
        self.n_fold = SymmetryEnforcer.validate_symmetry(n_fold)
        self.angle_step = SymmetryEnforcer.get_angle_step(self.n_fold)
        
        # Initialize vertex registry for snapping
        self.vertex_registry = VertexSnappingRegistry()
        
        # COORDINATE SNAPPING: For perfect tangency
        self.coord_snapper = CoordinateSnapper(SNAP_TOLERANCE)
        
        # Initialize radial mirror for automatic symmetry
        self.radial_mirror = RadialMirror(self.center, self.n_fold)
        
        # HERMETIC QUADRANT MIRROR: Law of Correspondence
        self.hermetic_mirror = HermeticQuadrantMirror(self.center)
        
        # RADIAL ARRAY: For Blueprint mode constraint compliance
        # All secondary circles and "eyes" must use this for placement
        self.radial_array = RadialArray(self.center, self.n_fold)
        
        # POLAR GEOMETRY: For true n-fold radial symmetry
        # Fixes the "bilateral XY mirroring" bug that creates 4 circles instead of 6
        boundary_r = self.frame.safe_radius
        self.polar_geometry = PolarGeometry(self.center, self.n_fold, boundary_r)
        
        # Track placed elements for symmetry validation
        self.placed_elements: Set[Tuple[float, float]] = set()
        
        # Track registered vertices for Blueprint line constraint
        self.registered_vertices: Set[Tuple[float, float]] = set()
        
        # Default colors (may be overridden by blueprint profile)
        self.colors = colors or {
            'primary': '#1a1a2e',
            'secondary': '#4a4a6a', 
            'accent': '#ffd700',
            'background': '#0a0a0f',
            'fill_light': '#ffffff',
            'fill_dark': '#000000'
        }
        
        # Apply blueprint colors if in blueprint mode
        if output_profile == OutputProfile.BLUEPRINT and self.profile_params.get('use_layer_colors'):
            self.blueprint_colors = OutputProfile.BLUEPRINT_COLORS.copy()
        else:
            self.blueprint_colors = None
        
        # Validate and adjust colors for contrast
        self._validate_colors()
        
        # Apply Logo Polish color adjustments (skip for blueprint)
        if output_profile != OutputProfile.BLUEPRINT:
            self.colors = LogoPolish.apply_contrast_colors(self.colors, tradition)
        
        self.dwg = None
        self.vertices: Set[Point] = set()  # Calculated vertex registry
        self.paths: List[str] = []
    
    def _validate_colors(self):
        """Ensure all stroke colors meet minimum contrast against background."""
        bg = self.colors['background']
        
        for key in ['primary', 'secondary', 'accent']:
            if not ContrastValidator.validate_contrast(self.colors[key], bg, MIN_CONTRAST_RATIO):
                self.colors[key] = ContrastValidator.adjust_stroke_for_contrast(
                    self.colors[key], bg, MIN_CONTRAST_RATIO
                )
    
    def get_stroke_weight(self, path_type: str = 'secondary') -> float:
        """
        Get stroke weight using the φ-based hierarchy system or hairline for blueprint.
        
        SIGIL MODE (Default):
            'boundary'     → Primary (Wp = 2.5% canvas)
            'duality'      → Primary
            'spiral_arc'   → Primary
            'primary'      → Primary
            
            'nested'       → Secondary (Ws = Wp/φ)
            'petal'        → Secondary
            'internal'     → Secondary
            'secondary'    → Secondary
            
            'construction' → Grid (Wg = Wp/φ²)
            'axis'         → Grid
            'guide'        → Grid
            'grid'         → Grid
        
        BLUEPRINT MODE:
            All paths use uniform hairline weight (1.0px or 0.5px for scaffolding)
        """
        if self.output_profile == OutputProfile.BLUEPRINT:
            # Blueprint mode: uniform hairline weights
            if path_type in ['construction', 'axis', 'guide', 'grid', 'scaffolding']:
                return self.profile_params['scaffolding_width']
            else:
                return self.profile_params['primary_width']
        else:
            # Sigil mode: φ-based hierarchy
            return self.stroke_hierarchy.get_weight(path_type)
    
    def get_layer_color(self, layer_type: str) -> str:
        """
        Get stroke color for a layer type.
        
        SIGIL MODE: Uses tradition-based colors from self.colors
        BLUEPRINT MODE: Uses distinct colors per layer for technical clarity
        """
        if self.output_profile == OutputProfile.BLUEPRINT and self.blueprint_colors:
            return self.blueprint_colors.get(layer_type, self.blueprint_colors.get('secondary', '#4169e1'))
        else:
            # Map layer type to color key
            color_map = {
                'boundary': 'accent',
                'primary': 'primary',
                'duality': 'accent',
                'spiral_arc': 'accent',
                'nested': 'primary',
                'petal': 'primary',
                'secondary': 'secondary',
                'construction': 'secondary',
                'axis': 'secondary',
                'scaffolding': 'secondary',
            }
            color_key = color_map.get(layer_type, 'primary')
            return self.colors.get(color_key, self.colors['primary'])
    
    def should_show_scaffolding(self) -> bool:
        """Check if scaffolding/construction lines should be visible."""
        return self.profile_params.get('show_scaffolding', False)
    
    def _add_polar_circles(self, distance: float, circle_radius: float,
                           start_angle: float = 0, stroke: str = None,
                           stroke_width: float = None, layer_type: str = 'secondary'):
        """
        THE POLAR ARRAY OVERRIDE:
        Add circles using true n-fold polar symmetry, NOT bilateral XY mirroring.
        
        CRITICAL FIX: For 6-fold symmetry, this creates exactly 6 circles
        at 60° intervals, not 4 circles from bilateral mirroring.
        
        Args:
            distance: Distance from center to circle centers
            circle_radius: Radius of each circle
            start_angle: Starting angle in radians (default 0 = right/east)
            stroke: Stroke color (auto-selected in blueprint mode)
            stroke_width: Stroke width
            layer_type: For color coding in blueprint mode
        """
        if not self.dwg:
            return
        
        # Get n_fold circles using true polar placement
        circles = self.polar_geometry.generate_polar_circles(
            distance, circle_radius, start_angle
        )
        
        # Determine stroke attributes
        if self.output_profile == OutputProfile.BLUEPRINT:
            stroke = self.get_layer_color(layer_type)
            stroke_width = stroke_width or self.get_stroke_weight(layer_type)
        else:
            stroke = stroke or self.colors['secondary']
            stroke_width = stroke_width or self.get_stroke_weight('scaffolding')
        
        # Add exactly n_fold circles
        for center, radius in circles:
            key = (round(center.x, 2), round(center.y, 2))
            if key not in self.placed_elements:
                self.dwg.add(self.dwg.circle(
                    center=center.to_tuple(),
                    r=radius,
                    stroke=stroke,
                    stroke_width=stroke_width,
                    fill='none'
                ))
                self.placed_elements.add(key)
                self._register_vertex(center)
    
    def _add_polar_lines_to_boundary(self, inner_radius: float, start_angle: float = 0,
                                      layer_type: str = 'construction'):
        """
        THE INTERSECTION RAY RULE:
        Add radial lines that terminate exactly on the boundary circle.
        
        Lines are NOT arbitrary lengths - they extend from inner_radius
        to the exact intersection with the outermost bounding circle.
        
        Args:
            inner_radius: Starting radius for lines
            start_angle: Starting angle
            layer_type: For color coding
        """
        if not self.dwg:
            return
        
        # Get lines that extend to boundary
        lines = self.polar_geometry.generate_polar_lines_to_boundary(
            inner_radius, start_angle
        )
        
        # Determine stroke attributes
        if self.output_profile == OutputProfile.BLUEPRINT:
            stroke = self.get_layer_color(layer_type)
            stroke_width = self.get_stroke_weight(layer_type)
        else:
            stroke = self.colors['secondary']
            stroke_width = self.get_stroke_weight('construction')
        
        # Track placed vertices
        placed_vertices = set()
        
        for p1, p2 in lines:
            self._register_vertex(p1)
            self._register_vertex(p2)
            
            self.dwg.add(self.dwg.line(
                start=p1.to_tuple(),
                end=p2.to_tuple(),
                stroke=stroke,
                stroke_width=stroke_width
            ))
            
            # Add vertex markers in Blueprint mode
            if self.output_profile == OutputProfile.BLUEPRINT:
                vertex_radius = max(stroke_width * 1.5, 2.0)
                vertex_color = self.get_layer_color('guide')
                
                for vertex in [p1, p2]:
                    vertex_key = (round(vertex.x, 1), round(vertex.y, 1))
                    if vertex_key not in placed_vertices:
                        self.dwg.add(self.dwg.circle(
                            center=vertex.to_tuple(),
                            r=vertex_radius,
                            fill=vertex_color,
                            stroke='none'
                        ))
                        placed_vertices.add(vertex_key)
    
    def _extend_line_to_boundary(self, p1: 'Point', p2: 'Point') -> Tuple['Point', 'Point']:
        """
        Extend a line segment to intersect with the boundary circle.
        
        THE INTERSECTION RAY RULE: No line terminates in empty space.
        Every line either connects two vertices OR extends to the boundary.
        """
        return self.polar_geometry.extend_line_to_boundary(p1, p2)
    
    def get_stroke_attrs(self, path_type: str = 'secondary', 
                         color_key: str = 'primary') -> Dict[str, Any]:
        """
        Get complete stroke attributes including weight and style.
        
        Returns a dict suitable for svgwrite element creation:
        {
            'stroke': '#color',
            'stroke_width': weight,
            'stroke_linecap': 'round'/'butt',
            'stroke_linejoin': 'round'/'miter',
            'fill': 'none'
        }
        """
        # Use layer-specific color in blueprint mode
        if self.output_profile == OutputProfile.BLUEPRINT:
            stroke_color = self.get_layer_color(path_type)
        else:
            stroke_color = self.colors.get(color_key, self.colors['primary'])
        
        return {
            'stroke': stroke_color,
            'stroke_width': self.get_stroke_weight(path_type),
            'stroke_linecap': self.stroke_style.get('linecap', 'round'),
            'stroke_linejoin': self.stroke_style.get('linejoin', 'round'),
            'fill': 'none'
        }
    
    @property
    def stroke_weights(self) -> Dict[str, float]:
        """Return all stroke weights for reference."""
        return self.stroke_hierarchy.weights_dict
    
    def _register_vertex(self, point: Point) -> None:
        """
        Register a vertex for Blueprint constraint validation.
        
        BLUEPRINT CONSTRAINT: All construction lines must originate 
        and terminate at defined vertices.
        """
        key = (round(point.x, 2), round(point.y, 2))
        self.registered_vertices.add(key)
        self.vertex_registry.register_vertex(point)
    
    def _is_vertex_registered(self, point: Point, tolerance: float = 2.0) -> bool:
        """Check if a point is near a registered vertex."""
        for vx, vy in self.registered_vertices:
            if abs(point.x - vx) < tolerance and abs(point.y - vy) < tolerance:
                return True
        return False
    
    def _add_radial_array_circles(self, distance: float, circle_radius: float,
                                   stroke: str = None, stroke_width: float = None,
                                   start_angle: float = 0, layer_type: str = 'secondary'):
        """
        BLUEPRINT CONSTRAINT: Add circles using RadialArray placement.
        
        All secondary circles and "eyes" must be instantiated through 
        a Radial Array at n points (where n is the symmetry order).
        
        Args:
            distance: Distance from center to circle centers
            circle_radius: Radius of each circle
            stroke: Stroke color (auto-selected in blueprint mode)
            stroke_width: Stroke width (auto-selected based on layer_type)
            start_angle: Starting angle for the array
            layer_type: 'secondary', 'eye', 'scaffolding' for color coding
        """
        if not self.dwg:
            return
        
        # Get circles from radial array
        circles = self.radial_array.generate_circles(distance, circle_radius, start_angle)
        
        # Determine stroke attributes based on mode
        if self.output_profile == OutputProfile.BLUEPRINT:
            stroke = self.get_layer_color(layer_type)
            stroke_width = self.get_stroke_weight(layer_type)
        else:
            stroke = stroke or self.colors['primary']
            stroke_width = stroke_width or self.get_stroke_weight('nested')
        
        # Add all circles and register their centers as vertices
        for center, radius in circles:
            key = (round(center.x, 2), round(center.y, 2))
            if key not in self.placed_elements:
                self.dwg.add(self.dwg.circle(
                    center=center.to_tuple(),
                    r=radius,
                    stroke=stroke,
                    stroke_width=stroke_width,
                    fill='none'
                ))
                self.placed_elements.add(key)
                self._register_vertex(center)
    
    def _add_radial_array_eyes(self, distance: float, eye_radius: float,
                                fill_colors: List[str] = None,
                                offset_angle: float = -TAU/4,
                                use_n_fold: bool = True):
        """
        BLUEPRINT CONSTRAINT: Add duality "eyes" using RadialArray.
        
        HERMETIC FIX: In Blueprint mode with 6-fold symmetry, eyes are placed
        at every 60° interval (6 positions) to maintain universal balance.
        In Sigil mode or when use_n_fold=False, traditional 2-fold is used.
        
        Args:
            distance: Distance from center to eye centers
            eye_radius: Radius of each eye
            fill_colors: List of alternating fill colors (default: dark/light)
            offset_angle: Angular offset (default -90° for top/bottom placement)
            use_n_fold: If True, use the geometry's n_fold for eye count (Blueprint).
                       If False, use 2-fold traditional duality (Sigil mode).
        """
        if not self.dwg:
            return
        
        # HERMETIC RADIAL CONSISTENCY FIX:
        # In Blueprint mode, eyes should be at every n-fold interval
        # In Sigil mode, use traditional 2-fold duality
        if self.output_profile == OutputProfile.BLUEPRINT and use_n_fold:
            eye_count = self.n_fold  # 6-fold = 6 eyes at 60° intervals
        else:
            eye_count = 2  # Traditional yin-yang duality
        
        eye_array = RadialArray(self.center, eye_count)
        eyes = eye_array.generate_eyes(distance, eye_radius, offset_angle)
        
        # Default fill colors
        if fill_colors is None:
            fill_colors = [self.colors.get('fill_dark', '#000000'), 
                          self.colors.get('fill_light', '#ffffff')]
        
        # Add eyes with alternating fills
        for i, (center, radius) in enumerate(eyes):
            fill = fill_colors[i % len(fill_colors)]
            
            # In blueprint mode, use distinct eye color for stroke
            if self.output_profile == OutputProfile.BLUEPRINT:
                stroke = self.get_layer_color('eye')
                stroke_width = self.get_stroke_weight('secondary')
            else:
                stroke = 'none'
                stroke_width = 0
            
            self.dwg.add(self.dwg.circle(
                center=center.to_tuple(),
                r=radius,
                stroke=stroke,
                stroke_width=stroke_width,
                fill=fill
            ))
            self._register_vertex(center)
    
    def _add_vertex_constrained_line(self, p1: Point, p2: Point,
                                      stroke: str = None, stroke_width: float = None,
                                      layer_type: str = 'construction'):
        """
        BLUEPRINT CONSTRAINT: Add a construction line that originates 
        and terminates at defined vertices.
        
        In Blueprint mode, this validates that both endpoints are 
        registered vertices. In Sigil mode, it behaves normally.
        
        Args:
            p1: Start point
            p2: End point
            stroke: Stroke color
            stroke_width: Stroke width
            layer_type: Layer type for color coding
        """
        if not self.dwg:
            return
        
        # In Blueprint mode, validate vertex constraint
        if self.output_profile == OutputProfile.BLUEPRINT:
            if self.profile_params.get('enforce_vertex_lines', False):
                # Register endpoints as vertices if not already registered
                # This allows the constraint to be "self-healing"
                self._register_vertex(p1)
                self._register_vertex(p2)
            
            stroke = self.get_layer_color(layer_type)
            stroke_width = self.get_stroke_weight(layer_type)
        else:
            stroke = stroke or self.colors['secondary']
            stroke_width = stroke_width or self.get_stroke_weight('construction')
        
        self.dwg.add(self.dwg.line(
            start=p1.to_tuple(),
            end=p2.to_tuple(),
            stroke=stroke,
            stroke_width=stroke_width
        ))
    
    def _add_radial_array_lines(self, inner_radius: float, outer_radius: float,
                                 start_angle: float = 0, layer_type: str = 'construction'):
        """
        BLUEPRINT CONSTRAINT: Add radial spoke lines using RadialArray.
        
        All lines originate at vertices on inner_radius and terminate
        at vertices on outer_radius.
        """
        if not self.dwg:
            return
        
        # Generate vertex-constrained lines
        lines = self.radial_array.generate_vertex_constrained_lines(
            inner_radius, outer_radius, start_angle
        )
        
        # Determine stroke attributes
        if self.output_profile == OutputProfile.BLUEPRINT:
            stroke = self.get_layer_color(layer_type)
            stroke_width = self.get_stroke_weight(layer_type)
        else:
            stroke = self.colors['secondary']
            stroke_width = self.get_stroke_weight('construction')
        
        # Track vertices for markers (avoid duplicates)
        placed_vertices = set()
        
        for p1, p2 in lines:
            # Register both endpoints as vertices
            self._register_vertex(p1)
            self._register_vertex(p2)
            
            self.dwg.add(self.dwg.line(
                start=p1.to_tuple(),
                end=p2.to_tuple(),
                stroke=stroke,
                stroke_width=stroke_width
            ))
            
            # BLUEPRINT CONSTRAINT: Add vertex markers at line endpoints
            if self.output_profile == OutputProfile.BLUEPRINT:
                vertex_radius = max(stroke_width * 1.5, 2.0)
                vertex_color = self.get_layer_color('guide')  # Sea green
                
                for vertex in [p1, p2]:
                    vertex_key = (round(vertex.x, 1), round(vertex.y, 1))
                    if vertex_key not in placed_vertices:
                        self.dwg.add(self.dwg.circle(
                            center=vertex.to_tuple(),
                            r=vertex_radius,
                            fill=vertex_color,
                            stroke='none'
                        ))
                        placed_vertices.add(vertex_key)
    
    def _enforce_symmetry(self, requested_n: int) -> int:
        """
        Enforce symmetry rules - return compatible subdivision.
        
        STRICT RULE: If self.n_fold=4, NEVER return 6 or any non-4-multiple.
        """
        if SymmetryEnforcer.is_subdivision_compatible(self.n_fold, requested_n):
            return requested_n
        
        # Return the base symmetry if requested is incompatible
        return self.n_fold
    
    @staticmethod
    def get_framework_constraints():
        """
        FRAMEWORK MUTUALLY EXCLUSIVE CHECK:
        Define which frameworks are strictly bound to specific symmetry types.
        
        This prevents geometric "hallucination" when incompatible parameters
        are requested (e.g., Flower of Life with 8-fold symmetry).
        """
        return {
            # Strictly 6-fold (hexagonal) frameworks
            'flower_of_life': {'required_symmetry': 6, 'substitute_8fold': 'eight_petal_lotus'},
            'seed_of_life': {'required_symmetry': 6, 'substitute_8fold': 'eight_petal_lotus'},
            'metatron': {'required_symmetry': 6, 'substitute_8fold': 'sri_yantra'},
            
            # Flexible frameworks (can adapt to any n-fold)
            'nested_mandala': {'required_symmetry': None},
            'golden_spiral': {'required_symmetry': None},
            'vesica_piscis': {'required_symmetry': 2},
            'yin_yang': {'required_symmetry': 2},
            'sri_yantra': {'required_symmetry': None},
            'torus_knot': {'required_symmetry': None},
            'sigil_hexagonal': {'required_symmetry': 6},
            'sigil_core_reference': {'required_symmetry': None},
        }
    
    def validate_framework_symmetry(self, framework: str, requested_symmetry: int) -> tuple:
        """
        OVERRIDE HIERARCHY:
        Validate and resolve conflicts between framework and symmetry.
        
        Logic:
        - If Framework == 'flower_of_life', force Symmetry = 6
        - If user requests Symmetry = 8 with a 6-fold framework, substitute framework
        
        Returns:
            tuple: (resolved_framework, resolved_symmetry, warning_message)
        """
        constraints = self.get_framework_constraints()
        constraint = constraints.get(framework, {'required_symmetry': None})
        required_sym = constraint.get('required_symmetry')
        
        if required_sym is None:
            # Framework is flexible, use requested symmetry
            return framework, requested_symmetry, None
        
        if requested_symmetry == required_sym:
            # Compatible
            return framework, requested_symmetry, None
        
        # CONFLICT DETECTED
        if requested_symmetry == 8 and required_sym == 6:
            # 8-fold requested with 6-fold framework
            substitute = constraint.get('substitute_8fold', 'nested_mandala')
            warning = f"'{framework}' requires 6-fold symmetry. Substituting with '{substitute}' for 8-fold."
            return substitute, 8, warning
        
        # Force the framework's required symmetry
        warning = f"'{framework}' requires {required_sym}-fold symmetry. Overriding to {required_sym}-fold."
        return framework, required_sym, warning
    
    def _add_mirrored_circle(self, center: Point, radius: float, 
                             stroke: str = None, stroke_width: float = None,
                             fill: str = 'none', fill_opacity: float = 1.0):
        """
        THE HERMETIC MIRROR RULE: Enforce 4-quadrant bilateral symmetry.
        
        "As above, so below; as below, so above."
        
        Any object placed in one quadrant (+x, +y) must be instantiated as an
        identical instance in all other quadrants:
        - (-x, +y) → Mirror across Y axis
        - (+x, -y) → Mirror across X axis  
        - (-x, -y) → Mirror across both axes (180° rotation)
        
        This ensures TRUE 4-fold bilateral symmetry as per Hermetic Law of Correspondence.
        """
        if not self.dwg:
            return
        
        stroke = stroke or self.colors['primary']
        stroke_width = stroke_width or STROKE_SECONDARY
        
        # Get relative position from center
        rel_x = center.x - self.center.x
        rel_y = center.y - self.center.y
        distance = math.sqrt(rel_x**2 + rel_y**2)
        
        # If at center, just add one circle
        if distance < VERTEX_SNAP_TOLERANCE:
            self.dwg.add(self.dwg.circle(
                center=center.to_tuple(),
                r=radius,
                stroke=stroke,
                stroke_width=stroke_width,
                fill=fill,
                fill_opacity=fill_opacity
            ))
            self.placed_elements.add((round(center.x, 2), round(center.y, 2)))
            return
        
        # HERMETIC LAW OF CORRESPONDENCE: Get all 4 quadrant positions
        # This ensures perfect bilateral symmetry across both X and Y axes
        quadrant_points = self.hermetic_mirror.get_unique_points(center)
        
        # Add circles at all unique quadrant positions
        for pt in quadrant_points:
            key = (round(pt.x, 2), round(pt.y, 2))
            if key not in self.placed_elements:
                self.dwg.add(self.dwg.circle(
                    center=pt.to_tuple(),
                    r=radius,
                    stroke=stroke,
                    stroke_width=stroke_width,
                    fill=fill,
                    fill_opacity=fill_opacity
                ))
                self.placed_elements.add(key)
    
    def _add_mirrored_line(self, p1: Point, p2: Point,
                          stroke: str = None, stroke_width: float = None,
                          add_vertex_markers: bool = None):
        """
        THE HERMETIC MIRROR RULE for lines.
        
        Enforce 4-quadrant bilateral symmetry for line elements.
        
        BLUEPRINT CONSTRAINT: In Blueprint mode, adds small vertex markers
        at line endpoints to show that every line terminates at a defined vertex.
        
        Args:
            add_vertex_markers: If True, adds small circles at endpoints.
                               Default: True in Blueprint mode, False in Sigil mode.
        """
        if not self.dwg:
            return
        
        stroke = stroke or self.colors['primary']
        stroke_width = stroke_width or STROKE_SECONDARY
        
        # Determine if we should add vertex markers
        if add_vertex_markers is None:
            add_vertex_markers = (self.output_profile == OutputProfile.BLUEPRINT)
        
        # HERMETIC LAW: Get all 4-quadrant mirrored line endpoints
        hermetic_lines = self.hermetic_mirror.mirror_line(p1, p2)
        
        # Track placed line keys and vertices to avoid duplicates
        placed_lines = set()
        placed_vertices = set()
        
        for h_p1, h_p2 in hermetic_lines:
            # Create a key for deduplication (normalized by min/max coordinates)
            line_key = (
                round(min(h_p1.x, h_p2.x), 1),
                round(min(h_p1.y, h_p2.y), 1),
                round(max(h_p1.x, h_p2.x), 1),
                round(max(h_p1.y, h_p2.y), 1)
            )
            
            if line_key not in placed_lines:
                self.dwg.add(self.dwg.line(
                    start=h_p1.to_tuple(),
                    end=h_p2.to_tuple(),
                    stroke=stroke,
                    stroke_width=stroke_width
                ))
                placed_lines.add(line_key)
                
                # BLUEPRINT CONSTRAINT: Add vertex markers at line endpoints
                # This ensures every line visually terminates at a defined vertex
                if add_vertex_markers:
                    vertex_radius = max(stroke_width * 1.5, 2.0)  # Small but visible
                    vertex_color = self.get_layer_color('guide')  # Sea green
                    
                    for vertex in [h_p1, h_p2]:
                        vertex_key = (round(vertex.x, 1), round(vertex.y, 1))
                        if vertex_key not in placed_vertices:
                            self.dwg.add(self.dwg.circle(
                                center=vertex.to_tuple(),
                                r=vertex_radius,
                                fill=vertex_color,
                                stroke='none'
                            ))
                            placed_vertices.add(vertex_key)
                            self._register_vertex(vertex)
        
    def _polar_to_cartesian(self, r: float, theta: float) -> Point:
        """Convert polar to cartesian, centered on canvas"""
        return Point(
            self.center.x + r * math.cos(theta),
            self.center.y + r * math.sin(theta)
        ).snap_to_grid()
    
    def _phi_radius(self, n: int, grow: bool = True) -> float:
        """Calculate radius using golden ratio: r_n = r_1 × φ^n"""
        if grow:
            return self.base_radius * (PHI ** n)
        return self.base_radius * (PHI_INV ** n)
    
    def _generate_hex_grid(self, radius: float, n_fold: int = 6) -> List[Point]:
        """
        Generate n-fold symmetric points on circumference.
        
        ENFORCES: The n_fold MUST be compatible with the engine's base symmetry.
        A 4-fold engine will NEVER generate 6 points.
        """
        # STRICT ENFORCEMENT: Only allow compatible subdivisions
        enforced_n = self._enforce_symmetry(n_fold)
        
        angle_step = TAU / enforced_n
        points = [self._polar_to_cartesian(radius, i * angle_step) for i in range(enforced_n)]
        
        # Register all vertices for snapping
        return self.vertex_registry.register_vertices(points)
    
    def _generate_polygon_vertices(self, radius: float, sides: int = None, 
                                    offset_angle: float = 0) -> List[Point]:
        """
        Generate vertices for a regular polygon.
        
        ENFORCES: Sides must be compatible with base symmetry.
        For n_fold=4: squares (4), octagons (8), etc.
        For n_fold=6: hexagons (6), dodecagons (12), etc.
        """
        if sides is None:
            sides = self.n_fold
        
        # Enforce compatible sides
        enforced_sides = SymmetryEnforcer.enforce_vertex_count(self.n_fold, sides)
        
        angle_step = TAU / enforced_sides
        points = []
        for i in range(enforced_sides):
            angle = i * angle_step + offset_angle
            points.append(self._polar_to_cartesian(radius, angle))
        
        # Register vertices
        return self.vertex_registry.register_vertices(points)
    
    def _snap_center_to_vertex(self, center: Point) -> Point:
        """
        Snap a pattern center to nearest registered vertex.
        
        RULE: Internal patterns (like Flower of Life circles) must snap
        their centers to vertices of the containing shape.
        """
        return self.vertex_registry.snap_center_to_vertex(center)
    
    def _calculate_arc_intersections(self, arcs: List[Arc]) -> Set[Point]:
        """Calculate all intersection points between arcs"""
        intersections = set()
        
        for i, arc1 in enumerate(arcs):
            circle1 = Circle(arc1.center, arc1.radius)
            for arc2 in arcs[i+1:]:
                circle2 = Circle(arc2.center, arc2.radius)
                result = circle1.intersect(circle2)
                if result:
                    p1, p2 = result
                    # Check if intersections are within arc bounds
                    for p in [p1, p2]:
                        intersections.add(p)
        
        return intersections
    
    def _create_duality_paths(self, r_center: float) -> Tuple[str, str]:
        """
        Create Yin-Yang duality using Boolean operations (not overlapping strokes)
        
        The "Eye" placement: circles sized at r_center / φ²
        """
        r = r_center
        r_half = r / 2
        r_eye = r / PHI_SQ  # Eye size using φ²
        
        # Yang (light) hemisphere - right side
        # Boolean: Large semicircle + small upper bulge - small lower indent
        yang_path = f'M {self.center.x:.6f},{self.center.y - r:.6f} '
        yang_path += f'A {r:.6f},{r:.6f} 0 0,1 {self.center.x:.6f},{self.center.y + r:.6f} '
        yang_path += f'A {r_half:.6f},{r_half:.6f} 0 0,0 {self.center.x:.6f},{self.center.y:.6f} '
        yang_path += f'A {r_half:.6f},{r_half:.6f} 0 0,1 {self.center.x:.6f},{self.center.y - r:.6f} Z'
        
        # Yin (dark) hemisphere - left side  
        yin_path = f'M {self.center.x:.6f},{self.center.y - r:.6f} '
        yin_path += f'A {r:.6f},{r:.6f} 0 0,0 {self.center.x:.6f},{self.center.y + r:.6f} '
        yin_path += f'A {r_half:.6f},{r_half:.6f} 0 0,1 {self.center.x:.6f},{self.center.y:.6f} '
        yin_path += f'A {r_half:.6f},{r_half:.6f} 0 0,0 {self.center.x:.6f},{self.center.y - r:.6f} Z'
        
        return yang_path, yin_path, r_eye
    
    def _add_closed_path(
        self,
        path_data: str,
        stroke: str = None,
        stroke_width: float = None,
        fill: str = 'none',
        fill_opacity: float = 1.0,
        group: svgwrite.container.Group = None
    ):
        """Add a closed path with proper styling"""
        stroke = stroke or self.colors['primary']
        stroke_width = stroke_width or STROKE_PRIMARY
        
        elem = self.dwg.path(
            d=path_data,
            stroke=stroke,
            stroke_width=stroke_width,
            fill=fill,
            fill_opacity=fill_opacity,
            stroke_linecap='round',
            stroke_linejoin='round'
        )
        
        if group is not None:
            group.add(elem)
        else:
            self.dwg.add(elem)
    
    def _add_circle(
        self,
        circle: Circle,
        stroke: str = None,
        stroke_width: float = None,
        fill: str = 'none',
        is_final: bool = False
    ):
        """
        Add a circle element with proper stroke hierarchy.
        
        BOOLEAN FINALIZATION: is_final=True uses 3x stroke weight (THE SIGIL)
        is_final=False uses standard weight (construction/scaffold)
        
        COORDINATE SNAPPING: Center is registered as anchor point.
        """
        stroke = stroke or self.colors['primary']
        
        # BOOLEAN FINALIZATION: Final paths get 3x weight
        if stroke_width is None:
            stroke_width = BooleanFinalization.finalize_stroke(is_final)
        
        # COORDINATE SNAPPING: Register center as anchor
        snapped_center = self.coord_snapper.register_anchor(circle.center)
        
        # COMPOSITIONAL FRAME: Clamp to frame boundary
        if not self.frame.is_within_frame(snapped_center):
            snapped_center = self.frame.clamp_to_frame(snapped_center)
        
        self.dwg.add(self.dwg.circle(
            center=snapped_center.to_tuple(),
            r=round(circle.radius, 6),
            stroke=stroke,
            stroke_width=stroke_width,
            fill=fill
        ))
    
    def _add_line(
        self,
        p1: Point,
        p2: Point,
        stroke: str = None,
        stroke_width: float = None,
        is_final: bool = False,
        add_vertex_markers: bool = None
    ):
        """
        Add a line between two vertices with perfect snapping.
        
        BOOLEAN FINALIZATION: is_final=True uses 3x stroke weight
        COORDINATE SNAPPING: Both endpoints snapped to anchors
        
        BLUEPRINT CONSTRAINT: In Blueprint mode, adds vertex markers at endpoints
        to ensure every line visually terminates at a defined mathematical vertex.
        """
        # COORDINATE SNAPPING: Force exact vertex alignment
        snapped_p1 = self.coord_snapper.snap_to_anchor(p1)
        snapped_p2 = self.coord_snapper.snap_to_anchor(p2)
        
        # Register vertices
        self.vertices.add(snapped_p1.snap_to_grid())
        self.vertices.add(snapped_p2.snap_to_grid())
        
        stroke = stroke or self.colors['secondary']
        
        # BOOLEAN FINALIZATION
        if stroke_width is None:
            stroke_width = StrokeHierarchy.finalize_stroke(is_final)
        
        self.dwg.add(self.dwg.line(
            start=snapped_p1.to_tuple(),
            end=snapped_p2.to_tuple(),
            stroke=stroke,
            stroke_width=stroke_width,
            stroke_linecap='round'
        ))
        
        # BLUEPRINT CONSTRAINT: Add vertex markers at line endpoints
        if add_vertex_markers is None:
            add_vertex_markers = (self.output_profile == OutputProfile.BLUEPRINT)
        
        if add_vertex_markers:
            vertex_radius = max(stroke_width * 1.5, 2.0)
            vertex_color = self.get_layer_color('guide')  # Sea green
            
            for vertex in [snapped_p1, snapped_p2]:
                self._register_vertex(vertex)
                self.dwg.add(self.dwg.circle(
                    center=vertex.to_tuple(),
                    r=vertex_radius,
                    fill=vertex_color,
                    stroke='none'
                ))
    
    def _add_arc_tangent_to_vertex(
        self,
        arc_center: Point,
        arc_radius: float,
        target_vertex: Point,
        stroke: str = None,
        stroke_width: float = None,
        is_final: bool = True
    ):
        """
        Add an arc that is EXACTLY tangent to a vertex.
        
        THE TANGENCY RULE: No 1-pixel gaps allowed.
        The arc endpoint is forced to align with the target vertex.
        """
        # Calculate the angle from arc center to target vertex
        angle = arc_center.angle_to(target_vertex)
        
        # The tangent point on the arc
        tangent_point = Point(
            arc_center.x + arc_radius * math.cos(angle),
            arc_center.y + arc_radius * math.sin(angle)
        )
        
        # FORCE ALIGNMENT: Use the target vertex, not the calculated point
        aligned_point = self.coord_snapper.force_vertex_alignment(tangent_point, target_vertex)
        
        # Register both points
        self.coord_snapper.register_anchor(arc_center)
        self.coord_snapper.register_anchor(aligned_point)
        
        return aligned_point
    
    def _polar_array(self, element_func, n_fold: int = 6):
        """
        Generate element using polar array - draw 1/n, rotate-clone the rest
        This ensures perfect symmetry as only one wedge needs to be correct
        """
        group = self.dwg.g()
        
        # Create the base element
        base_group = self.dwg.g()
        element_func(base_group)
        group.add(base_group)
        
        # Rotate-clone for remaining segments
        angle_step = 360 / n_fold
        for i in range(1, n_fold):
            clone = self.dwg.g(transform=f'rotate({i * angle_step}, {self.center.x}, {self.center.y})')
            element_func(clone)
            group.add(clone)
        
        self.dwg.add(group)
    
    def create_svg(self, background: bool = True) -> svgwrite.Drawing:
        """Initialize SVG drawing"""
        self.dwg = svgwrite.Drawing(
            size=(f'{self.canvas_size}px', f'{self.canvas_size}px'),
            viewBox=f'0 0 {self.canvas_size} {self.canvas_size}'
        )
        
        if background:
            self.dwg.add(self.dwg.rect(
                insert=(0, 0),
                size=(self.canvas_size, self.canvas_size),
                fill=self.colors['background']
            ))
        
        return self.dwg
    
    # ============== PHASE A: THE GOLDEN SEED (Foundation) ==============
    
    def generate_sigil_hexagonal(self, n_fold: int = 6) -> svgwrite.Drawing:
        """
        Generate Sigil-Core using precise mathematical construction:
        
        Mathematical Blueprint (The "Seed"):
        - Center Radius (r) = base_radius (set to 100 units conceptually)
        - Golden Ratio Factor (φ) = 1.618
        - Outer Boundary (R) = r × φ = 161.8
        - Duality "Eyes" = r / φ² ≈ 38.2
        
        Phase A: Golden Seed
        - Define r_center (inner duality radius)  
        - Calculate R = r_center × φ (outer boundary)
        - Establish hex-grid at 60° intervals
        
        Phase B: Sigil Weaving  
        - Draw radial lines from outer boundary to inner boundary
        - All lines use L (Line) commands only - no organic curves
        - Lines must meet at vertices or loop back (no "stops")
        
        Phase C: Duality Filter
        - Apply binary fill using Boolean M/A commands
        - Place "eye" circles at r_center / φ² (precise, not organic)
        - High contrast: #000000 on #FFFFFF only
        
        Constraint: Remove any line shorter than 1/10th of total width
        
        STROKE HIERARCHY:
        - Ghost scaffolding: SCAFFOLDING (barely visible)
        - Outer boundary: PRIMARY (containment silhouette)
        - Duality paths: PRIMARY (main symbol)
        - Radial spokes: SECONDARY (nested geometry)
        """
        self.create_svg()
        
        # Mathematical constants for this sigil (reference SVG uses r=100)
        # Scale to our canvas
        scale_factor = self.canvas_size / 500  # Reference uses 500x500 viewBox
        r = 100 * scale_factor  # Center radius
        R = r * PHI  # Outer boundary: r × φ = 161.8 scaled
        r_eye = r / PHI_SQ  # Eye size: r / φ² ≈ 38.2 scaled (reference uses 14.6)
        r_eye_actual = 14.6 * scale_factor  # From reference SVG (visually balanced)
        
        min_line_length = self.canvas_size / 10  # Remove lines shorter than 1/10th width
        
        # --- GHOST SCAFFOLDING (10% opacity Flower of Life grid) ---
        # Uses SCAFFOLDING stroke weight
        ghost_group = self.dwg.g(opacity=0.1)
        ghost_r = r * PHI_INV_SQ
        scaffolding_weight = self.get_stroke_weight('scaffolding')
        for i in range(6):
            angle = i * TAU / 6
            cx = self.center.x + ghost_r * math.cos(angle)
            cy = self.center.y + ghost_r * math.sin(angle)
            ghost_group.add(self.dwg.circle(
                center=(cx, cy),
                r=ghost_r,
                stroke=self.colors['secondary'],
                stroke_width=scaffolding_weight,
                fill='none'
            ))
        ghost_group.add(self.dwg.circle(
            center=self.center.to_tuple(),
            r=ghost_r,
            stroke=self.colors['secondary'],
            stroke_width=scaffolding_weight,
            fill='none'
        ))
        self.dwg.add(ghost_group)
        
        # --- OUTER BOUNDARY CIRCLE (R = r × φ) ---
        # Uses PRIMARY stroke weight (containment silhouette)
        self._add_circle(
            Circle(self.center, R),
            stroke=self.colors['primary'],
            stroke_width=self.get_stroke_weight('boundary')
        )
        
        # --- DUALITY CENTER (Yin-Yang using Boolean paths) ---
        # This is the core of the sigil - high contrast #000000/#FFFFFF
        # Uses PRIMARY stroke weight (main symbol)
        duality_weight = self.get_stroke_weight('duality')
        
        # Yang (white) half - right side using Arc commands
        # M 0,-r A r/2,r/2 0 0 1 0,0 A r/2,r/2 0 0 0 0,r A r,r 0 0 0 0,-r
        yang_path = (
            f'M {self.center.x:.6f},{self.center.y - r:.6f} '
            f'A {r/2:.6f},{r/2:.6f} 0 0 1 {self.center.x:.6f},{self.center.y:.6f} '
            f'A {r/2:.6f},{r/2:.6f} 0 0 0 {self.center.x:.6f},{self.center.y + r:.6f} '
            f'A {r:.6f},{r:.6f} 0 0 0 {self.center.x:.6f},{self.center.y - r:.6f}'
        )
        
        # Yin (black) half - left side using Arc commands  
        # M 0,-r A r,r 0 0 1 0,r A r/2,r/2 0 0 1 0,0 A r/2,r/2 0 0 0 0,-r
        yin_path = (
            f'M {self.center.x:.6f},{self.center.y - r:.6f} '
            f'A {r:.6f},{r:.6f} 0 0 1 {self.center.x:.6f},{self.center.y + r:.6f} '
            f'A {r/2:.6f},{r/2:.6f} 0 0 1 {self.center.x:.6f},{self.center.y:.6f} '
            f'A {r/2:.6f},{r/2:.6f} 0 0 0 {self.center.x:.6f},{self.center.y - r:.6f}'
        )
        
        # High contrast fills: #000000 (black) and #FFFFFF (white)
        self._add_closed_path(yin_path, stroke='none', fill='#000000')
        self._add_closed_path(yang_path, stroke='none', fill='none', stroke_width=duality_weight)
        
        # Duality outline (stroke only, no fill on white half to show through)
        self._add_closed_path(
            f'M {self.center.x:.6f},{self.center.y - r:.6f} '
            f'A {r/2:.6f},{r/2:.6f} 0 0 1 {self.center.x:.6f},{self.center.y:.6f} '
            f'A {r/2:.6f},{r/2:.6f} 0 0 0 {self.center.x:.6f},{self.center.y + r:.6f} '
            f'A {r:.6f},{r:.6f} 0 0 0 {self.center.x:.6f},{self.center.y - r:.6f}',
            stroke='#000000', stroke_width=duality_weight, fill='none'
        )
        
        # --- DUALITY EYES (BLUEPRINT CONSTRAINT: Must use RadialArray) ---
        # In Blueprint mode, eyes are placed via 2-fold RadialArray
        # In Sigil mode, manual placement is allowed
        if self.output_profile == OutputProfile.BLUEPRINT:
            # BLUEPRINT CONSTRAINT: Use RadialArray for eye placement
            self._add_radial_array_eyes(
                distance=r/2, 
                eye_radius=r_eye_actual,
                fill_colors=['#FFFFFF', '#000000'],
                offset_angle=-TAU/4  # Top/bottom placement
            )
        else:
            # Sigil mode: Direct placement
            eye_top = Point(self.center.x, self.center.y - r/2)
            eye_bottom = Point(self.center.x, self.center.y + r/2)
            
            # Top eye (white in black half)
            self.dwg.add(self.dwg.circle(
                center=eye_top.to_tuple(),
                r=r_eye_actual,
                stroke='none',
                fill='#FFFFFF'
            ))
            
            # Bottom eye (black in white half)
            self.dwg.add(self.dwg.circle(
                center=eye_bottom.to_tuple(),
                r=r_eye_actual,
                stroke='none', 
                fill='#000000'
            ))
        
        # --- RADIAL SPOKES (BLUEPRINT CONSTRAINT: Must use RadialArray) ---
        # Lines from outer boundary (R) to inner boundary (r)
        if self.output_profile == OutputProfile.BLUEPRINT:
            # BLUEPRINT CONSTRAINT: Use RadialArray for vertex-constrained lines
            self._add_radial_array_lines(
                inner_radius=r,
                outer_radius=R,
                start_angle=-TAU/4,  # Start from top
                layer_type='construction'
            )
        else:
            # Sigil mode: Direct placement with L commands
            spoke_weight = self.get_stroke_weight('nested')
            spoke_group = self.dwg.g(
                stroke='#000000',
                stroke_width=spoke_weight,
                fill='none'
            )
            
            for i in range(n_fold):
                angle = i * TAU / n_fold - TAU / 4  # Start from top (rotate -90°)
                
                # Calculate start (at R) and end (at r) points
                start_x = self.center.x + R * math.cos(angle)
                start_y = self.center.y + R * math.sin(angle)
                end_x = self.center.x + r * math.cos(angle)
                end_y = self.center.y + r * math.sin(angle)
                
                # Check line length (must be >= 1/10th of canvas width)
                line_length = math.sqrt((end_x - start_x)**2 + (end_y - start_y)**2)
                if line_length >= min_line_length:
                    path_data = f'M {start_x:.6f},{start_y:.6f} L {end_x:.6f},{end_y:.6f}'
                    spoke_group.add(self.dwg.path(
                        d=path_data,
                        stroke='#000000',
                        stroke_width=spoke_weight,
                        fill='none',
                        stroke_linecap='round'
                    ))
            
            self.dwg.add(spoke_group)
        
        return self.dwg
    
    def generate_sigil_core_reference(self) -> svgwrite.Drawing:
        """
        Generate the EXACT reference SVG provided by user.
        This is the "ideal output" training example.
        
        Mathematical Blueprint:
        - Center Radius (r) = 100 units
        - φ = 1.618
        - Outer Boundary (R) = 100 × 1.618 = 161.8
        - Duality Eyes = r / φ² ≈ 38.2, but using 14.6 for visual balance
        """
        self.create_svg(background=True)
        
        # Override background to white for high contrast
        self.dwg.elements[0].attribs['fill'] = '#FFFFFF'
        
        # Scale factor (reference uses 500x500 centered at 250,250)
        scale = self.canvas_size / 500
        cx, cy = self.center.x, self.center.y
        
        # Constants from reference (scaled)
        r = 100 * scale  # Center radius  
        R = 161.8 * scale  # Outer boundary
        r_half = 50 * scale  # r/2 for S-curves
        r_eye = 14.6 * scale  # Eye radius
        
        # Create main group centered at canvas center
        main_group = self.dwg.g()
        
        # 1. Outer boundary circle at R = 161.8
        main_group.add(self.dwg.circle(
            center=(cx, cy),
            r=R,
            fill='none',
            stroke='#000000',
            stroke_width=2 * scale
        ))
        
        # 2. Yang (black filled) half - the S-curve filled path
        # M 0,-100 A 50,50 0 0 1 0,0 A 50,50 0 0 0 0,100 A 100,100 0 0 0 0,-100
        yang_filled_path = (
            f'M {cx},{cy - r} '
            f'A {r_half},{r_half} 0 0 1 {cx},{cy} '
            f'A {r_half},{r_half} 0 0 0 {cx},{cy + r} '
            f'A {r},{r} 0 0 0 {cx},{cy - r}'
        )
        main_group.add(self.dwg.path(
            d=yang_filled_path,
            fill='#000000'
        ))
        
        # 3. Yin (stroke only) outline - the other S-curve
        # M 0,-100 A 100,100 0 0 1 0,100 A 50,50 0 0 1 0,0 A 50,50 0 0 0 0,-100
        yin_stroke_path = (
            f'M {cx},{cy - r} '
            f'A {r},{r} 0 0 1 {cx},{cy + r} '
            f'A {r_half},{r_half} 0 0 1 {cx},{cy} '
            f'A {r_half},{r_half} 0 0 0 {cx},{cy - r}'
        )
        main_group.add(self.dwg.path(
            d=yin_stroke_path,
            fill='none',
            stroke='#000000',
            stroke_width=3 * scale
        ))
        
        # 4. Eyes - white in black half (top), black in white half (bottom)
        # Top eye at (0, -50) -> white
        main_group.add(self.dwg.circle(
            center=(cx, cy - r_half),
            r=r_eye,
            fill='#FFFFFF'
        ))
        # Bottom eye at (0, 50) -> black  
        main_group.add(self.dwg.circle(
            center=(cx, cy + r_half),
            r=r_eye,
            fill='#000000'
        ))
        
        # 5. Radial spokes (6-fold at 60° intervals)
        # Lines from R to r (outer to inner)
        spokes_group = self.dwg.g(
            stroke='#000000',
            stroke_width=1.5 * scale,
            fill='none'
        )
        
        for i in range(6):
            angle = i * 60  # degrees: 0, 60, 120, 180, 240, 300
            angle_rad = math.radians(angle - 90)  # Start from top
            
            # Start at R (161.8), end at r (100)
            start_x = cx + R * math.cos(angle_rad)
            start_y = cy + R * math.sin(angle_rad)
            end_x = cx + r * math.cos(angle_rad)
            end_y = cy + r * math.sin(angle_rad)
            
            spokes_group.add(self.dwg.path(
                d=f'M {start_x},{start_y} L {end_x},{end_y}'
            ))
        
        main_group.add(spokes_group)
        self.dwg.add(main_group)
        
        return self.dwg
    
    def _add_petal_arc(self, center: Point, p1: Point, p2: Point, radius: float):
        """Add a petal-shaped arc between two points using A (Arc) command only"""
        angle1 = center.angle_to(p1)
        angle2 = center.angle_to(p2)
        
        # Ensure we go the short way
        if angle2 < angle1:
            angle2 += TAU
        if angle2 - angle1 > math.pi:
            angle1, angle2 = angle2, angle1 + TAU
        
        start = Point(center.x + radius * math.cos(angle1), center.y + radius * math.sin(angle1))
        end = Point(center.x + radius * math.cos(angle2), center.y + radius * math.sin(angle2))
        
        # Using A (Arc) command only - no organic curves
        # Petal arcs use SECONDARY stroke weight (nested geometry)
        path = f'M {start.x:.6f},{start.y:.6f} A {radius:.6f},{radius:.6f} 0 0,1 {end.x:.6f},{end.y:.6f}'
        self._add_closed_path(path, stroke=self.colors['primary'], 
                             stroke_width=self.get_stroke_weight('petal'), fill='none')
    
    # ============== NESTED MANDALA (Complex Layered Geometry) ==============
    
    def generate_nested_mandala(self, layers: int = 5, n_fold: int = 8) -> svgwrite.Drawing:
        """
        Generate nested mandala with φ-based layer progression.
        Each layer's radius = previous × φ or previous / φ
        
        COMPOSITIONAL FRAME: All layers stay within the frame boundary.
        ENFORCES: n_fold dictates ALL internal subdivisions.
        If n_fold=4, uses squares/octagons. If n_fold=6, uses hexagons/12-gons.
        
        POLAR GEOMETRY FIX (v3.4):
        - Uses TRUE n-fold polar symmetry, NOT bilateral XY mirroring
        - For 6-fold: creates exactly 6 secondary circles, not 4
        - All lines extend to boundary intersections, not arbitrary endpoints
        """
        self.create_svg()
        
        # STRICT ENFORCEMENT: Use engine's n_fold, not passed parameter
        enforced_n = self._enforce_symmetry(n_fold)
        angle_step = TAU / enforced_n
        
        # COMPOSITIONAL FRAME: Calculate max layer radius to stay within frame
        max_radius = self.frame.safe_radius  # Use safe radius, not bleed
        
        # Update polar geometry with correct boundary
        self.polar_geometry = PolarGeometry(self.center, enforced_n, max_radius)
        
        # Limit layers to prevent overflow
        max_layers = min(layers, 4)  # Limit to 4 layers to stay within frame
        
        # Generate layers from inside out using φ progression
        for layer in range(max_layers):
            # Layer radius using golden ratio, but clamped to frame
            if layer == 0:
                r = self.base_radius * PHI_INV_SQ
            else:
                r = self.base_radius * PHI_INV_SQ * (PHI ** layer)
            
            # COMPOSITIONAL FRAME: Clamp radius to stay within bounds
            r = min(r, max_radius * 0.9)
            
            # Skip layer if it would be too large
            if r > max_radius:
                continue
            
            # Alternate between circle and polygon layers
            if layer % 2 == 0:
                # Circle layer - centered circles don't need mirroring
                is_key_layer = layer == 0 or layer == max_layers - 1
                self._add_circle(
                    Circle(self.center, r),
                    stroke=self.colors['primary'] if layer % 3 != 0 else self.colors['accent'],
                    stroke_width=self.get_stroke_weight('boundary' if is_key_layer else 'nested'),
                    is_final=is_key_layer
                )
                
                # POLAR ARRAY OVERRIDE: Add petal circles using TRUE n-fold polar placement
                # NOT bilateral mirroring - this fixes the "4 circles instead of 6" bug
                petal_r = r * PHI_INV / 2
                petal_distance = r  # Petals centered on the layer radius
                
                # Only add petals if they stay within frame
                if petal_distance + petal_r <= max_radius:
                    self._add_polar_circles(
                        distance=petal_distance,
                        circle_radius=petal_r,
                        start_angle=angle_step / 2,  # Offset by half-step for visual balance
                        layer_type='secondary'
                    )
            else:
                # Polygon layer - generate vertices with n-fold symmetry
                layer_vertices = self._generate_polygon_vertices(r, enforced_n)
                points = layer_vertices
                
                # Connect to form polygon (naturally symmetric)
                path_data = f'M {points[0].x:.6f},{points[0].y:.6f} '
                for p in points[1:]:
                    path_data += f'L {p.x:.6f},{p.y:.6f} '
                path_data += 'Z'
                
                self._add_closed_path(
                    path_data,
                    stroke=self.colors['accent'],
                    stroke_width=self.get_stroke_weight('nested'),
                    fill='none'
                )
                
                # INTERSECTION RAY RULE: Add star connections that extend to boundary
                # Lines terminate at boundary circle, not arbitrary floating points
                skip = 2 if enforced_n <= 6 else 3
                
                for i in range(enforced_n):
                    angle1 = i * angle_step
                    angle2 = ((i + skip) % enforced_n) * angle_step
                    
                    p1 = self._polar_to_cartesian(r, angle1)
                    p2 = self._polar_to_cartesian(r, angle2)
                    
                    # INTERSECTION RAY RULE: Extend to boundary
                    if self.output_profile == OutputProfile.BLUEPRINT:
                        # Extend line endpoints to boundary
                        ext_p1, ext_p2 = self._extend_line_to_boundary(p1, p2)
                        
                        stroke = self.get_layer_color('construction')
                        stroke_width = self.get_stroke_weight('construction')
                        
                        self.dwg.add(self.dwg.line(
                            start=ext_p1.to_tuple(),
                            end=ext_p2.to_tuple(),
                            stroke=stroke,
                            stroke_width=stroke_width
                        ))
                        
                        # Add vertex markers at line endpoints
                        vertex_radius = max(stroke_width * 1.5, 2.0)
                        vertex_color = self.get_layer_color('guide')
                        for vertex in [ext_p1, ext_p2]:
                            self.dwg.add(self.dwg.circle(
                                center=vertex.to_tuple(),
                                r=vertex_radius,
                                fill=vertex_color,
                                stroke='none'
                            ))
                    else:
                        # Sigil mode: direct placement
                        self._add_line(p1, p2, stroke=self.colors['secondary'], 
                                       stroke_width=self.get_stroke_weight('construction'),
                                       add_vertex_markers=False)
        
        # Outer boundary - stay within compositional frame (PRIMARY weight)
        outer_r = min(self.base_radius * PHI, max_radius)
        self._add_circle(
            Circle(self.center, outer_r), 
            stroke=self.colors['accent'], 
            stroke_width=self.get_stroke_weight('boundary'),
            is_final=True
        )
        
        return self.dwg
    
    # ============== SEED OF LIFE (φ-based 7 circles) ==============
    
    def generate_seed_of_life(self, n_fold: int = 6) -> svgwrite.Drawing:
        """
        Seed of Life: 7 circles (1 central + n at φ ratio spacing)
        All circles same radius, centers at distance r from origin.
        
        HERMETIC LAW: All peripheral circles are placed with 4-quadrant
        bilateral symmetry, then additional radial copies fill out n-fold pattern.
        
        STROKE HIERARCHY:
        - Central circle: PRIMARY (the core symbol)
        - Peripheral circles: SECONDARY (nested geometry)
        - Boundary: PRIMARY (containment silhouette)
        """
        self.create_svg()
        
        # Reset placed elements tracking
        self.placed_elements = set()
        
        # Enforce symmetry
        n_fold = self._enforce_symmetry(n_fold)
        
        r = self.base_radius * PHI_INV  # Circle radius
        
        # Central circle (PRIMARY weight) - center is always valid
        self._add_circle(
            Circle(self.center, r),
            stroke=self.colors['accent'],
            stroke_width=self.get_stroke_weight('primary')
        )
        self.placed_elements.add((round(self.center.x, 2), round(self.center.y, 2)))
        
        # HERMETIC PLACEMENT: Place circles in first quadrant only
        # Use -45° offset to stay off axes and get full 4-quadrant mirroring
        angle_offset = -TAU / 8  # -45°
        angle_step = TAU / n_fold
        angles_per_quadrant = max(1, n_fold // 4)
        
        for i in range(angles_per_quadrant):
            angle = angle_offset + i * angle_step
            
            # Only use angles in Q1 (cos > 0, sin < 0)
            if math.cos(angle) <= 0 or math.sin(angle) >= 0:
                continue
            
            circle_center = self._polar_to_cartesian(r, angle)
            
            # Use mirrored circle for 4-quadrant symmetry (SECONDARY weight)
            self._add_mirrored_circle(
                circle_center, r,
                stroke=self.colors['primary'],
                stroke_width=self.get_stroke_weight('nested')
            )
        
        # Outer boundary at φ ratio (PRIMARY weight - containment)
        self._add_circle(
            Circle(self.center, r * PHI),
            stroke=self.colors['accent'],
            stroke_width=self.get_stroke_weight('boundary')
        )
        
        return self.dwg
    
    # ============== FLOWER OF LIFE (Expanded Seed) ==============
    
    def generate_flower_of_life(self, rings: int = 3) -> svgwrite.Drawing:
        """
        Flower of Life: Expanded from Seed using φ-based ring progression.
        
        FRAMEWORK CONSTRAINT (v3.5):
        - Flower of Life MUST use 6-fold symmetry (hexagonal geometry)
        - If 8-fold is requested, framework is substituted with 'eight_petal_lotus'
        
        STRICT 8-FOLD POLAR ARRAY:
        - 8-fold uses 45° increments, NOT 90° Cartesian mirroring
        
        BOUNDING BOX FIX:
        - Circles are placed only if center + radius <= boundary
        
        SIGIL MODE (v4.0):
        - Uses solid fills instead of wireframes
        - Reduced element count (max 2 rings)
        - Central anchor for visual hierarchy
        - Pass the "squint test" at any scale
        """
        self.create_svg()
        
        # Reset placed elements tracking
        self.placed_elements = set()
        
        # FRAMEWORK MUTUALLY EXCLUSIVE CHECK:
        # Flower of Life requires 6-fold symmetry
        n_fold = 6  # FORCE 6-fold for Flower of Life
        
        # Update polar geometry for proper n-fold
        self.polar_geometry = PolarGeometry(self.center, n_fold, self.frame.safe_radius)
        
        base_angle = TAU / n_fold  # 60° for 6-fold
        
        # SIGIL MODE: Simplified logo with fills
        if self.output_profile == OutputProfile.SIGIL:
            return self._generate_flower_of_life_sigil(n_fold, base_angle)
        
        # BLUEPRINT MODE: Full wireframe complexity
        return self._generate_flower_of_life_blueprint(rings, n_fold, base_angle)
    
    def _generate_flower_of_life_sigil(self, n_fold: int, base_angle: float) -> svgwrite.Drawing:
        """
        SIGIL MODE: True Seed/Flower of Life as a clean logo.
        
        PATH DELETION PROTOCOL:
        - Fill ONLY the vesica piscis regions (overlapping petal shapes)
        - DELETE ALL STROKES - stroke="none" on every element
        - Result: Clean silhouette relying entirely on fill boundaries
        
        TRUE PETAL TARGETING RULE:
        - Primary petals are regions formed by intersection of exactly TWO circles
        - Fill the overlapping lens regions where ADJACENT outer circles meet
        - Position outer circles at d > r so petals don't pass through center
        - Center becomes natural negative space (no mask needed)
        
        GEOMETRY (Sigil-Optimized):
        - Outer circles positioned at distance d = r * 1.15 from center
        - This creates petals that DON'T pass through the canvas center
        - The 6 petals point inward toward center but don't touch
        - Natural hexagonal void at center
        """
        r = self.base_radius * 0.35  # Circle radius
        d = r * 1.15  # Distance to outer circle centers (> r for center void)
        
        # Colors for solid fills
        fill_primary = self.colors.get('accent', '#ffd700')  # Gold for petals
        background = self.colors.get('background', '#0a0a0f')
        
        # === LAYER 1: Background ===
        # Solid background circle - NO STROKE
        self.dwg.add(self.dwg.circle(
            center=self.center.to_tuple(),
            r=self.frame.safe_radius,
            fill=background,
            stroke='none'
        ))
        
        # === LAYER 2: Six TRUE Vesica Piscis Petals (Outer-to-Outer) ===
        # These are the PRIMARY petal shapes where ADJACENT outer circles overlap
        # With d > r, these petals DON'T pass through the canvas center
        # The center naturally remains as negative space (no mask needed)
        # 
        # PATH DELETION: fill only, stroke='none'
        
        for i in range(n_fold):
            angle1 = i * base_angle
            angle2 = ((i + 1) % n_fold) * base_angle
            
            # Two adjacent outer circle centers (at distance d from canvas center)
            c1 = Point(
                self.center.x + d * math.cos(angle1),
                self.center.y + d * math.sin(angle1)
            )
            c2 = Point(
                self.center.x + d * math.cos(angle2),
                self.center.y + d * math.sin(angle2)
            )
            
            # Create vesica piscis between ADJACENT outer circles
            # With d > r, the intersection doesn't include the canvas center
            lens_path = self._create_vesica_piscis_path(c1, r, c2, r)
            
            if lens_path:
                self.dwg.add(self.dwg.path(
                    d=lens_path,
                    fill=fill_primary,
                    stroke='none'  # PATH DELETION PROTOCOL
                ))
        
        # === NO VOID MASK NEEDED ===
        # With d > r, the petals naturally leave the center as negative space
        
        # === NO STROKE LAYERS ===
        # PATH DELETION PROTOCOL: No circle outlines, no wireframes
        # The sigil relies entirely on the fill boundaries
        
        # === LAYER 3: Outer Boundary Ring (filled, not stroked) ===
        # Add a thin filled ring at the outer boundary for framing
        outer_r = d + r * 1.1
        inner_r = d + r * 1.0
        ring_path = self._create_ring_path(self.center, outer_r, inner_r)
        self.dwg.add(self.dwg.path(
            d=ring_path,
            fill=fill_primary,
            stroke='none',
            fill_rule='evenodd'
        ))
        
        return self.dwg
    
    def _create_curved_hexagon_void(self, r: float, n_fold: int, base_angle: float) -> str:
        """
        Create a curved hexagonal path at the center for the Flower of Life void.
        
        The void is bounded by 6 arcs from the outer circles.
        Each outer circle passes through the center (512, 512).
        The arcs connect to form a curved hexagon that creates negative space.
        
        The size of the void is controlled by void_factor - how far along each
        outer circle arc we draw from the center.
        """
        # Calculate arc points for the curved hexagon
        # Each arc goes from the center toward the next outer circle
        # We use a fraction of the full arc to control void size
        
        void_factor = 0.65  # Controls size of void (0.65 = larger void for better visual balance)
        
        # Calculate the 6 points around the void
        # Each point is on an outer circle, offset from center
        void_points = []
        for i in range(n_fold):
            angle = i * base_angle
            # Outer circle center
            oc_x = self.center.x + r * math.cos(angle)
            oc_y = self.center.y + r * math.sin(angle)
            
            # Direction from outer circle center toward canvas center
            dx = self.center.x - oc_x
            dy = self.center.y - oc_y
            d = math.sqrt(dx*dx + dy*dy)
            dx /= d
            dy /= d
            
            # Point on outer circle, partway between center and "top" of the arc
            # We rotate around the outer circle center
            # The point where outer circle meets center is at angle pointing to center
            angle_to_center = math.atan2(self.center.y - oc_y, self.center.x - oc_x)
            
            # Offset by void_factor * 60° to create the hexagon vertex
            offset_angle = base_angle * void_factor
            point_angle = angle_to_center + offset_angle
            
            vx = oc_x + r * math.cos(point_angle)
            vy = oc_y + r * math.sin(point_angle)
            void_points.append((vx, vy, oc_x, oc_y))  # Include outer circle center for arc
        
        # Build the curved hexagon path
        # Start at first void point
        path = f'M {void_points[0][0]:.4f},{void_points[0][1]:.4f} '
        
        # For each edge, draw an arc from current point to next point
        # The arc is along the NEXT outer circle (counter-clockwise arrangement)
        for i in range(n_fold):
            next_i = (i + 1) % n_fold
            
            # End point is the next void point
            end_x, end_y = void_points[next_i][0], void_points[next_i][1]
            
            # The arc is part of outer circle i's arc toward center
            # Actually, we need to trace along the current outer circle
            oc_x, oc_y = void_points[i][2], void_points[i][3]
            
            # Draw arc from current point to next point along outer circle i
            # Use small arc (0) and counter-clockwise (0) sweep
            path += f'A {r:.4f},{r:.4f} 0 0,0 {end_x:.4f},{end_y:.4f} '
        
        path += 'Z'
        return path
    
    def _create_ring_path(self, center: 'Point', outer_r: float, inner_r: float) -> str:
        """
        Create a ring (annulus) as an SVG path.
        Uses two circles with fill-rule: evenodd to create the ring effect.
        """
        # Outer circle (clockwise)
        path = f'M {center.x + outer_r},{center.y} '
        path += f'A {outer_r},{outer_r} 0 1,1 {center.x - outer_r},{center.y} '
        path += f'A {outer_r},{outer_r} 0 1,1 {center.x + outer_r},{center.y} '
        
        # Inner circle (counter-clockwise to cut out)
        path += f'M {center.x + inner_r},{center.y} '
        path += f'A {inner_r},{inner_r} 0 1,0 {center.x - inner_r},{center.y} '
        path += f'A {inner_r},{inner_r} 0 1,0 {center.x + inner_r},{center.y} Z'
        
        return path
    
    def _create_vesica_piscis_path(self, c1: 'Point', r1: float, c2: 'Point', r2: float) -> str:
        """
        Create a vesica piscis (lens shape) between two overlapping circles.
        
        The vesica piscis is the intersection region of two circles.
        It's bounded by two circular arcs.
        
        Args:
            c1, r1: Center and radius of circle 1
            c2, r2: Center and radius of circle 2
            
        Returns:
            SVG path string for the lens shape
        """
        # Calculate distance between centers
        d = c1.distance_to(c2)
        
        # If circles don't overlap, return empty path
        if d >= r1 + r2 or d == 0:
            return ''
        
        # Calculate intersection points using circle-circle intersection formula
        # https://mathworld.wolfram.com/Circle-CircleIntersection.html
        a = (r1*r1 - r2*r2 + d*d) / (2*d)
        h_sq = r1*r1 - a*a
        
        if h_sq < 0:
            return ''
        
        h = math.sqrt(h_sq)
        
        # Direction from c1 to c2
        dx = (c2.x - c1.x) / d
        dy = (c2.y - c1.y) / d
        
        # Point on line between centers at distance 'a' from c1
        px = c1.x + a * dx
        py = c1.y + a * dy
        
        # Intersection points (perpendicular to the line between centers)
        int1 = Point(px + h * (-dy), py + h * dx)
        int2 = Point(px - h * (-dy), py - h * dx)
        
        # Create path: arc from int1 to int2 along circle 1, then arc back along circle 2
        # Arc from int1 to int2 along circle 1 (centered at c1)
        # Arc from int2 to int1 along circle 2 (centered at c2)
        
        path = f'M {int1.x:.4f},{int1.y:.4f} '
        
        # Arc along circle 1 (from c1's perspective)
        # large-arc-flag is 0 because we want the smaller arc
        path += f'A {r1:.4f},{r1:.4f} 0 0,1 {int2.x:.4f},{int2.y:.4f} '
        
        # Arc along circle 2 (from c2's perspective)
        path += f'A {r2:.4f},{r2:.4f} 0 0,1 {int1.x:.4f},{int1.y:.4f} Z'
        
        return path
    
    def _generate_flower_of_life_blueprint(self, rings: int, n_fold: int, base_angle: float) -> svgwrite.Drawing:
        """
        BLUEPRINT MODE: Full complexity Flower of Life.
        Shows all construction geometry with hairline strokes.
        """
        r = self.base_radius * PHI_INV_SQ  # Smaller base for more rings
        
        # Central circle - register center as vertex
        # PRIMARY stroke - this is the core/origin circle
        self.vertex_registry.register_vertex(self.center)
        self._add_circle(
            Circle(self.center, r),
            stroke=self.colors['accent'],
            stroke_width=self.get_stroke_weight('primary')
        )
        self.placed_elements.add((round(self.center.x, 2), round(self.center.y, 2)))
        
        # Generate rings using TRUE POLAR PLACEMENT (not bilateral mirroring)
        for ring in range(1, rings + 1):
            # Inner ring circles at n-fold positions
            for i in range(n_fold):
                angle = i * base_angle
                dist = r * ring
                
                cx = self.center.x + dist * math.cos(angle)
                cy = self.center.y + dist * math.sin(angle)
                circle_center = Point(cx, cy)
                
                # BOUNDING BOX FIX: Check if circle INCLUDING radius fits
                if self.frame.is_circle_within_frame(circle_center, r):
                    key = (round(cx, 2), round(cy, 2))
                    if key not in self.placed_elements:
                        circle_type = 'nested' if ring == 1 else 'scaffolding'
                        self.dwg.add(self.dwg.circle(
                            center=circle_center.to_tuple(),
                            r=r,
                            stroke=self.colors['primary'],
                            stroke_width=self.get_stroke_weight(circle_type),
                            fill='none'
                        ))
                        self.placed_elements.add(key)
            
            # Intermediate circles at half-angles (for hexagonal packing)
            if n_fold == 6:
                dist_factor = math.sqrt(3)  # Hexagonal spacing
                for i in range(n_fold):
                    half_angle = i * base_angle + base_angle / 2
                    
                    for j in range(1, ring + 1):
                        dist = r * dist_factor * j / 2
                        cx = self.center.x + dist * math.cos(half_angle)
                        cy = self.center.y + dist * math.sin(half_angle)
                        circle_center = Point(cx, cy)
                        
                        # BOUNDING BOX FIX: Check full circle extent
                        if self.frame.is_circle_within_frame(circle_center, r):
                            key = (round(cx, 2), round(cy, 2))
                            if key not in self.placed_elements:
                                self.dwg.add(self.dwg.circle(
                                    center=circle_center.to_tuple(),
                                    r=r,
                                    stroke=self.colors['primary'],
                                    stroke_width=self.get_stroke_weight('scaffolding'),
                                    fill='none'
                                ))
                                self.placed_elements.add(key)
        
        # Boundary circles at φ ratios (PRIMARY - these are the containment silhouettes)
        self._add_circle(
            Circle(self.center, self.base_radius),
            stroke=self.colors['accent'],
            stroke_width=self.get_stroke_weight('boundary')
        )
        self._add_circle(
            Circle(self.center, self.base_radius * PHI),
            stroke=self.colors['accent'],
            stroke_width=self.get_stroke_weight('boundary')
        )
        
        return self.dwg
    
    # ============== METATRON'S CUBE ==============
    
    def generate_metatron(self) -> svgwrite.Drawing:
        """
        Metatron's Cube: 13 circles with all center connections
        Inner ring at r, outer ring at r × φ
        
        RADIAL MIRROR RULE: All circles placed using automatic mirroring.
        
        STROKE HIERARCHY:
        - Central circle: PRIMARY (core)
        - Inner ring circles: SECONDARY (nested)
        - Outer ring circles: SCAFFOLDING (construction)
        - Connection lines: SCAFFOLDING (construction guides)
        - Boundary: PRIMARY (containment silhouette)
        """
        self.create_svg()
        
        # Reset placed elements tracking
        self.placed_elements = set()
        
        r = self.base_radius * PHI_INV_SQ  # Circle radius
        
        # Central circle - PRIMARY (always at center, no mirroring needed)
        self._add_circle(
            Circle(self.center, r),
            stroke=self.colors['accent'],
            stroke_width=self.get_stroke_weight('primary')
        )
        
        # HERMETIC PLACEMENT: Place circles in first quadrant only
        # Then mirror to all 4 quadrants for perfect bilateral symmetry
        
        # Inner ring circles - place ONE circle per quadrant, will be mirrored to 4
        # Use -45° offset to place in first quadrant (top-right in SVG coords)
        inner_dist = r * 2
        inner_angle = -TAU / 8  # -45° = top-right
        inner_pos = self._polar_to_cartesian(inner_dist, inner_angle)
        self._add_mirrored_circle(
            inner_pos, r,
            stroke=self.colors['primary'],
            stroke_width=self.get_stroke_weight('nested')
        )
        
        # Add a second inner circle at a different angle for more detail
        inner_angle2 = -TAU / 12  # -30° 
        inner_pos2 = self._polar_to_cartesian(inner_dist, inner_angle2)
        self._add_mirrored_circle(
            inner_pos2, r,
            stroke=self.colors['primary'],
            stroke_width=self.get_stroke_weight('nested')
        )
        
        # Outer ring - place at φ distance, will be mirrored
        outer_dist = r * 2 * PHI
        outer_angle = -TAU / 8 - TAU / 24  # Offset from inner
        outer_pos = self._polar_to_cartesian(outer_dist, outer_angle)
        self._add_mirrored_circle(
            outer_pos, r,
            stroke=self.colors['secondary'],
            stroke_width=self.get_stroke_weight('scaffolding')
        )
        
        # Collect all circle centers for connection lines
        all_centers = [self.center]
        
        # Add all mirrored positions to centers list
        for pos in [inner_pos, inner_pos2, outer_pos]:
            quadrant_pts = self.hermetic_mirror.get_unique_points(pos)
            all_centers.extend(quadrant_pts)
        
        # Connect ALL center points (Metatron's lines) - SCAFFOLDING
        # Use mirrored lines for symmetry
        placed_lines = set()
        for i, c1 in enumerate(all_centers):
            for c2 in all_centers[i+1:]:
                line_key = (
                    round(min(c1.x, c2.x), 0),
                    round(min(c1.y, c2.y), 0),
                    round(max(c1.x, c2.x), 0),
                    round(max(c1.y, c2.y), 0)
                )
                if line_key not in placed_lines:
                    self._add_line(c1, c2, stroke=self.colors['secondary'], 
                                  stroke_width=self.get_stroke_weight('construction'))
                    placed_lines.add(line_key)
        
        # Outer boundary - PRIMARY (containment)
        self._add_circle(
            Circle(self.center, self.base_radius * PHI),
            stroke=self.colors['accent'],
            stroke_width=self.get_stroke_weight('boundary')
        )
        
        return self.dwg
    
    # ============== GOLDEN SPIRAL ==============
    
    def generate_golden_spiral(self, turns: int = 8) -> svgwrite.Drawing:
        """
        Golden Spiral using Fibonacci squares and φ-based arcs.
        
        v3.3 OPTICAL CENTERING UPDATE:
        - WEIGHTED CENTER: 60% spiral "eye" + 40% bounding box (Option A)
        - SCALE FACTOR: 0.85 for high-contrast impact with professional padding
        - ARC EXTENT FIX: Bounding box includes full arc extents
        - COORDINATE SNAPPING: Arcs anchor EXACTLY at square vertices
        - BOOLEAN FINALIZATION: Spiral arcs 3x weight of construction squares
        
        Note: Golden Spiral is asymmetrical, requiring optical centering.
        Radial symmetric patterns (mandalas, 6-fold sigils) use pure geometric centering.
        """
        self.create_svg()
        self.coord_snapper = CoordinateSnapper(SNAP_TOLERANCE)
        
        max_turns = min(turns, 6)
        
        fib = [1, 1]
        for _ in range(max_turns - 2):
            fib.append(fib[-1] + fib[-2])
        
        # PASS 1: Simulate to find bounding box AND spiral "eye" position
        # The "eye" is where the smallest squares converge (the focal point)
        directions = [(1, 0), (0, 1), (-1, 0), (0, -1)]
        sim_x, sim_y = 0, 0
        min_x, min_y, max_x, max_y = 0, 0, 0, 0
        
        # Track the "eye" position - the convergence point of the spiral
        # This is the corner where the first two 1x1 squares meet
        eye_x, eye_y = 0, 0
        
        for i, f in enumerate(fib):
            dx, dy = directions[i % 4]
            rect_x = sim_x if dx >= 0 else sim_x - f
            rect_y = sim_y if dy >= 0 else sim_y - f
            
            # Track the spiral "eye" - after first iteration, it's where squares meet
            if i == 1:
                # The eye is at the shared corner of the first two 1x1 squares
                # First square: (0,0) to (1,1), Second square: (1,0) to (2,1)
                # Shared corner is at (1, 0) in local coords - but for the spiral's
                # visual center, we want the inner corner where the curve converges
                eye_x = fib[0]  # = 1, the x position after first step
                eye_y = 0       # y stays at 0
            
            # Rectangle bounds
            min_x = min(min_x, rect_x)
            min_y = min(min_y, rect_y)
            max_x = max(max_x, rect_x + f)
            max_y = max(max_y, rect_y + f)
            
            # Arc bounds: arc center is at a corner, radius = f
            if i % 4 == 0:  # Arc from bottom-right corner going up-left
                arc_cx, arc_cy = rect_x + f, rect_y + f
                min_x = min(min_x, arc_cx - f)
                min_y = min(min_y, arc_cy - f)
            elif i % 4 == 1:  # Arc from bottom-left corner going up-right
                arc_cx, arc_cy = rect_x, rect_y + f
                max_x = max(max_x, arc_cx + f)
                min_y = min(min_y, arc_cy - f)
            elif i % 4 == 2:  # Arc from top-left corner going down-right
                arc_cx, arc_cy = rect_x, rect_y
                max_x = max(max_x, arc_cx + f)
                max_y = max(max_y, arc_cy + f)
            else:  # i % 4 == 3: Arc from top-right corner going down-left
                arc_cx, arc_cy = rect_x + f, rect_y
                min_x = min(min_x, arc_cx - f)
                max_y = max(max_y, arc_cy + f)
            
            if i % 4 == 0:
                sim_x += f
            elif i % 4 == 1:
                sim_y += f
            elif i % 4 == 2:
                sim_x -= f + fib[max(0, i-1)]
            else:
                sim_y -= f + fib[max(0, i-1)]
        
        total_width = max_x - min_x
        total_height = max_y - min_y
        
        # Scale factor: 0.85 for high-contrast impact with professional padding
        available = self.frame.inner_radius * 1.8
        scale = min(available / total_width, available / total_height) * 0.85
        
        # OPTICAL CENTERING (Option A): 60% eye + 40% bounding box
        # This creates a "grounded" feel where the spirit (eye) is the focus
        # while the body (outer arcs) remains anchored within the canvas
        #
        # The approach: First calculate where elements would be with bbox centering,
        # then shift to weight the visual center toward the eye
        
        bbox_center_x = (min_x + max_x) / 2
        bbox_center_y = (min_y + max_y) / 2
        
        # Calculate the offset between eye and bbox center (in local coords)
        eye_offset_x = eye_x - bbox_center_x
        eye_offset_y = eye_y - bbox_center_y
        
        # For optical centering, we shift the spiral so the visual center
        # (weighted between eye and bbox) aligns with canvas center
        # The shift is: 60% of the distance from bbox_center to eye
        optical_shift_x = eye_offset_x * 0.6 * scale
        optical_shift_y = eye_offset_y * 0.6 * scale
        
        # Start with bbox centering, then apply optical shift
        # bbox_center in local coords maps to canvas_center
        # start = canvas_center - bbox_center * scale
        # Then shift by optical_shift to pull the eye toward canvas center
        start_x = self.center.x - (bbox_center_x * scale) - optical_shift_x
        start_y = self.center.y - (bbox_center_y * scale) - optical_shift_y
        
        # PASS 2: Draw with centering
        x, y = start_x, start_y
        
        for i, f in enumerate(fib):
            s = scale * f
            dx, dy = directions[i % 4]
            
            rect_x = x if dx >= 0 else x - s
            rect_y = y if dy >= 0 else y - s
            
            # Register corners
            self.coord_snapper.register_anchor(Point(rect_x, rect_y))
            self.coord_snapper.register_anchor(Point(rect_x + s, rect_y))
            self.coord_snapper.register_anchor(Point(rect_x + s, rect_y + s))
            self.coord_snapper.register_anchor(Point(rect_x, rect_y + s))
            
            # Draw square (CONSTRUCTION/SCAFFOLDING) - uses φ²-scaled weight
            # These are the mathematical construction lines that show the structure
            self.dwg.add(self.dwg.rect(
                insert=(rect_x, rect_y),
                size=(s, s),
                stroke=self.colors['secondary'],
                stroke_width=self.get_stroke_weight('construction'),
                fill='none'
            ))
            
            # Arc
            arc_angle_start = (i % 4) * math.pi / 2
            arc_angle_end = arc_angle_start + math.pi / 2
            
            if i % 4 == 0:
                arc_cx, arc_cy = rect_x + s, rect_y + s
            elif i % 4 == 1:
                arc_cx, arc_cy = rect_x, rect_y + s
            elif i % 4 == 2:
                arc_cx, arc_cy = rect_x, rect_y
            else:
                arc_cx, arc_cy = rect_x + s, rect_y
            
            start_pt = Point(
                arc_cx + s * math.cos(arc_angle_start + math.pi),
                arc_cy + s * math.sin(arc_angle_start + math.pi)
            )
            end_pt = Point(
                arc_cx + s * math.cos(arc_angle_end + math.pi),
                arc_cy + s * math.sin(arc_angle_end + math.pi)
            )
            
            start_pt = self.coord_snapper.snap_to_anchor(start_pt)
            end_pt = self.coord_snapper.snap_to_anchor(end_pt)
            
            # Draw arc (PRIMARY) - The main spiral curve, the symbol itself
            # Uses primary stroke weight (Wp = 2.5% of canvas)
            arc_path = f'M {start_pt.x:.6f},{start_pt.y:.6f} A {s:.6f},{s:.6f} 0 0,0 {end_pt.x:.6f},{end_pt.y:.6f}'
            self._add_closed_path(arc_path, stroke=self.colors['accent'], 
                                stroke_width=self.get_stroke_weight('spiral_arc'), fill='none')
            
            # Move
            if i % 4 == 0:
                x += s
            elif i % 4 == 1:
                y += s
            elif i % 4 == 2:
                x -= s + scale * fib[max(0, i-1)]
            else:
                y -= s + scale * fib[max(0, i-1)]
        
        # Boundary circle (PRIMARY) - The outer silhouette/containment
        # Uses primary stroke weight (Wp = 2.5% of canvas)
        self._add_circle(
            Circle(self.center, self.frame.inner_radius),
            stroke=self.colors['accent'],
            stroke_width=self.get_stroke_weight('boundary'),
            is_final=True
        )
        
        return self.dwg
    
    # ============== VESICA PISCIS ==============
    
    def generate_vesica_piscis(self) -> svgwrite.Drawing:
        """
        Vesica Piscis: Two overlapping circles with boolean intersection
        
        STROKE HIERARCHY:
        - Vesica (almond) shape: PRIMARY (main symbol/duality)
        - Center line: SECONDARY (nested geometry)
        - Circles: SECONDARY (nested geometry)
        - Horizontal axis: SCAFFOLDING (construction)
        """
        self.create_svg()
        
        r = self.base_radius
        offset = r / 2  # Classic proportion
        
        left_center = Point(self.center.x - offset, self.center.y)
        right_center = Point(self.center.x + offset, self.center.y)
        
        left_circle = Circle(left_center, r)
        right_circle = Circle(right_center, r)
        
        # Calculate intersection points
        intersections = left_circle.intersect(right_circle)
        
        if intersections:
            p1, p2 = intersections
            
            # Vesica (almond) shape using boolean intersection concept - PRIMARY (duality symbol)
            vesica_path = f'M {p1.x:.6f},{p1.y:.6f} '
            vesica_path += f'A {r:.6f},{r:.6f} 0 0,1 {p2.x:.6f},{p2.y:.6f} '
            vesica_path += f'A {r:.6f},{r:.6f} 0 0,1 {p1.x:.6f},{p1.y:.6f} Z'
            
            self._add_closed_path(
                vesica_path,
                stroke=self.colors['accent'],
                stroke_width=self.get_stroke_weight('duality'),
                fill=self.colors['accent'],
                fill_opacity=0.2
            )
            
            # Center vertical line - SECONDARY (nested)
            self._add_line(p1, p2, stroke=self.colors['accent'], 
                          stroke_width=self.get_stroke_weight('nested'))
        
        # Draw circles - SECONDARY (nested geometry)
        self._add_circle(left_circle, stroke=self.colors['primary'], 
                        stroke_width=self.get_stroke_weight('nested'))
        self._add_circle(right_circle, stroke=self.colors['primary'], 
                        stroke_width=self.get_stroke_weight('nested'))
        
        # Horizontal axis - SCAFFOLDING (construction line)
        self._add_line(left_center, right_center, stroke=self.colors['secondary'], 
                      stroke_width=self.get_stroke_weight('construction'))
        
        return self.dwg
    
    # ============== YIN YANG (Geometric Boolean) ==============
    
    def generate_yin_yang(self) -> svgwrite.Drawing:
        """
        Yin-Yang using geometric boolean operations
        Eyes sized at r / φ² (not organic shapes)
        
        STROKE HIERARCHY:
        - Outer boundary: PRIMARY (containment silhouette)
        - Yang/Yin fills: No stroke (solid fills)
        - Eyes: No stroke (solid fills with contrast)
        
        BLUEPRINT CONSTRAINT: Eyes must use RadialArray placement
        """
        self.create_svg()
        
        r = self.base_radius
        r_half = r / 2
        r_eye = r / PHI_SQ  # Precise eye size
        
        # Create duality paths
        yang_path, yin_path, _ = self._create_duality_paths(r)
        
        # Yang (white)
        self._add_closed_path(yang_path, stroke='none', fill=self.colors['fill_light'])
        # Yin (black)
        self._add_closed_path(yin_path, stroke='none', fill=self.colors['fill_dark'])
        
        # BLUEPRINT CONSTRAINT: Eyes must use RadialArray for placement
        if self.output_profile == OutputProfile.BLUEPRINT:
            # Use RadialArray for mathematically precise eye placement
            self._add_radial_array_eyes(
                distance=r_half,
                eye_radius=r_eye,
                fill_colors=[self.colors['fill_dark'], self.colors['fill_light']],
                offset_angle=-TAU/4  # Top/bottom
            )
        else:
            # Sigil mode: Direct placement
            top_eye = Point(self.center.x, self.center.y - r_half)
            bottom_eye = Point(self.center.x, self.center.y + r_half)
            
            self._add_circle(Circle(top_eye, r_eye), stroke='none', fill=self.colors['fill_dark'])
            self._add_circle(Circle(bottom_eye, r_eye), stroke='none', fill=self.colors['fill_light'])
        
        # Outer boundary - PRIMARY (containment, duality symbol boundary)
        self._add_circle(
            Circle(self.center, r),
            stroke=self.colors['accent'],
            stroke_width=self.get_stroke_weight('boundary')
        )
        
        return self.dwg
    
    # ============== SRI YANTRA ==============
    
    def generate_sri_yantra(self, n_fold: int = 8) -> svgwrite.Drawing:
        """
        Sri Yantra: 9 interlocking triangles with lotus petals
        Uses φ-based triangle scaling
        
        STROKE HIERARCHY:
        - Outer circles: SCAFFOLDING (construction/guides)
        - Shiva triangles (upward): SECONDARY (nested geometry)
        - Shakti triangles (downward): SECONDARY (nested geometry)
        - Bindu: No stroke (filled center point)
        - Lotus petals: SCAFFOLDING (construction)
        - Outer boundary: PRIMARY (containment silhouette)
        """
        self.create_svg()
        
        # Outer circles at φ ratios - SCAFFOLDING (construction guides)
        for i in range(3):
            r = self.base_radius * (PHI_INV ** i)
            self._add_circle(
                Circle(self.center, r),
                stroke=self.colors['secondary'],
                stroke_width=self.get_stroke_weight('scaffolding')
            )
        
        r_outer = self.base_radius * PHI_INV
        
        # Upward triangles (Shiva - masculine) - SECONDARY (nested geometry)
        for i in range(4):
            scale = 1 - (i * 0.2)
            r = r_outer * scale
            
            points = []
            for j in range(3):
                angle = (j * TAU / 3) - math.pi / 2  # Start from top
                points.append(self._polar_to_cartesian(r, angle))
            
            path = f'M {points[0].x:.6f},{points[0].y:.6f} '
            for p in points[1:]:
                path += f'L {p.x:.6f},{p.y:.6f} '
            path += 'Z'
            
            self._add_closed_path(path, stroke=self.colors['primary'], 
                                 stroke_width=self.get_stroke_weight('nested'), fill='none')
        
        # Downward triangles (Shakti - feminine) - SECONDARY (nested geometry)
        for i in range(5):
            scale = 0.9 - (i * 0.15)
            r = r_outer * scale
            
            points = []
            for j in range(3):
                angle = (j * TAU / 3) + math.pi / 2  # Start from bottom
                points.append(self._polar_to_cartesian(r, angle))
            
            path = f'M {points[0].x:.6f},{points[0].y:.6f} '
            for p in points[1:]:
                path += f'L {p.x:.6f},{p.y:.6f} '
            path += 'Z'
            
            self._add_closed_path(path, stroke=self.colors['accent'], 
                                 stroke_width=self.get_stroke_weight('nested'), fill='none')
        
        # Central bindu (no stroke, filled)
        bindu_r = self.base_radius * PHI_INV ** 4
        self._add_circle(Circle(self.center, bindu_r), stroke='none', fill=self.colors['accent'])
        
        # Lotus petals - SCAFFOLDING (decorative construction)
        petal_r = self.base_radius
        for i in range(n_fold):
            angle = i * TAU / n_fold
            start_angle = angle - (TAU / n_fold / 3)
            end_angle = angle + (TAU / n_fold / 3)
            
            start = self._polar_to_cartesian(petal_r, start_angle)
            end = self._polar_to_cartesian(petal_r, end_angle)
            
            path = f'M {start.x:.6f},{start.y:.6f} A {petal_r:.6f},{petal_r:.6f} 0 0,1 {end.x:.6f},{end.y:.6f}'
            self._add_closed_path(path, stroke=self.colors['primary'], 
                                 stroke_width=self.get_stroke_weight('scaffolding'), fill='none')
        
        # Outer boundary - PRIMARY (containment silhouette)
        self._add_circle(
            Circle(self.center, self.base_radius * PHI),
            stroke=self.colors['accent'],
            stroke_width=self.get_stroke_weight('boundary')
        )
        
        return self.dwg
    
    # ============== TORUS KNOT (New Complex Pattern) ==============
    
    def generate_torus_knot(self, p: int = 2, q: int = 3, points: int = 360) -> svgwrite.Drawing:
        """
        Generate a (p,q) torus knot projection
        p = winds around the torus
        q = winds through the hole
        
        STROKE HIERARCHY:
        - Knot path: PRIMARY (the main symbol)
        - Guide circles: SCAFFOLDING (construction)
        - Outer boundary: PRIMARY (containment silhouette)
        """
        self.create_svg()
        
        R = self.base_radius * 0.8  # Major radius
        r = self.base_radius * 0.3  # Minor radius
        
        path_points = []
        for i in range(points):
            t = i * TAU / points
            
            # Torus knot parametric equations
            x = (R + r * math.cos(q * t)) * math.cos(p * t)
            y = (R + r * math.cos(q * t)) * math.sin(p * t)
            
            path_points.append(Point(self.center.x + x, self.center.y + y))
        
        # Create smooth path
        path_data = f'M {path_points[0].x:.6f},{path_points[0].y:.6f} '
        for pt in path_points[1:]:
            path_data += f'L {pt.x:.6f},{pt.y:.6f} '
        path_data += 'Z'
        
        # Knot path - PRIMARY (the main symbol)
        self._add_closed_path(
            path_data,
            stroke=self.colors['accent'],
            stroke_width=self.get_stroke_weight('primary'),
            fill='none'
        )
        
        # Add concentric guide circles - SCAFFOLDING (construction)
        self._add_circle(Circle(self.center, R + r), stroke=self.colors['secondary'], 
                        stroke_width=self.get_stroke_weight('scaffolding'))
        self._add_circle(Circle(self.center, R - r), stroke=self.colors['secondary'], 
                        stroke_width=self.get_stroke_weight('scaffolding'))
        self._add_circle(Circle(self.center, R), stroke=self.colors['secondary'], 
                        stroke_width=self.get_stroke_weight('scaffolding'))
        
        # Outer boundary - PRIMARY (containment)
        self._add_circle(
            Circle(self.center, self.base_radius * PHI),
            stroke=self.colors['accent'],
            stroke_width=self.get_stroke_weight('boundary')
        )
        
        return self.dwg
    
    # ============== EIGHT PETAL LOTUS (8-fold alternative) ==============
    
    def generate_eight_petal_lotus(self) -> svgwrite.Drawing:
        """
        Eight Petal Lotus: True 8-fold sacred geometry.
        
        Used as SUBSTITUTE when user requests 8-fold with a 6-fold framework
        like Flower of Life.
        
        STRICT 8-FOLD POLAR ARRAY:
        - Uses exactly 45° increments (TAU/8)
        - NOT 90° Cartesian mirroring
        
        Pattern: 8 circles around center + 8 petals, all at 45° intervals.
        """
        self.create_svg()
        
        # Force 8-fold symmetry
        n_fold = 8
        angle_step = TAU / n_fold  # 45°
        
        # Update polar geometry for 8-fold
        self.polar_geometry = PolarGeometry(self.center, n_fold, self.frame.safe_radius)
        
        r = self.base_radius * PHI_INV  # Base circle radius
        
        # Central circle (PRIMARY weight)
        self._add_circle(
            Circle(self.center, r),
            stroke=self.colors['accent'],
            stroke_width=self.get_stroke_weight('primary')
        )
        
        # Inner ring: 8 circles at 45° intervals
        for i in range(n_fold):
            angle = i * angle_step
            cx = self.center.x + r * math.cos(angle)
            cy = self.center.y + r * math.sin(angle)
            circle_center = Point(cx, cy)
            
            # BOUNDING BOX FIX: Check full circle extent
            if self.frame.is_circle_within_frame(circle_center, r * 0.5):
                self.dwg.add(self.dwg.circle(
                    center=circle_center.to_tuple(),
                    r=r * 0.5,
                    stroke=self.colors['primary'],
                    stroke_width=self.get_stroke_weight('nested'),
                    fill='none'
                ))
        
        # Outer petal circles at 45° intervals (offset by 22.5°)
        petal_r = r * PHI_INV
        petal_dist = r * PHI
        for i in range(n_fold):
            angle = i * angle_step + angle_step / 2  # Offset by half-step
            cx = self.center.x + petal_dist * math.cos(angle)
            cy = self.center.y + petal_dist * math.sin(angle)
            circle_center = Point(cx, cy)
            
            if self.frame.is_circle_within_frame(circle_center, petal_r):
                self.dwg.add(self.dwg.circle(
                    center=circle_center.to_tuple(),
                    r=petal_r,
                    stroke=self.colors['secondary'],
                    stroke_width=self.get_stroke_weight('scaffolding'),
                    fill='none'
                ))
        
        # Radial lines from center to boundary (8 spokes at 45° intervals)
        for i in range(n_fold):
            angle = i * angle_step
            inner_pt = Point(
                self.center.x + r * 0.3 * math.cos(angle),
                self.center.y + r * 0.3 * math.sin(angle)
            )
            outer_pt = Point(
                self.center.x + self.frame.safe_radius * math.cos(angle),
                self.center.y + self.frame.safe_radius * math.sin(angle)
            )
            
            self.dwg.add(self.dwg.line(
                start=inner_pt.to_tuple(),
                end=outer_pt.to_tuple(),
                stroke=self.colors['secondary'],
                stroke_width=self.get_stroke_weight('construction')
            ))
        
        # Boundary circles
        self._add_circle(
            Circle(self.center, r * PHI),
            stroke=self.colors['accent'],
            stroke_width=self.get_stroke_weight('boundary')
        )
        self._add_circle(
            Circle(self.center, self.frame.safe_radius),
            stroke=self.colors['accent'],
            stroke_width=self.get_stroke_weight('boundary')
        )
        
        return self.dwg
    
    # ============== MAIN GENERATION METHOD ==============
    
    def generate(
        self,
        framework: str,
        symmetry: int = 6,
        colors: Dict[str, str] = None
    ) -> str:
        """
        Generate SVG string for specified framework.
        
        v3.1 ENFORCES: 
        - COMPOSITIONAL FRAME: All sigils centered and self-contained
        - BOOLEAN FINALIZATION: Final paths 3x weight of construction
        - COORDINATE SNAPPING: Perfect tangency with zero tolerance
        - Symmetry validated and enforced
        - RADIAL MIRROR RULE: All elements automatically mirrored
        """
        if colors:
            self.colors.update(colors)
            self._validate_colors()  # Re-validate contrast after color update
        
        # STRICT ENFORCEMENT: Update engine's n_fold based on requested symmetry
        self.n_fold = SymmetryEnforcer.validate_symmetry(symmetry)
        self.angle_step = SymmetryEnforcer.get_angle_step(self.n_fold)
        
        # Reset ALL registries for fresh generation
        self.vertex_registry = VertexSnappingRegistry()
        self.radial_mirror = RadialMirror(self.center, self.n_fold)
        self.coord_snapper = CoordinateSnapper(SNAP_TOLERANCE)  # COORDINATE SNAPPING
        self.placed_elements = set()  # Reset element tracking
        
        # Reset compositional frame with updated base radius
        self.frame = CompositionalFrame(self.canvas_size, self.center)
        self.base_radius = self.frame.inner_radius
        
        framework_map = {
            'seed_of_life': lambda: self.generate_seed_of_life(self.n_fold),
            'flower_of_life': lambda: self.generate_flower_of_life(rings=3),
            'golden_ratio': lambda: self.generate_golden_spiral(turns=8),
            'golden_spiral': lambda: self.generate_golden_spiral(turns=8),
            'metatron': lambda: self.generate_metatron(),
            'vesica_piscis': lambda: self.generate_vesica_piscis(),
            'yin_yang': lambda: self.generate_yin_yang(),
            'sri_yantra': lambda: self.generate_sri_yantra(self.n_fold),
            'sigil_hexagonal': lambda: self.generate_sigil_hexagonal(self.n_fold),
            'sigil_core': lambda: self.generate_sigil_core_reference(),
            'nested_mandala': lambda: self.generate_nested_mandala(layers=5, n_fold=self.n_fold),
            'torus_knot': lambda: self.generate_torus_knot(p=2, q=3),
            'eight_petal_lotus': lambda: self.generate_eight_petal_lotus(),
        }
        
        # FRAMEWORK MUTUALLY EXCLUSIVE CHECK:
        # Validate framework-symmetry compatibility and substitute if needed
        resolved_framework, resolved_symmetry, warning = self.validate_framework_symmetry(
            framework, self.n_fold
        )
        
        if warning:
            # Log the warning (could also be returned to user)
            import logging
            logging.warning(warning)
            
            # Update n_fold if changed
            if resolved_symmetry != self.n_fold:
                self.n_fold = resolved_symmetry
                self.angle_step = TAU / self.n_fold
        
        generator = framework_map.get(resolved_framework, lambda: self.generate_flower_of_life())
        self.dwg = generator()
        
        return self.dwg.tostring()
    
    def add_glyph(
        self,
        glyph_name: str,
        position: Point,
        scale: float = 1.0,
        rotation: float = 0
    ):
        """
        Add an alchemical glyph from the library.
        
        RULE: Use defined glyphs, not generative noise.
        Only glyphs compatible with current symmetry are allowed.
        """
        # Check compatibility
        compatible = AlchemicalGlyphs.get_compatible_glyphs(self.n_fold)
        if glyph_name.lower() not in compatible:
            # Fall back to universal glyph
            glyph_name = 'sun'
        
        glyph_path = AlchemicalGlyphs.get_glyph(glyph_name)
        if not glyph_path or not self.dwg:
            return
        
        # Create transformed group
        glyph_group = self.dwg.g(
            transform=f'translate({position.x - 50*scale}, {position.y - 50*scale}) scale({scale}) rotate({rotation}, 50, 50)'
        )
        
        glyph_group.add(self.dwg.path(
            d=glyph_path,
            stroke=self.colors['accent'],
            stroke_width=STROKE_SECONDARY / scale,
            fill='none'
        ))
        
        self.dwg.add(glyph_group)
    
    def generate_to_base64(
        self,
        framework: str,
        symmetry: int = 6,
        colors: Dict[str, str] = None
    ) -> str:
        """Generate SVG and return as base64"""
        svg_string = self.generate(framework, symmetry, colors)
        return base64.b64encode(svg_string.encode('utf-8')).decode('utf-8')
    
    def generate_to_png(
        self,
        framework: str,
        symmetry: int = 6,
        colors: Dict[str, str] = None,
        scale: float = 2.0
    ) -> bytes:
        """Generate SVG and rasterize to PNG"""
        svg_string = self.generate(framework, symmetry, colors)
        
        # Rasterize using cairosvg
        png_data = cairosvg.svg2png(
            bytestring=svg_string.encode('utf-8'),
            scale=scale
        )
        
        return png_data
    
    def generate_to_png_base64(
        self,
        framework: str,
        symmetry: int = 6,
        colors: Dict[str, str] = None,
        scale: float = 2.0
    ) -> str:
        """Generate PNG and return as base64"""
        png_data = self.generate_to_png(framework, symmetry, colors, scale)
        return base64.b64encode(png_data).decode('utf-8')


# ============== COLOR PALETTES ==============

TRADITION_COLORS = {
    'vedic': {
        'primary': '#c41e3a',
        'secondary': '#ff6b35',
        'accent': '#ffd700',
        'background': '#1a0a0a',
        'fill_light': '#fff8dc',
        'fill_dark': '#8b0000'
    },
    'hermetic': {
        'primary': '#4a0080',
        'secondary': '#7b68ee',
        'accent': '#ffd700',
        'background': '#0a0a14',
        'fill_light': '#e6e6fa',
        'fill_dark': '#2d1b4e'
    },
    'minimalist': {
        'primary': '#333333',
        'secondary': '#666666',
        'accent': '#000000',
        'background': '#ffffff',
        'fill_light': '#ffffff',
        'fill_dark': '#000000'
    },
    'art_nouveau': {
        'primary': '#2e5339',
        'secondary': '#8fbc8f',
        'accent': '#d4af37',
        'background': '#0d1f0d',
        'fill_light': '#f5f5dc',
        'fill_dark': '#1a3a1a'
    },
    'sci_fi_mystic': {
        'primary': '#00ffff',
        'secondary': '#0080ff',
        'accent': '#ff00ff',
        'background': '#000011',
        'fill_light': '#e0ffff',
        'fill_dark': '#001a33'
    },
    'cosmic': {
        'primary': '#4169e1',
        'secondary': '#9370db',
        'accent': '#ffd700',
        'background': '#0a0a1a',
        'fill_light': '#e6e6fa',
        'fill_dark': '#191970'
    },
    'earthy': {
        'primary': '#8b4513',
        'secondary': '#228b22',
        'accent': '#daa520',
        'background': '#1a1208',
        'fill_light': '#f5deb3',
        'fill_dark': '#3d2914'
    },
    'ethereal': {
        'primary': '#b0c4de',
        'secondary': '#add8e6',
        'accent': '#c0c0c0',
        'background': '#f8f8ff',
        'fill_light': '#ffffff',
        'fill_dark': '#708090'
    },
    'monochrome': {
        'primary': '#1a1a1a',
        'secondary': '#4d4d4d',
        'accent': '#808080',
        'background': '#ffffff',
        'fill_light': '#ffffff',
        'fill_dark': '#1a1a1a'
    }
}


# ============== PUBLIC API ==============

# Stroke styling options
STROKE_LINECAP_OPTIONS = ['butt', 'round', 'square']
STROKE_LINEJOIN_OPTIONS = ['miter', 'round', 'bevel']

def generate_sacred_geometry_svg(
    intention: str,
    tradition: str,
    geometry_framework: str,
    symmetry_type: int,
    color_palette: str,
    canvas_size: int = 1024,
    output_profile: str = 'sigil',  # 'sigil' or 'blueprint'
    stroke_linecap: str = 'round',  # 'butt', 'round', 'square'
    stroke_linejoin: str = 'round'  # 'miter', 'round', 'bevel'
) -> Tuple[str, str]:
    """
    Main entry point for sacred geometry generation.
    
    ENFORCES: 
    - Symmetry is validated (4, 6, 8, or 12 only)
    - Colors are checked for 3:1 minimum contrast
    - All internal subdivisions respect the symmetry
    
    OUTPUT PROFILES:
    - 'sigil': Bold hierarchical strokes (φ-based), high contrast, minimal scaffolding
    - 'blueprint': Hairline uniform strokes, multi-colored layers, full scaffolding visible
    
    STROKE STYLING:
    - stroke_linecap: How line ends are drawn ('butt', 'round', 'square')
    - stroke_linejoin: How line corners/joins are drawn ('miter', 'round', 'bevel')
    
    Args:
        intention: User's intention (for meaning card, not geometry)
        tradition: Style tradition (vedic, hermetic, etc.)
        geometry_framework: Which geometry to generate
        symmetry_type: N-fold symmetry (validated to 4, 6, 8, or 12)
        color_palette: Color scheme to use
        canvas_size: Output canvas size in pixels
        output_profile: 'sigil' for logo impact, 'blueprint' for technical clarity
        stroke_linecap: Line end style ('butt', 'round', 'square')
        stroke_linejoin: Line join style ('miter', 'round', 'bevel')
    
    Returns:
        Tuple of (svg_string, svg_base64)
    """
    # Validate stroke options
    if stroke_linecap not in STROKE_LINECAP_OPTIONS:
        stroke_linecap = 'round'
    if stroke_linejoin not in STROKE_LINEJOIN_OPTIONS:
        stroke_linejoin = 'round'
    
    colors = TRADITION_COLORS.get(tradition, TRADITION_COLORS.get(color_palette, TRADITION_COLORS['cosmic']))
    
    if color_palette != tradition and color_palette in TRADITION_COLORS:
        colors = TRADITION_COLORS[color_palette]
    
    # Validate and enforce symmetry type
    validated_symmetry = SymmetryEnforcer.validate_symmetry(symmetry_type)
    
    engine = SigilCoreEngine(
        canvas_size=canvas_size,
        colors=colors,
        n_fold=validated_symmetry,  # Pass validated symmetry to engine
        tradition=tradition,
        output_profile=output_profile,  # Pass output profile
        stroke_linecap=stroke_linecap,
        stroke_linejoin=stroke_linejoin
    )
    
    svg_string = engine.generate(
        framework=geometry_framework,
        symmetry=validated_symmetry,
        colors=colors
    )
    
    svg_base64 = base64.b64encode(svg_string.encode('utf-8')).decode('utf-8')
    
    return svg_string, svg_base64


def generate_sacred_geometry_png(
    intention: str,
    tradition: str,
    geometry_framework: str,
    symmetry_type: int,
    color_palette: str,
    canvas_size: int = 1024,
    scale: float = 2.0,
    output_profile: str = 'sigil',  # 'sigil' or 'blueprint'
    stroke_linecap: str = 'round',  # 'butt', 'round', 'square'
    stroke_linejoin: str = 'round'  # 'miter', 'round', 'bevel'
) -> Tuple[bytes, str]:
    """
    Generate sacred geometry as PNG
    
    OUTPUT PROFILES:
    - 'sigil': Bold hierarchical strokes for logo impact
    - 'blueprint': Hairline strokes for technical clarity
    
    STROKE STYLING:
    - stroke_linecap: How line ends are drawn ('butt', 'round', 'square')
    - stroke_linejoin: How line corners/joins are drawn ('miter', 'round', 'bevel')
    
    Returns:
        Tuple of (png_bytes, png_base64)
    """
    # Validate stroke options
    if stroke_linecap not in STROKE_LINECAP_OPTIONS:
        stroke_linecap = 'round'
    if stroke_linejoin not in STROKE_LINEJOIN_OPTIONS:
        stroke_linejoin = 'round'
    
    colors = TRADITION_COLORS.get(tradition, TRADITION_COLORS.get(color_palette, TRADITION_COLORS['cosmic']))
    
    if color_palette != tradition and color_palette in TRADITION_COLORS:
        colors = TRADITION_COLORS[color_palette]
    
    engine = SigilCoreEngine(
        canvas_size=canvas_size,
        colors=colors,
        tradition=tradition,
        output_profile=output_profile,
        stroke_linecap=stroke_linecap,
        stroke_linejoin=stroke_linejoin
    )
    
    png_data = engine.generate_to_png(
        framework=geometry_framework,
        symmetry=symmetry_type,
        colors=colors,
        scale=scale
    )
    
    png_base64 = base64.b64encode(png_data).decode('utf-8')
    
    return png_data, png_base64

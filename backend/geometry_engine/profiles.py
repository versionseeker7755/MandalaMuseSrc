"""
MandalaMuse Geometry Engine - Output Profiles Module
======================================================
Output profiles (Sigil/Blueprint) and stroke hierarchy system.
"""

from typing import Dict, Any
from dataclasses import dataclass
from enum import Enum

from .constants import PHI, PHI_INV, PHI_INV_SQ, DEFAULT_LINECAP, DEFAULT_LINEJOIN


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
    """
    
    SIGIL = "sigil"
    BLUEPRINT = "blueprint"
    
    # Blueprint layer colors (for technical clarity)
    BLUEPRINT_COLORS = {
        'primary': '#1a1a2e',
        'secondary': '#4169e1',
        'axis': '#dc143c',
        'construction': '#808080',
        'scaffolding': '#a9a9a9',
        'guide': '#2e8b57',
        'boundary': '#000000',
        'eye': '#ff6b6b',
        'radial_array': '#9370db',
    }
    
    # Sigil simplification settings
    SIGIL_SETTINGS = {
        'max_rings': 2,
        'max_secondary_elements': 6,
        'use_fills': True,
        'hide_construction': True,
        'center_anchor': True,
    }
    
    @classmethod
    def get_profile(cls, profile_type: str, canvas_size: int = 1024,
                    stroke_linecap: str = DEFAULT_LINECAP,
                    stroke_linejoin: str = DEFAULT_LINEJOIN) -> Dict[str, Any]:
        """Get stroke parameters for the specified output profile."""
        if profile_type == cls.BLUEPRINT:
            return {
                'primary_width': 1.0,
                'secondary_width': 1.0,
                'scaffolding_width': 0.5,
                'show_scaffolding': True,
                'opacity': 0.9,
                'use_layer_colors': True,
                'colors': cls.BLUEPRINT_COLORS,
                'enforce_radial_array': True,
                'enforce_vertex_lines': True,
                'use_fills': False,
                'simplify': False,
                'stroke_linecap': stroke_linecap,
                'stroke_linejoin': stroke_linejoin,
            }
        else:  # SIGIL mode (default)
            wp = max(canvas_size * 0.025, 2.0)
            ws = max(wp * PHI_INV, 1.0)
            wg = max(wp * PHI_INV_SQ, 0.5)
            return {
                'primary_width': wp,
                'secondary_width': ws,
                'scaffolding_width': wg,
                'show_scaffolding': False,
                'opacity': 1.0,
                'use_layer_colors': False,
                'colors': None,
                'enforce_radial_array': False,
                'enforce_vertex_lines': False,
                'use_fills': True,
                'simplify': True,
                'stroke_linecap': stroke_linecap,
                'stroke_linejoin': stroke_linejoin,
                **cls.SIGIL_SETTINGS,
            }
    
    @classmethod
    def get_layer_color(cls, layer_type: str) -> str:
        """Get color for a specific layer type in blueprint mode."""
        return cls.BLUEPRINT_COLORS.get(layer_type, cls.BLUEPRINT_COLORS['secondary'])


class StrokeType(Enum):
    """Enum for stroke types in the hierarchy."""
    PRIMARY = "primary"
    SECONDARY = "secondary"
    SCAFFOLDING = "scaffolding"
    CONSTRUCTION = "construction"
    AXIS = "axis"
    GUIDE = "guide"


class StrokeHierarchy:
    """
    Professional stroke weight system for high-contrast sigil output.
    
    The hierarchy ensures:
    1. Primary meaning stands out (main symbol)
    2. Sacred geometry scaffolding supports but doesn't overwhelm
    3. Construction lines remain visible but subtle
    
    Mathematical Formula (φ-based):
    - Primary Weight (Wp) = 2.5% of canvas width
    - Secondary Weight (Ws) = Wp / φ ≈ 1.55% of canvas
    - Grid/Scaffolding Weight (Wg) = Wp / φ² ≈ 0.95% of canvas
    """
    
    def __init__(self, canvas_size: int = 1024, output_profile: str = 'sigil',
                 stroke_linecap: str = DEFAULT_LINECAP,
                 stroke_linejoin: str = DEFAULT_LINEJOIN):
        self.canvas_size = canvas_size
        self.output_profile = output_profile
        self.stroke_linecap = stroke_linecap
        self.stroke_linejoin = stroke_linejoin
        
        profile = OutputProfile.get_profile(output_profile, canvas_size,
                                            stroke_linecap, stroke_linejoin)
        
        self.primary_width = profile['primary_width']
        self.secondary_width = profile['secondary_width']
        self.scaffolding_width = profile['scaffolding_width']
        self.show_scaffolding = profile['show_scaffolding']
        self.use_layer_colors = profile['use_layer_colors']
        self.use_fills = profile.get('use_fills', False)
    
    def get_stroke_weight(self, stroke_type: str) -> float:
        """Get stroke weight for path type."""
        weights = {
            'primary': self.primary_width,
            'secondary': self.secondary_width,
            'scaffolding': self.scaffolding_width,
            'construction': self.scaffolding_width * 0.8,
            'axis': self.secondary_width,
            'guide': self.scaffolding_width,
        }
        return weights.get(stroke_type, self.secondary_width)
    
    def get_stroke_color(self, stroke_type: str, default_color: str) -> str:
        """Get stroke color based on mode and type."""
        if self.use_layer_colors:
            return OutputProfile.get_layer_color(stroke_type)
        return default_color
    
    def get_stroke_attrs(self, stroke_type: str, color: str) -> Dict[str, Any]:
        """Get complete stroke attributes dictionary."""
        return {
            'stroke': self.get_stroke_color(stroke_type, color),
            'stroke_width': self.get_stroke_weight(stroke_type),
            'stroke_linecap': self.stroke_linecap,
            'stroke_linejoin': self.stroke_linejoin,
            'fill': 'none',
        }


@dataclass
class StrokeStyle:
    """Encapsulates stroke styling for consistent application."""
    width: float
    color: str
    linecap: str = DEFAULT_LINECAP
    linejoin: str = DEFAULT_LINEJOIN
    opacity: float = 1.0
    dash_array: str = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to SVG attribute dictionary."""
        attrs = {
            'stroke': self.color,
            'stroke_width': self.width,
            'stroke_linecap': self.linecap,
            'stroke_linejoin': self.linejoin,
            'stroke_opacity': self.opacity,
            'fill': 'none',
        }
        if self.dash_array:
            attrs['stroke_dasharray'] = self.dash_array
        return attrs

"""
MandalaMuse Geometry Engine - Constants Module
================================================
Mathematical constants, color palettes, and configuration values.
"""

import math

# ============== MATHEMATICAL CONSTANTS ==============
PHI = (1 + math.sqrt(5)) / 2  # Golden Ratio ≈ 1.618033988749895
PHI_SQ = PHI * PHI  # φ² ≈ 2.618033988749895
PHI_INV = 1 / PHI  # 1/φ ≈ 0.618033988749895
PHI_INV_SQ = PHI_INV * PHI_INV  # 1/φ² ≈ 0.381966011250105
TAU = 2 * math.pi  # Full circle in radians
VERTEX_SNAP_TOLERANCE = 0.0001  # Snap tolerance for vertex alignment

# ============== STROKE LINE CAP/JOIN OPTIONS ==============
STROKE_LINECAP_OPTIONS = ['butt', 'round', 'square']
STROKE_LINEJOIN_OPTIONS = ['miter', 'round', 'bevel']
DEFAULT_LINECAP = 'round'
DEFAULT_LINEJOIN = 'round'

# ============== TRADITION/PALETTE COLORS ==============
TRADITION_COLORS = {
    'vedic': {
        'primary': '#ff9933',
        'secondary': '#e6e6fa',
        'accent': '#8b0000',
        'background': '#1a0a0a',
        'fill_light': '#fff8dc',
        'fill_dark': '#8b4513'
    },
    'hermetic': {
        'primary': '#ffd700',
        'secondary': '#c0c0c0',
        'accent': '#4b0082',
        'background': '#0f0f1a',
        'fill_light': '#fffacd',
        'fill_dark': '#191970'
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

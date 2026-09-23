"""
MandalaMuse Geometry Engine Package
=====================================
Modular sacred geometry generation system.

This package provides backward-compatible access to all geometry engine functionality
while organizing the codebase into logical modules.

Usage:
    # Import the public API (backward compatible)
    from geometry_engine import generate_sacred_geometry_svg, generate_sacred_geometry_png, TRADITION_COLORS
    
    # Or import from the package
    from geometry_engine import generate_sacred_geometry_svg, TRADITION_COLORS
"""

# For backward compatibility, re-export everything from the legacy monolithic file
# This allows existing imports to continue working
import sys
import os

# Add parent directory to path for legacy import
_parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _parent_dir not in sys.path:
    sys.path.insert(0, _parent_dir)

# Import from the legacy file (which is in the parent directory as geometry_engine.py)
# We rename it to avoid circular imports
try:
    from geometry_engine_legacy import (
        generate_sacred_geometry_svg,
        generate_sacred_geometry_png,
        TRADITION_COLORS,
        SigilCoreEngine,
        OutputProfile,
        StrokeHierarchy,
        SymmetryEnforcer,
        Point,
        Circle,
        Arc,
        PHI,
        PHI_SQ,
        PHI_INV,
        TAU,
    )
except ImportError:
    # Fallback: import from the original location (for when running from /app/backend)
    import importlib.util
    spec = importlib.util.spec_from_file_location("geometry_engine_mono", 
                                                   os.path.join(_parent_dir, "geometry_engine.py"))
    _module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(_module)
    
    generate_sacred_geometry_svg = _module.generate_sacred_geometry_svg
    generate_sacred_geometry_png = _module.generate_sacred_geometry_png
    TRADITION_COLORS = _module.TRADITION_COLORS
    SigilCoreEngine = _module.SigilCoreEngine
    OutputProfile = _module.OutputProfile
    StrokeHierarchy = _module.StrokeHierarchy
    SymmetryEnforcer = _module.SymmetryEnforcer
    Point = _module.Point
    Circle = _module.Circle
    Arc = _module.Arc
    PHI = _module.PHI
    PHI_SQ = _module.PHI_SQ
    PHI_INV = _module.PHI_INV
    TAU = _module.TAU

# Also export from local modules (new modular structure)
from .constants import (
    PHI, PHI_SQ, PHI_INV, PHI_INV_SQ, TAU,
    TRADITION_COLORS as COLORS,
    STROKE_LINECAP_OPTIONS,
    STROKE_LINEJOIN_OPTIONS,
    DEFAULT_LINECAP,
    DEFAULT_LINEJOIN,
)

from .primitives import Point as ModularPoint, Circle as ModularCircle, Arc as ModularArc
from .profiles import OutputProfile as ModularOutputProfile, StrokeHierarchy as ModularStrokeHierarchy

__all__ = [
    # Public API functions
    'generate_sacred_geometry_svg',
    'generate_sacred_geometry_png',
    
    # Color palettes
    'TRADITION_COLORS',
    'COLORS',
    
    # Engine classes
    'SigilCoreEngine',
    'OutputProfile',
    'StrokeHierarchy',
    'SymmetryEnforcer',
    
    # Primitives
    'Point',
    'Circle', 
    'Arc',
    
    # Constants
    'PHI',
    'PHI_SQ',
    'PHI_INV',
    'TAU',
    
    # Stroke styling options
    'STROKE_LINECAP_OPTIONS',
    'STROKE_LINEJOIN_OPTIONS',
    'DEFAULT_LINECAP',
    'DEFAULT_LINEJOIN',
]

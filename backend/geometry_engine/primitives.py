"""
MandalaMuse Geometry Engine - Primitives Module
=================================================
Basic geometric primitives: Point, Circle, Arc
"""

import math
from dataclasses import dataclass
from typing import Tuple, Optional

from .constants import TAU, VERTEX_SNAP_TOLERANCE


@dataclass
class Point:
    """
    2D Point with polar coordinate support.
    Core primitive for all geometry calculations.
    """
    x: float
    y: float
    
    def distance_to(self, other: 'Point') -> float:
        """Euclidean distance to another point."""
        return math.sqrt((self.x - other.x) ** 2 + (self.y - other.y) ** 2)
    
    def angle_to(self, other: 'Point') -> float:
        """Angle in radians from this point to another."""
        return math.atan2(other.y - self.y, other.x - self.x)
    
    def midpoint(self, other: 'Point') -> 'Point':
        """Midpoint between this and another point."""
        return Point((self.x + other.x) / 2, (self.y + other.y) / 2)
    
    def rotate_around(self, center: 'Point', angle: float) -> 'Point':
        """Rotate this point around a center by angle (radians)."""
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        
        dx = self.x - center.x
        dy = self.y - center.y
        
        new_x = center.x + dx * cos_a - dy * sin_a
        new_y = center.y + dx * sin_a + dy * cos_a
        
        return Point(new_x, new_y)
    
    def scale_from(self, center: 'Point', factor: float) -> 'Point':
        """Scale point position relative to a center."""
        new_x = center.x + (self.x - center.x) * factor
        new_y = center.y + (self.y - center.y) * factor
        return Point(new_x, new_y)
    
    def to_polar(self, origin: 'Point') -> Tuple[float, float]:
        """Convert to polar coordinates (r, theta) relative to origin."""
        dx = self.x - origin.x
        dy = self.y - origin.y
        r = math.sqrt(dx * dx + dy * dy)
        theta = math.atan2(dy, dx)
        return r, theta
    
    @staticmethod
    def from_polar(origin: 'Point', r: float, theta: float) -> 'Point':
        """Create point from polar coordinates relative to origin."""
        x = origin.x + r * math.cos(theta)
        y = origin.y + r * math.sin(theta)
        return Point(x, y)
    
    def snap_to_vertex(self, vertices: list, tolerance: float = VERTEX_SNAP_TOLERANCE) -> 'Point':
        """Snap to nearest vertex if within tolerance."""
        for v in vertices:
            if self.distance_to(v) < tolerance:
                return v
        return self
    
    def __hash__(self):
        return hash((round(self.x, 6), round(self.y, 6)))
    
    def __eq__(self, other):
        if not isinstance(other, Point):
            return False
        return (abs(self.x - other.x) < VERTEX_SNAP_TOLERANCE and 
                abs(self.y - other.y) < VERTEX_SNAP_TOLERANCE)


@dataclass
class Circle:
    """
    Circle primitive with intersection calculations.
    """
    center: Point
    radius: float
    
    def point_at_angle(self, angle: float) -> Point:
        """Get point on circle at given angle (radians)."""
        return Point(
            self.center.x + self.radius * math.cos(angle),
            self.center.y + self.radius * math.sin(angle)
        )
    
    def intersect_circle(self, other: 'Circle') -> list:
        """
        Calculate intersection points with another circle.
        Returns empty list if no intersection, one point if tangent, two if crossing.
        """
        d = self.center.distance_to(other.center)
        
        # No intersection cases
        if d > self.radius + other.radius:  # Too far apart
            return []
        if d < abs(self.radius - other.radius):  # One inside the other
            return []
        if d == 0 and self.radius == other.radius:  # Coincident
            return []
        
        a = (self.radius ** 2 - other.radius ** 2 + d ** 2) / (2 * d)
        h_sq = self.radius ** 2 - a ** 2
        
        if h_sq < 0:
            return []
        
        h = math.sqrt(h_sq)
        
        # Point P2 on line between centers at distance a from self.center
        p2_x = self.center.x + a * (other.center.x - self.center.x) / d
        p2_y = self.center.y + a * (other.center.y - self.center.y) / d
        
        if h == 0:  # Tangent
            return [Point(p2_x, p2_y)]
        
        # Two intersection points
        i1 = Point(
            p2_x + h * (other.center.y - self.center.y) / d,
            p2_y - h * (other.center.x - self.center.x) / d
        )
        i2 = Point(
            p2_x - h * (other.center.y - self.center.y) / d,
            p2_y + h * (other.center.x - self.center.x) / d
        )
        
        return [i1, i2]
    
    def contains_point(self, point: Point, tolerance: float = VERTEX_SNAP_TOLERANCE) -> bool:
        """Check if point is inside or on the circle."""
        return self.center.distance_to(point) <= self.radius + tolerance
    
    def get_tangent_angle(self, point: Point) -> Optional[float]:
        """Get angle of tangent line at a point on the circle."""
        if not self.contains_point(point, tolerance=1.0):
            return None
        angle_to_point = self.center.angle_to(point)
        return angle_to_point + math.pi / 2  # Perpendicular


@dataclass
class Arc:
    """
    Arc primitive for curved paths.
    """
    center: Point
    radius: float
    start_angle: float  # radians
    end_angle: float    # radians
    clockwise: bool = False
    
    @property
    def start_point(self) -> Point:
        return Point(
            self.center.x + self.radius * math.cos(self.start_angle),
            self.center.y + self.radius * math.sin(self.start_angle)
        )
    
    @property
    def end_point(self) -> Point:
        return Point(
            self.center.x + self.radius * math.cos(self.end_angle),
            self.center.y + self.radius * math.sin(self.end_angle)
        )
    
    @property
    def sweep_angle(self) -> float:
        """Total angle swept by the arc."""
        if self.clockwise:
            return (self.start_angle - self.end_angle) % TAU
        return (self.end_angle - self.start_angle) % TAU
    
    def to_svg_arc(self) -> str:
        """Convert to SVG arc path command."""
        large_arc = 1 if self.sweep_angle > math.pi else 0
        sweep = 0 if self.clockwise else 1
        
        return f"A {self.radius},{self.radius} 0 {large_arc},{sweep} {self.end_point.x},{self.end_point.y}"

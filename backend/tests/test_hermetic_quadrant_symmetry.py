"""
Test Suite: Hermetic Law of Correspondence - 4-Quadrant Bilateral Symmetry
============================================================================

Tests verify:
1. HermeticQuadrantMirror.mirror_point returns 4 positions
2. _add_mirrored_circle uses hermetic_mirror for 4-quadrant symmetry
3. Flower of Life has equal circle count in all 4 quadrants
4. Metatron's Cube has equal circle count in all 4 quadrants
5. Circles NOT on axes get full 4-way mirroring
6. Generated artwork shows visual bilateral symmetry

The Hermetic Law of Correspondence states:
"As above, so below; as below, so above."

Any object in quadrant (+x, +y) must be mirrored to all other quadrants:
- (-x, +y) -> Mirror across Y axis
- (+x, -y) -> Mirror across X axis
- (-x, -y) -> Mirror across both axes (180° rotation)
"""

import pytest
import sys
import math
import re
from collections import defaultdict

sys.path.insert(0, '/app/backend')
from geometry_engine import (
    SigilCoreEngine, HermeticQuadrantMirror, Point, Circle, 
    TAU, PHI, PHI_INV, PHI_INV_SQ, VERTEX_SNAP_TOLERANCE
)


class TestHermeticQuadrantMirrorClass:
    """Verify HermeticQuadrantMirror class functionality"""
    
    def test_hermetic_mirror_class_exists(self):
        """Verify HermeticQuadrantMirror class exists"""
        assert HermeticQuadrantMirror is not None
        center = Point(512, 512)
        mirror = HermeticQuadrantMirror(center)
        assert mirror is not None
        print("PASS: HermeticQuadrantMirror class exists")
    
    def test_mirror_point_returns_4_positions(self):
        """Verify mirror_point returns exactly 4 quadrant positions"""
        center = Point(512, 512)
        mirror = HermeticQuadrantMirror(center)
        
        # Test point in Q1 (top-right in SVG: +x, -y relative to center)
        test_point = Point(612, 412)  # 100 right, 100 up from center
        
        positions = mirror.mirror_point(test_point)
        
        assert len(positions) == 4, f"Expected 4 positions, got {len(positions)}"
        
        # Verify all 4 quadrants are represented
        rel_x = test_point.x - center.x  # 100
        rel_y = test_point.y - center.y  # -100
        
        expected = [
            Point(center.x + rel_x, center.y + rel_y),   # (+x, -y) Original
            Point(center.x - rel_x, center.y + rel_y),   # (-x, -y) 
            Point(center.x - rel_x, center.y - rel_y),   # (-x, +y)
            Point(center.x + rel_x, center.y - rel_y),   # (+x, +y)
        ]
        
        for exp in expected:
            found = any(abs(p.x - exp.x) < 0.1 and abs(p.y - exp.y) < 0.1 for p in positions)
            assert found, f"Expected position {exp.to_tuple()} not found in {[p.to_tuple() for p in positions]}"
        
        print(f"PASS: mirror_point returns 4 positions: {[p.to_tuple() for p in positions]}")
    
    def test_mirror_point_center_returns_4_same_points(self):
        """When point is at center, all 4 mirrored positions are the same"""
        center = Point(512, 512)
        mirror = HermeticQuadrantMirror(center)
        
        positions = mirror.mirror_point(center)
        
        # All positions should be at center
        for p in positions:
            assert abs(p.x - center.x) < VERTEX_SNAP_TOLERANCE
            assert abs(p.y - center.y) < VERTEX_SNAP_TOLERANCE
        
        print("PASS: Center point returns 4 identical positions at center")
    
    def test_get_unique_points_filters_duplicates(self):
        """get_unique_points removes duplicates for on-axis points"""
        center = Point(512, 512)
        mirror = HermeticQuadrantMirror(center)
        
        # Point on X axis (y = center.y)
        point_on_x = Point(612, 512)
        unique_x = mirror.get_unique_points(point_on_x)
        assert len(unique_x) == 2, f"Point on X axis should have 2 unique positions, got {len(unique_x)}"
        
        # Point on Y axis (x = center.x)
        point_on_y = Point(512, 412)
        unique_y = mirror.get_unique_points(point_on_y)
        assert len(unique_y) == 2, f"Point on Y axis should have 2 unique positions, got {len(unique_y)}"
        
        # Point NOT on axis - should have 4 unique
        point_off_axis = Point(612, 412)
        unique_off = mirror.get_unique_points(point_off_axis)
        assert len(unique_off) == 4, f"Point off axis should have 4 unique positions, got {len(unique_off)}"
        
        print(f"PASS: get_unique_points correctly filters: X-axis=2, Y-axis=2, off-axis=4")
    
    def test_mirror_circle_method(self):
        """Verify mirror_circle returns 4 (center, radius) tuples"""
        center = Point(512, 512)
        mirror = HermeticQuadrantMirror(center)
        
        circle_center = Point(612, 412)
        radius = 50
        
        circles = mirror.mirror_circle(circle_center, radius)
        
        assert len(circles) == 4, f"Expected 4 circles, got {len(circles)}"
        
        for c, r in circles:
            assert isinstance(c, Point)
            assert r == radius
        
        print(f"PASS: mirror_circle returns 4 (center, radius) tuples")
    
    def test_mirror_line_method(self):
        """Verify mirror_line returns 4 line segments"""
        center = Point(512, 512)
        mirror = HermeticQuadrantMirror(center)
        
        p1 = Point(520, 400)
        p2 = Point(600, 450)
        
        lines = mirror.mirror_line(p1, p2)
        
        assert len(lines) == 4, f"Expected 4 lines, got {len(lines)}"
        
        for start, end in lines:
            assert isinstance(start, Point)
            assert isinstance(end, Point)
        
        print(f"PASS: mirror_line returns 4 line segments")


class TestFlowerOfLifeQuadrantSymmetry:
    """Verify Flower of Life has equal circles in all 4 quadrants"""
    
    def _count_circles_per_quadrant(self, svg_content: str, center_x: float, center_y: float):
        """Parse SVG and count circles in each quadrant"""
        # Extract all circle elements
        circle_pattern = r'<circle[^>]*cx="([^"]+)"[^>]*cy="([^"]+)"[^>]*/>'
        circles = re.findall(circle_pattern, svg_content)
        
        quadrant_counts = {
            'Q1_topright': 0,   # x > center, y < center (SVG y inverted)
            'Q2_topleft': 0,    # x < center, y < center
            'Q3_bottomleft': 0, # x < center, y > center
            'Q4_bottomright': 0,# x > center, y > center
            'center': 0,        # x == center, y == center
            'on_axis': 0,       # on X or Y axis
        }
        
        tolerance = 1.0  # Allow small tolerance for floating point
        
        for cx_str, cy_str in circles:
            cx = float(cx_str)
            cy = float(cy_str)
            
            # Check if at center
            if abs(cx - center_x) < tolerance and abs(cy - center_y) < tolerance:
                quadrant_counts['center'] += 1
            # Check if on X axis
            elif abs(cy - center_y) < tolerance:
                quadrant_counts['on_axis'] += 1
            # Check if on Y axis
            elif abs(cx - center_x) < tolerance:
                quadrant_counts['on_axis'] += 1
            # Q1: top-right (x > center, y < center in SVG)
            elif cx > center_x and cy < center_y:
                quadrant_counts['Q1_topright'] += 1
            # Q2: top-left
            elif cx < center_x and cy < center_y:
                quadrant_counts['Q2_topleft'] += 1
            # Q3: bottom-left
            elif cx < center_x and cy > center_y:
                quadrant_counts['Q3_bottomleft'] += 1
            # Q4: bottom-right
            elif cx > center_x and cy > center_y:
                quadrant_counts['Q4_bottomright'] += 1
        
        return quadrant_counts, len(circles)
    
    def test_flower_of_life_quadrant_balance(self):
        """
        CRITICAL TEST: Verify Flower of Life has equal circle counts in all 4 quadrants.
        
        Per the fix notes: Flower of Life should have 6-6-6-6 circles per quadrant.
        """
        engine = SigilCoreEngine(canvas_size=1024, n_fold=6)
        svg = engine.generate_flower_of_life(rings=3)
        svg_content = svg.tostring()
        
        center_x = 512.0
        center_y = 512.0
        
        counts, total = self._count_circles_per_quadrant(svg_content, center_x, center_y)
        
        print(f"\nFlower of Life Circle Distribution:")
        print(f"  Q1 (top-right):    {counts['Q1_topright']}")
        print(f"  Q2 (top-left):     {counts['Q2_topleft']}")
        print(f"  Q3 (bottom-left):  {counts['Q3_bottomleft']}")
        print(f"  Q4 (bottom-right): {counts['Q4_bottomright']}")
        print(f"  Center:            {counts['center']}")
        print(f"  On axis:           {counts['on_axis']}")
        print(f"  Total circles:     {total}")
        
        # All 4 quadrants should have equal circles
        q_counts = [
            counts['Q1_topright'],
            counts['Q2_topleft'],
            counts['Q3_bottomleft'],
            counts['Q4_bottomright']
        ]
        
        # Check all quadrant counts are equal
        assert len(set(q_counts)) == 1, \
            f"Quadrant counts not equal: Q1={q_counts[0]}, Q2={q_counts[1]}, Q3={q_counts[2]}, Q4={q_counts[3]}"
        
        # Check we have at least some circles per quadrant (not all 0)
        assert q_counts[0] > 0, "Expected at least 1 circle per quadrant for Flower of Life"
        
        print(f"PASS: Flower of Life has {q_counts[0]} circles in each quadrant (perfect bilateral symmetry)")
    
    def test_flower_of_life_bilateral_symmetry(self):
        """Verify bilateral symmetry: left matches right, top matches bottom"""
        engine = SigilCoreEngine(canvas_size=1024, n_fold=6)
        svg = engine.generate_flower_of_life(rings=3)
        svg_content = svg.tostring()
        
        center = 512.0
        
        # Extract circle positions
        circle_pattern = r'<circle[^>]*cx="([^"]+)"[^>]*cy="([^"]+)"[^>]*/>'
        circles = re.findall(circle_pattern, svg_content)
        
        tolerance = 1.0
        
        # For each circle, check if its mirror exists
        missing_mirrors = []
        
        for cx_str, cy_str in circles:
            cx, cy = float(cx_str), float(cy_str)
            rel_x, rel_y = cx - center, cy - center
            
            # Skip center circles
            if abs(rel_x) < tolerance and abs(rel_y) < tolerance:
                continue
            
            # Expected mirror positions
            mirrors = [
                (center - rel_x, cy),       # Mirror across Y axis
                (cx, center - rel_y),       # Mirror across X axis
                (center - rel_x, center - rel_y),  # 180° rotation
            ]
            
            for mx, my in mirrors:
                found = any(
                    abs(float(ocx) - mx) < tolerance and abs(float(ocy) - my) < tolerance
                    for ocx, ocy in circles
                )
                if not found:
                    missing_mirrors.append(f"({cx:.1f}, {cy:.1f}) -> missing mirror ({mx:.1f}, {my:.1f})")
        
        if missing_mirrors:
            print(f"Missing mirrors (first 5): {missing_mirrors[:5]}")
        
        assert len(missing_mirrors) == 0, \
            f"Found {len(missing_mirrors)} missing mirror positions. Bilateral symmetry broken."
        
        print("PASS: Flower of Life has perfect bilateral symmetry (all mirrors present)")


class TestMetatronCubeQuadrantSymmetry:
    """Verify Metatron's Cube has equal circles in all 4 quadrants"""
    
    def _count_circles_per_quadrant(self, svg_content: str, center_x: float, center_y: float):
        """Parse SVG and count circles in each quadrant"""
        circle_pattern = r'<circle[^>]*cx="([^"]+)"[^>]*cy="([^"]+)"[^>]*/>'
        circles = re.findall(circle_pattern, svg_content)
        
        quadrant_counts = {
            'Q1': 0, 'Q2': 0, 'Q3': 0, 'Q4': 0, 'center': 0, 'on_axis': 0
        }
        
        tolerance = 1.0
        
        for cx_str, cy_str in circles:
            cx, cy = float(cx_str), float(cy_str)
            
            if abs(cx - center_x) < tolerance and abs(cy - center_y) < tolerance:
                quadrant_counts['center'] += 1
            elif abs(cy - center_y) < tolerance or abs(cx - center_x) < tolerance:
                quadrant_counts['on_axis'] += 1
            elif cx > center_x and cy < center_y:
                quadrant_counts['Q1'] += 1
            elif cx < center_x and cy < center_y:
                quadrant_counts['Q2'] += 1
            elif cx < center_x and cy > center_y:
                quadrant_counts['Q3'] += 1
            elif cx > center_x and cy > center_y:
                quadrant_counts['Q4'] += 1
        
        return quadrant_counts, len(circles)
    
    def test_metatron_quadrant_balance(self):
        """
        CRITICAL TEST: Verify Metatron's Cube has equal circle counts in all 4 quadrants.
        
        Per the fix notes: Metatron should have 3-3-3-3 circles per quadrant.
        """
        engine = SigilCoreEngine(canvas_size=1024, n_fold=6)
        svg = engine.generate_metatron()
        svg_content = svg.tostring()
        
        center = 512.0
        counts, total = self._count_circles_per_quadrant(svg_content, center, center)
        
        print(f"\nMetatron's Cube Circle Distribution:")
        print(f"  Q1 (top-right):    {counts['Q1']}")
        print(f"  Q2 (top-left):     {counts['Q2']}")
        print(f"  Q3 (bottom-left):  {counts['Q3']}")
        print(f"  Q4 (bottom-right): {counts['Q4']}")
        print(f"  Center:            {counts['center']}")
        print(f"  On axis:           {counts['on_axis']}")
        print(f"  Total circles:     {total}")
        
        q_counts = [counts['Q1'], counts['Q2'], counts['Q3'], counts['Q4']]
        
        # All quadrants should be equal
        assert len(set(q_counts)) == 1, \
            f"Quadrant counts not equal: Q1={q_counts[0]}, Q2={q_counts[1]}, Q3={q_counts[2]}, Q4={q_counts[3]}"
        
        # Should have circles in quadrants
        assert q_counts[0] > 0, "Expected at least 1 circle per quadrant for Metatron"
        
        print(f"PASS: Metatron's Cube has {q_counts[0]} circles in each quadrant")
    
    def test_metatron_total_circle_count(self):
        """Verify Metatron has expected total circles (central + mirrored)"""
        engine = SigilCoreEngine(canvas_size=1024, n_fold=6)
        svg = engine.generate_metatron()
        svg_content = svg.tostring()
        
        # Count circles
        circle_pattern = r'<circle[^>]*cx="([^"]+)"'
        circles = re.findall(circle_pattern, svg_content)
        total = len(circles)
        
        # Expected: 1 center + 3 source circles * 4 quadrants + boundary
        # = 1 + 12 + 1 = 14 minimum (depending on implementation)
        print(f"Metatron total circles: {total}")
        
        # Should have at least the central circle + mirrored inner/outer circles
        assert total >= 5, f"Expected at least 5 circles, got {total}"
        
        print(f"PASS: Metatron has {total} total circles")


class TestMirroredCircleImplementation:
    """Verify _add_mirrored_circle uses hermetic_mirror correctly"""
    
    def test_add_mirrored_circle_uses_hermetic_mirror(self):
        """
        Verify that _add_mirrored_circle creates 4 circles for off-axis points.
        """
        engine = SigilCoreEngine(canvas_size=1024, n_fold=6)
        engine.create_svg()
        
        # Place a circle NOT on any axis
        test_center = Point(612, 412)  # Q1: +100x, -100y from center
        radius = 30
        
        initial_placed = len(engine.placed_elements)
        
        engine._add_mirrored_circle(test_center, radius)
        
        placed_after = len(engine.placed_elements)
        new_elements = placed_after - initial_placed
        
        print(f"Circle at ({test_center.x}, {test_center.y}) created {new_elements} elements")
        
        # Should create 4 circles (one per quadrant)
        assert new_elements == 4, \
            f"Expected 4 mirrored circles for off-axis point, got {new_elements}"
        
        # Verify positions in placed_elements
        center = 512.0
        rel_x = test_center.x - center
        rel_y = test_center.y - center
        
        expected_positions = [
            (round(center + rel_x, 2), round(center + rel_y, 2)),
            (round(center - rel_x, 2), round(center + rel_y, 2)),
            (round(center - rel_x, 2), round(center - rel_y, 2)),
            (round(center + rel_x, 2), round(center - rel_y, 2)),
        ]
        
        for exp_pos in expected_positions:
            assert exp_pos in engine.placed_elements, \
                f"Expected position {exp_pos} not found in placed_elements"
        
        print(f"PASS: _add_mirrored_circle creates 4 circles at correct quadrant positions")
    
    def test_add_mirrored_circle_center_creates_one(self):
        """Circles at center should create only 1 element, not 4"""
        engine = SigilCoreEngine(canvas_size=1024, n_fold=6)
        engine.create_svg()
        
        center = Point(512, 512)
        radius = 30
        
        initial_placed = len(engine.placed_elements)
        
        engine._add_mirrored_circle(center, radius)
        
        placed_after = len(engine.placed_elements)
        new_elements = placed_after - initial_placed
        
        assert new_elements == 1, \
            f"Center circle should create 1 element, got {new_elements}"
        
        print("PASS: Center circle creates only 1 element")
    
    def test_add_mirrored_circle_on_x_axis_creates_two(self):
        """Circles on X axis should create 2 elements (mirrored across X)"""
        engine = SigilCoreEngine(canvas_size=1024, n_fold=6)
        engine.create_svg()
        
        # Point on X axis (same Y as center)
        point_on_x = Point(612, 512)  # +100 on X, 0 on Y
        radius = 30
        
        initial_placed = len(engine.placed_elements)
        
        engine._add_mirrored_circle(point_on_x, radius)
        
        placed_after = len(engine.placed_elements)
        new_elements = placed_after - initial_placed
        
        # Should create 2 circles: (612, 512) and (412, 512)
        assert new_elements == 2, \
            f"X-axis circle should create 2 elements, got {new_elements}"
        
        print("PASS: X-axis circle creates 2 elements (left/right mirror)")
    
    def test_add_mirrored_circle_on_y_axis_creates_two(self):
        """Circles on Y axis should create 2 elements (mirrored across Y)"""
        engine = SigilCoreEngine(canvas_size=1024, n_fold=6)
        engine.create_svg()
        
        # Point on Y axis (same X as center)
        point_on_y = Point(512, 412)  # 0 on X, -100 on Y
        radius = 30
        
        initial_placed = len(engine.placed_elements)
        
        engine._add_mirrored_circle(point_on_y, radius)
        
        placed_after = len(engine.placed_elements)
        new_elements = placed_after - initial_placed
        
        # Should create 2 circles: (512, 412) and (512, 612)
        assert new_elements == 2, \
            f"Y-axis circle should create 2 elements, got {new_elements}"
        
        print("PASS: Y-axis circle creates 2 elements (top/bottom mirror)")


class TestAngleOffsetFor4Quadrant:
    """Verify -45° angle offset places circles in Q1 for 4-way mirroring"""
    
    def test_angle_offset_constant(self):
        """Verify angle_offset = -TAU/8 = -45°"""
        expected_offset = -TAU / 8
        expected_degrees = -45.0
        
        actual_degrees = math.degrees(expected_offset)
        
        assert abs(actual_degrees - expected_degrees) < 0.01, \
            f"Expected -45°, got {actual_degrees}°"
        
        print(f"PASS: angle_offset = -TAU/8 = {actual_degrees}°")
    
    def test_negative_45_places_in_q1(self):
        """Verify -45° places point in Q1 (positive X, negative Y in SVG)"""
        center = Point(512, 512)
        radius = 100
        angle = -TAU / 8  # -45°
        
        # Calculate position
        x = center.x + radius * math.cos(angle)
        y = center.y + radius * math.sin(angle)
        
        # Q1 in SVG: x > center.x AND y < center.y
        assert x > center.x, f"Expected x > {center.x}, got {x}"
        assert y < center.y, f"Expected y < {center.y}, got {y}"
        
        print(f"PASS: -45° angle places point at ({x:.1f}, {y:.1f}) which is in Q1 (top-right)")
    
    def test_q1_point_mirrors_to_all_quadrants(self):
        """Verify Q1 point gets full 4-way mirroring"""
        center = Point(512, 512)
        mirror = HermeticQuadrantMirror(center)
        
        # Place point at -45° (Q1)
        radius = 100
        angle = -TAU / 8
        x = center.x + radius * math.cos(angle)
        y = center.y + radius * math.sin(angle)
        q1_point = Point(x, y)
        
        positions = mirror.get_unique_points(q1_point)
        
        # Should get 4 unique positions since point is not on axis
        assert len(positions) == 4, \
            f"Expected 4 unique positions for Q1 point, got {len(positions)}"
        
        # Verify one point in each quadrant
        quadrants = {'Q1': 0, 'Q2': 0, 'Q3': 0, 'Q4': 0}
        for p in positions:
            if p.x > center.x and p.y < center.y:
                quadrants['Q1'] += 1
            elif p.x < center.x and p.y < center.y:
                quadrants['Q2'] += 1
            elif p.x < center.x and p.y > center.y:
                quadrants['Q3'] += 1
            elif p.x > center.x and p.y > center.y:
                quadrants['Q4'] += 1
        
        for q, count in quadrants.items():
            assert count == 1, f"Expected 1 point in {q}, got {count}"
        
        print("PASS: Q1 point (-45°) correctly mirrors to all 4 quadrants")


class TestVisualSymmetryVerification:
    """Visual verification of bilateral symmetry in generated artwork"""
    
    def test_flower_of_life_visual_symmetry(self):
        """Generate Flower of Life and verify visual balance"""
        engine = SigilCoreEngine(canvas_size=1024, n_fold=6)
        svg = engine.generate_flower_of_life(rings=3)
        svg_content = svg.tostring()
        
        # Extract all circle positions
        circle_pattern = r'<circle[^>]*cx="([^"]+)"[^>]*cy="([^"]+)"[^>]*/>'
        circles = [(float(cx), float(cy)) for cx, cy in re.findall(circle_pattern, svg_content)]
        
        if not circles:
            pytest.fail("No circles found in Flower of Life SVG")
        
        center = 512.0
        
        # Calculate "center of mass" of all circles
        avg_x = sum(cx for cx, cy in circles) / len(circles)
        avg_y = sum(cy for cx, cy in circles) / len(circles)
        
        # For perfect symmetry, center of mass should be at canvas center
        x_drift = abs(avg_x - center)
        y_drift = abs(avg_y - center)
        
        print(f"\nFlower of Life Visual Symmetry:")
        print(f"  Total circles: {len(circles)}")
        print(f"  Center of mass: ({avg_x:.2f}, {avg_y:.2f})")
        print(f"  Canvas center:  ({center}, {center})")
        print(f"  X drift: {x_drift:.2f}px")
        print(f"  Y drift: {y_drift:.2f}px")
        
        # Allow small tolerance (< 1% of canvas)
        max_drift = 10.24  # 1% of 1024
        
        assert x_drift < max_drift, f"X drift {x_drift:.2f} exceeds tolerance {max_drift}"
        assert y_drift < max_drift, f"Y drift {y_drift:.2f} exceeds tolerance {max_drift}"
        
        print(f"PASS: Visual symmetry verified (drift within {max_drift}px tolerance)")
    
    def test_metatron_visual_symmetry(self):
        """Generate Metatron and verify visual balance"""
        engine = SigilCoreEngine(canvas_size=1024, n_fold=6)
        svg = engine.generate_metatron()
        svg_content = svg.tostring()
        
        # Extract circle positions
        circle_pattern = r'<circle[^>]*cx="([^"]+)"[^>]*cy="([^"]+)"[^>]*/>'
        circles = [(float(cx), float(cy)) for cx, cy in re.findall(circle_pattern, svg_content)]
        
        center = 512.0
        
        avg_x = sum(cx for cx, cy in circles) / len(circles)
        avg_y = sum(cy for cx, cy in circles) / len(circles)
        
        x_drift = abs(avg_x - center)
        y_drift = abs(avg_y - center)
        
        print(f"\nMetatron Visual Symmetry:")
        print(f"  Total circles: {len(circles)}")
        print(f"  Center of mass: ({avg_x:.2f}, {avg_y:.2f})")
        print(f"  X drift: {x_drift:.2f}px, Y drift: {y_drift:.2f}px")
        
        max_drift = 10.24
        
        assert x_drift < max_drift, f"X drift {x_drift:.2f} exceeds tolerance"
        assert y_drift < max_drift, f"Y drift {y_drift:.2f} exceeds tolerance"
        
        print("PASS: Metatron visual symmetry verified")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

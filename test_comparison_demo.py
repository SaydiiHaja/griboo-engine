#!/usr/bin/env python3
"""Quick demo comparing old vs new SVG extraction methods"""
import sys
sys.path.insert(0, 'docs')
from path_extractor import extract_from_svg, extract_from_svg_direct

print("="*80)
print("SVG EXTRACTION METHOD COMPARISON")
print("="*80)

svg_file = "doodle/arrow.svg"
print(f"\nTest file: {svg_file}\n")

# Old method
print("🔍 OLD METHOD (Path Extraction)")
print("-" * 80)
points_old = extract_from_svg(svg_file, sampling_rate=5)
print(f"✅ Result: {len(points_old)} points extracted\n")

# New method
print("🎯 NEW METHOD (Direct Rendering - Advanced)")
print("-" * 80)
points_new = extract_from_svg_direct(svg_file, sampling_rate=5, render_scale=2.0)
print(f"✅ Result: {len(points_new)} points extracted\n")

# Comparison
print("📊 COMPARISON")
print("-" * 80)
print(f"Old method: {len(points_old)} points")
print(f"New method: {len(points_new)} points")
print(f"Improvement: {len(points_new) - len(points_old)} more points ({len(points_new) / len(points_old):.2f}x)")
print()
print("✨ The new method provides {:.1f}x more detail!".format(len(points_new) / len(points_old)))
print("="*80)

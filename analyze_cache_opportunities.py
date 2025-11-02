"""
Analyze code for cache opportunities:
1. Hand mask expansion (3-channel conversion)
2. Watermark loading/application
3. Hand cropping at same positions
4. Image format conversions
5. Mask operations
"""

print("🔍 Cache Opportunities:")
print("\n1. Hand mask 3-channel expansion - done multiple times")
print("   Location: draw_hand_on_img, draw_eraser_on_img")
print("   Solution: Pre-compute 3-channel masks once")
print("\n2. Watermark loading - loaded for every frame")
print("   Solution: Load once, cache the result")
print("\n3. Hand positioning calculations - same positions reused")
print("   Solution: Cache crop calculations per position")
print("\n4. Image conversions (grayscale to BGR) - already optimized")
print("   Status: ✅ Done")
print("\n5. Tile content detection - recalculated")
print("   Solution: Cache tile masks")

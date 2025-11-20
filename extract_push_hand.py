#!/usr/bin/env python3
"""
Extract just the hand from the push hand image.
Remove the colored object and keep only the hand with transparent background.
"""
import cv2
import numpy as np

# Load the original image
hand_img = cv2.imread('docs/push_hand_example.png', cv2.IMREAD_UNCHANGED)

if hand_img is None:
    print("Error: Could not load push hand image")
    exit(1)

print(f"Original image shape: {hand_img.shape}")

# Get BGR channels
if hand_img.shape[2] == 4:
    bgr = hand_img[:, :, :3]
else:
    bgr = hand_img

# Strategy: Detect non-white, non-bright-colored pixels (the hand)
# The hand is typically medium tone (not white, not bright colored like the object)

# Convert to grayscale and HSV
gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)

# Method 1: Detect by excluding white/light background AND bright colored object
# White/light background: all channels > 200
white_bg = np.all(bgr > 200, axis=2)

# Bright colored object (high saturation, various hues)
_, saturation, value = cv2.split(hsv)
bright_colored = (saturation > 80) & (value > 100)

# The hand is what's left (not white background, not bright colored object)
hand_mask_method1 = ~(white_bg | bright_colored)

# Method 2: Detect hand by gray level (medium tones, typically 80-200)
hand_mask_method2 = (gray > 60) & (gray < 210)

# Combine both methods
hand_mask = hand_mask_method1 & hand_mask_method2

# Convert to uint8
hand_mask = hand_mask.astype(np.uint8) * 255

print(f"Initial detection: {np.sum(hand_mask == 255)} hand pixels ({100*np.sum(hand_mask==255)/hand_mask.size:.1f}%)")

# Apply MINIMAL morphology - just remove tiny noise
kernel_tiny = np.ones((2,2), np.uint8)
final_mask = cv2.morphologyEx(hand_mask, cv2.MORPH_OPEN, kernel_tiny, iterations=1)

print(f"Final mask: {np.sum(final_mask == 255)} hand pixels ({100*np.sum(final_mask==255)/final_mask.size:.1f}%)")

# Create output image with just the hand on transparent background
hand_extracted = np.zeros((bgr.shape[0], bgr.shape[1], 4), dtype=np.uint8)
hand_extracted[:, :, :3] = bgr
hand_extracted[:, :, 3] = final_mask

# Save the extracted hand image
cv2.imwrite('docs/push_hand.png', hand_extracted)
print("✅ Hand extracted: docs/push_hand.png")

# Save the mask
cv2.imwrite('docs/push_hand_mask.png', final_mask)
print("✅ Mask created: docs/push_hand_mask.png")

# Show stats
h, w = final_mask.shape
white_pixels = np.sum(final_mask == 255)
black_pixels = np.sum(final_mask == 0)
print(f"\nExtracted hand:")
print(f"  Size: {w}x{h}")
print(f"  Hand pixels: {white_pixels} ({100*white_pixels/(h*w):.1f}%)")
print(f"  Background pixels: {black_pixels} ({100*black_pixels/(h*w):.1f}%)")


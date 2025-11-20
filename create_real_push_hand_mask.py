#!/usr/bin/env python3
"""
Create mask for the real push hand image.
The background is white, the hand is skin-toned.
"""
import cv2
import numpy as np

# Load the push hand image
hand_img = cv2.imread('docs/push_hand_real.jpg')

if hand_img is None:
    print("Error: Could not load push hand image")
    exit(1)

print(f"Push hand image shape: {hand_img.shape}")

# Convert to HSV for skin detection
hsv = cv2.cvtColor(hand_img, cv2.COLOR_BGR2HSV)
gray = cv2.cvtColor(hand_img, cv2.COLOR_BGR2GRAY)

# Method 1: Detect white background (very light pixels)
# White background has all BGR channels > 240
white_mask = np.all(hand_img > 240, axis=2)

# Create hand mask (inverse of white)
hand_mask = (~white_mask).astype(np.uint8) * 255

print(f"Initial detection: {np.sum(hand_mask == 255)} hand pixels ({100*np.sum(hand_mask==255)/hand_mask.size:.1f}%)")

# Clean up with minimal morphology
kernel = np.ones((3,3), np.uint8)
hand_mask = cv2.morphologyEx(hand_mask, cv2.MORPH_CLOSE, kernel, iterations=2)
hand_mask = cv2.morphologyEx(hand_mask, cv2.MORPH_OPEN, kernel, iterations=1)

# Find largest contour (the hand)
contours, _ = cv2.findContours(hand_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
if contours:
    # Keep only the largest contour
    largest_contour = max(contours, key=cv2.contourArea)
    final_mask = np.zeros_like(hand_mask)
    cv2.drawContours(final_mask, [largest_contour], -1, 255, -1)
    
    # Smooth edges slightly
    final_mask = cv2.GaussianBlur(final_mask, (3,3), 0)
    _, final_mask = cv2.threshold(final_mask, 127, 255, cv2.THRESH_BINARY)
else:
    final_mask = hand_mask

# Create PNG with alpha channel
hand_rgba = np.zeros((hand_img.shape[0], hand_img.shape[1], 4), dtype=np.uint8)
hand_rgba[:, :, :3] = hand_img
hand_rgba[:, :, 3] = final_mask

# Save files
cv2.imwrite('docs/push_hand.png', hand_rgba)
cv2.imwrite('docs/push_hand_mask.png', final_mask)

print("✅ Push hand image created: docs/push_hand.png")
print("✅ Push hand mask created: docs/push_hand_mask.png")

# Stats
h, w = final_mask.shape
white_pixels = np.sum(final_mask == 255)
black_pixels = np.sum(final_mask == 0)
print(f"\nFinal mask:")
print(f"  Size: {w}x{h}")
print(f"  Hand pixels: {white_pixels} ({100*white_pixels/(h*w):.1f}%)")
print(f"  Background pixels: {black_pixels} ({100*black_pixels/(h*w):.1f}%)")

#!/usr/bin/env python3
"""
Script to create a push hand mask from the push hand image.
The mask should be white where the hand is and black elsewhere.
"""
import cv2
import numpy as np

# Load the push hand image
hand_img = cv2.imread('docs/push_hand_example.png', cv2.IMREAD_UNCHANGED)

if hand_img is None:
    print("Error: Could not load push hand image")
    exit(1)

print(f"Push hand image shape: {hand_img.shape}")
print(f"Push hand image dtype: {hand_img.dtype}")

# Check if image has alpha channel
if len(hand_img.shape) == 3 and hand_img.shape[2] == 4:
    # Has alpha channel
    print("Image has alpha channel")
    
    # Get BGR and alpha channels
    bgr = hand_img[:, :, :3]
    alpha = hand_img[:, :, 3]
    
    print(f"Alpha min: {alpha.min()}, max: {alpha.max()}, mean: {alpha.mean():.1f}")
    
    # Convert to grayscale for additional analysis
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    
    # Method 1: Use alpha threshold
    # If alpha is very high everywhere, the image might have a white/gray background to remove
    if alpha.min() > 200:
        print("Alpha channel is uniformly high - using color-based detection")
        # Detect the hand based on color (not white/light gray)
        # Check color distribution
        print(f"BGR min: {bgr.min()}, max: {bgr.max()}, mean: {bgr.mean(axis=(0,1))}")
        
        # Gray/white background typically has RGB values > 220 (lowered threshold)
        # Also check for uniform color (low variance between channels)
        white_mask = np.all(bgr > 200, axis=2)
        mask = np.where(white_mask, 0, 255).astype(np.uint8)
        
        print(f"Detected background pixels: {np.sum(white_mask)} ({100*np.sum(white_mask)/white_mask.size:.1f}%)")
    else:
        # Use alpha channel with appropriate threshold
        # Typically hand pixels have alpha > 128, background has lower alpha
        mask = np.where(alpha > 128, 255, 0).astype(np.uint8)
    
else:
    # No alpha channel - convert to grayscale and threshold
    if len(hand_img.shape) == 3:
        gray = cv2.cvtColor(hand_img, cv2.COLOR_BGR2GRAY)
        bgr = hand_img
    else:
        gray = hand_img
        bgr = cv2.cvtColor(hand_img, cv2.COLOR_GRAY2BGR)
    
    # Detect white/light background
    white_mask = np.all(bgr > 200, axis=2)
    mask = np.where(white_mask, 0, 255).astype(np.uint8)

print(f"Initial mask - White pixels (hand): {np.sum(mask == 255)} ({100*np.sum(mask==255)/mask.size:.1f}%)")

# Apply minimal morphological operations to clean up small noise only
# Don't close gaps or we'll join hand with background
kernel_small = np.ones((2,2), np.uint8)
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel_small, iterations=1)

# Save the final mask (use the cleaned mask directly)
final_mask = mask
cv2.imwrite('docs/push_hand_mask.png', final_mask)
print("✅ Push hand mask created: docs/push_hand_mask.png")

# Show stats
h, w = final_mask.shape
white_pixels = np.sum(final_mask == 255)
black_pixels = np.sum(final_mask == 0)
print(f"Mask size: {w}x{h}")
print(f"White pixels (hand): {white_pixels} ({100*white_pixels/(h*w):.1f}%)")
print(f"Black pixels (background): {black_pixels} ({100*black_pixels/(h*w):.1f}%)")


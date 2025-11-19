#!/usr/bin/env python3
"""
Script to create an eraser mask from the eraser image.
The mask should be white where the eraser is and black elsewhere.
"""
import cv2
import numpy as np

# Load the eraser image
eraser_img = cv2.imread('docs/eraser.png', cv2.IMREAD_UNCHANGED)

if eraser_img is None:
    print("Error: Could not load eraser image")
    exit(1)

print(f"Eraser image shape: {eraser_img.shape}")
print(f"Eraser image dtype: {eraser_img.dtype}")

# Check if image has alpha channel
if len(eraser_img.shape) == 3 and eraser_img.shape[2] == 4:
    # Has alpha channel
    print("Image has alpha channel")
    
    # Get BGR and alpha channels
    bgr = eraser_img[:, :, :3]
    alpha = eraser_img[:, :, 3]
    
    # Convert to grayscale
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    
    # Create mask based on both alpha and luminance
    # The eraser should be non-white and have high alpha
    # Background should be white or low alpha
    
    # Method: detect skin-tone or eraser color (typically pink/beige)
    # and combine with alpha channel
    mask = np.where((alpha > 128) & (gray < 250), 255, 0).astype(np.uint8)
    
    # If still all white or all black, try different approach
    if np.sum(mask == 255) == mask.size or np.sum(mask == 0) == mask.size:
        print("Simple threshold failed, using edge-based detection")
        # Just use alpha channel with threshold
        mask = np.where(alpha > 10, 255, 0).astype(np.uint8)
else:
    # No alpha channel - convert to grayscale and threshold
    if len(eraser_img.shape) == 3:
        gray = cv2.cvtColor(eraser_img, cv2.COLOR_BGR2GRAY)
    else:
        gray = eraser_img
    
    # Create mask: white where eraser is (darker pixels), black for background (lighter)
    _, mask = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY_INV)

# Save the mask
cv2.imwrite('docs/eraser_mask.png', mask)
print("✅ Eraser mask created: docs/eraser_mask.png")

# Show stats
h, w = mask.shape
white_pixels = np.sum(mask == 255)
black_pixels = np.sum(mask == 0)
print(f"Mask size: {w}x{h}")
print(f"White pixels (eraser): {white_pixels} ({100*white_pixels/(h*w):.1f}%)")
print(f"Black pixels (background): {black_pixels} ({100*black_pixels/(h*w):.1f}%)")

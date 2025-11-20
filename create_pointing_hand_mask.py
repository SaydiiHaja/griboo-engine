#!/usr/bin/env python3
"""
Script to create a pointing hand mask from the pointing hand image.
The mask should be white where the hand is and black elsewhere.
"""
import cv2
import numpy as np

import os

# Define paths
INPUT_IMAGE = 'data/images/hand-point.jpg'
OUTPUT_MASK = 'data/images/hand-point-mask.png'

# Check if input exists
if not os.path.exists(INPUT_IMAGE):
    # Try png
    INPUT_IMAGE = 'data/images/hand-point.png'
    if not os.path.exists(INPUT_IMAGE):
        print(f"Error: Could not find pointing hand image at {INPUT_IMAGE}")
        # Create dummy for testing if needed, or just exit
        exit(1)

print(f"Processing {INPUT_IMAGE}...")

# Load the image
hand_img = cv2.imread(INPUT_IMAGE, cv2.IMREAD_UNCHANGED)

if hand_img is None:
    print("Error: Could not load image")
    exit(1)

print(f"Image shape: {hand_img.shape}")

# Check if image has alpha channel
if len(hand_img.shape) == 3 and hand_img.shape[2] == 4:
    # Has alpha channel
    print("Image has alpha channel")
    alpha = hand_img[:, :, 3]
    mask = np.where(alpha > 128, 255, 0).astype(np.uint8)
else:
    # No alpha channel - convert to grayscale and threshold
    # Assume white background
    if len(hand_img.shape) == 3:
        bgr = hand_img
    else:
        bgr = cv2.cvtColor(hand_img, cv2.COLOR_GRAY2BGR)
    
    # Detect white/light background
    # Adjust threshold as needed
    white_mask = np.all(bgr > 220, axis=2)
    mask = np.where(white_mask, 0, 255).astype(np.uint8)

# Apply minimal morphological operations to clean up noise
kernel = np.ones((3,3), np.uint8)
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=1)

# Save the mask
# Ensure directory exists
os.makedirs(os.path.dirname(OUTPUT_MASK), exist_ok=True)
cv2.imwrite(OUTPUT_MASK, mask)
print(f"✅ Pointing hand mask created: {OUTPUT_MASK}")

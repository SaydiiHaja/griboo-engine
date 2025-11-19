import cv2
import numpy as np
import os

# Paths
input_path = "/home/armel/.gemini/antigravity/brain/cc785b21-877f-4932-a59a-a8cf53203371/whiteboard_eraser_1763577241974.png"
output_dir = "data/images"
output_eraser = os.path.join(output_dir, "eraser.png")
output_mask = os.path.join(output_dir, "eraser-mask.png")

# Ensure output directory exists
os.makedirs(output_dir, exist_ok=True)

# Read image
img = cv2.imread(input_path)
if img is None:
    print(f"Error: Could not read image from {input_path}")
    exit(1)

# Resize if too large (e.g., keep width around 300px for better performance/quality balance)
target_width = 300
height, width = img.shape[:2]
if width > target_width:
    scale = target_width / width
    new_height = int(height * scale)
    img = cv2.resize(img, (target_width, new_height), interpolation=cv2.INTER_AREA)

# Create mask
# Convert to grayscale
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# Threshold to find white background
# Assuming white background is > 240
_, mask = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY_INV)

# Clean up mask (remove noise)
kernel = np.ones((3,3), np.uint8)
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

# Save eraser image
cv2.imwrite(output_eraser, img)
print(f"Saved eraser to {output_eraser}")

# Save mask
cv2.imwrite(output_mask, mask)
print(f"Saved mask to {output_mask}")

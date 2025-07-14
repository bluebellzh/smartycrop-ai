#!/usr/bin/env python3
"""Quick analysis of the image to understand its background"""

import numpy as np
from PIL import Image
import cv2

# Load image
img = Image.open('animal_moods.jpeg')
img_array = np.array(img.convert('RGB'))

# Sample corners
corner_size = 50
corners = [
    img_array[:corner_size, :corner_size],
    img_array[:corner_size, -corner_size:],
    img_array[-corner_size:, :corner_size],
    img_array[-corner_size:, -corner_size:]
]

print("Corner analysis:")
for i, corner in enumerate(corners):
    mean_color = np.mean(corner.reshape(-1, 3), axis=0)
    print(f"Corner {i+1}: RGB{tuple(mean_color.astype(int))}")

# Check overall darkness
print(f"\nImage stats:")
print(f"Min pixel value: {img_array.min()}")
print(f"Max pixel value: {img_array.max()}")
print(f"Mean pixel value: {img_array.mean():.1f}")

# Check edges
edge_size = 20
top_edge = img_array[:edge_size, :]
bottom_edge = img_array[-edge_size:, :]
left_edge = img_array[:, :edge_size]
right_edge = img_array[:, -edge_size:]

print(f"\nEdge colors:")
print(f"Top: RGB{tuple(np.mean(top_edge.reshape(-1, 3), axis=0).astype(int))}")
print(f"Bottom: RGB{tuple(np.mean(bottom_edge.reshape(-1, 3), axis=0).astype(int))}")
print(f"Left: RGB{tuple(np.mean(left_edge.reshape(-1, 3), axis=0).astype(int))}")
print(f"Right: RGB{tuple(np.mean(right_edge.reshape(-1, 3), axis=0).astype(int))}")

# Count black pixels
black_pixels = np.all(img_array < 30, axis=2)
black_count = np.sum(black_pixels)
total_pixels = img_array.shape[0] * img_array.shape[1]
black_percentage = (black_count / total_pixels) * 100

print(f"\nBlack pixel analysis:")
print(f"Black pixels (RGB < 30): {black_count:,} ({black_percentage:.1f}%)")

# Show a small sample of the top-left
print(f"\nTop-left 5x5 sample:")
for row in img_array[:5, :5]:
    for pixel in row:
        print(f"({pixel[0]:3},{pixel[1]:3},{pixel[2]:3})", end=" ")
    print()
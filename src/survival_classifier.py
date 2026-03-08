import cv2
import numpy as np
import rasterio

def is_sapling_alive(src, data, lon, lat, window=20):
    """Check if sapling is alive using pre-loaded raster data."""
    row, col = src.index(lon, lat)
    
    # Ensure bounds are valid
    h, w = data.shape
    r_start = max(0, row - window)
    r_end = min(h, row + window)
    c_start = max(0, col - window)
    c_end = min(w, col + window)
    
    patch = data[r_start:r_end, c_start:c_end]

    if patch.size == 0:
        return False

    mean_intensity = np.mean(patch)
    texture = np.std(patch)

    if mean_intensity > 90 and texture > 15:
        return True
    return False

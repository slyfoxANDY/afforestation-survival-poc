import cv2
import numpy as np
import rasterio
import geopandas as gpd
from shapely.geometry import Point

def detect_pits(op1_image_path, output_geojson):
    with rasterio.open(op1_image_path) as src:
        image = src.read(1)
        transform = src.transform

    image = cv2.normalize(image, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    blurred = cv2.GaussianBlur(image, (5, 5), 0)

    _, thresh = cv2.threshold(blurred, 120, 255, cv2.THRESH_BINARY_INV)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    points = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if 200 < area < 2000:
            M = cv2.moments(cnt)
            if M["m00"] == 0:
                continue
            cx = int(M["m10"] / M["m00"])
            cy = int(M["m01"] / M["m00"])

            lon, lat = rasterio.transform.xy(transform, cy, cx)
            points.append(Point(lon, lat))

    gdf = gpd.GeoDataFrame(geometry=points, crs="EPSG:4326")
    gdf.to_file(output_geojson, driver="GeoJSON")

    print(f"[✓] Detected {len(points)} pits")

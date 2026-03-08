import geopandas as gpd
import pandas as pd
import rasterio
from pit_detection import detect_pits
from survival_classifier import is_sapling_alive

OP1 = "data/op1_orthomosaic.tif"
OP3 = "data/op3_orthomosaic.tif"

PITS = "outputs/pit_points.geojson"
CSV = "outputs/survival_results.csv"

def run_pipeline():
    detect_pits(OP1, PITS)

    gdf = gpd.read_file(PITS)
    results = []

    alive = 0
    
    # Open raster once and read data
    with rasterio.open(OP3) as src:
        data = src.read(1)
        print(f"[✓] Loaded OP3 raster ({data.shape[0]}x{data.shape[1]})")
        
        for idx, row in gdf.iterrows():
            lon, lat = row.geometry.x, row.geometry.y
            status = is_sapling_alive(src, data, lon, lat)
            alive += int(status)

            results.append({
                "id": idx,
                "longitude": lon,
                "latitude": lat,
                "alive": status
            })
            
            if (idx + 1) % 1000 == 0:
                print(f"    Processed {idx + 1}/{len(gdf)} pits...")

    df = pd.DataFrame(results)
    df.to_csv(CSV, index=False)

    survival_pct = (alive / len(df)) * 100
    print(f"[✓] Survival Rate: {survival_pct:.2f}%")

if __name__ == "__main__":
    run_pipeline()

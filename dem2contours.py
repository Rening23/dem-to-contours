import os, zipfile, numpy as np, matplotlib.pyplot as plt
import rasterio
from rasterio.transform import Affine
from shapely.geometry import LineString
import geopandas as gpd
from google.colab import files

# -------- Parámetros editables --------
CONTOUR_INTERVAL = 5.0  # en unidades del DEM (p. ej., metros)
MAKE_3D_SNAPSHOT = True # deja True para guardar una captura 3D estática

# -------- 2) Subir DEM --------
print("Sube tu archivo .dem…")
uploaded = files.upload()
dem_path = next(iter(uploaded.keys()))
print("DEM:", dem_path)

# -------- 3) Cargar DEM y preparar coordenadas --------
with rasterio.open(dem_path) as dem:
    elevation = dem.read(1).astype(float)
    nodata = dem.nodatavals[0]
    if nodata is not None and not np.isnan(nodata):
        elevation[elevation == nodata] = np.nan

    transform: Affine = dem.transform
    height, width = elevation.shape

    # Matrices de coordenadas X,Y (centro de píxel), válidas incluso si hay rotación
    rows = np.arange(height)
    cols = np.arange(width)
    COLS, ROWS = np.meshgrid(cols, rows)

    # Fórmula general del affine: x = a*col + b*row + c ; y = d*col + e*row + f
    X = transform.a * COLS + transform.b * ROWS + transform.c + (transform.a + transform.b) * 0.5
    Y = transform.d * COLS + transform.e * ROWS + transform.f + (transform.d + transform.e) * 0.5

    # Extent para imshow (borde del raster)
    xmin, ymin, xmax, ymax = rasterio.transform.array_bounds(height, width, transform)

    crs = dem.crs

# -------- 4) Visualización 2D rápida --------
plt.figure(figsize=(8,6))
im = plt.imshow(elevation, extent=[xmin, xmax, ymin, ymax], origin='upper')
plt.title('DTM (DEM)')
plt.xlabel('X'); plt.ylabel('Y')
cb = plt.colorbar(im); cb.set_label('Elevación')
plt.gca().set_aspect('equal', adjustable='box')
plt.show()

# -------- 5) Curvas de nivel con Matplotlib y extracción a LineString --------
zmin = np.nanmin(elevation)
zmax = np.nanmax(elevation)
start = np.floor(zmin / CONTOUR_INTERVAL) * CONTOUR_INTERVAL
levels = np.arange(start, zmax + CONTOUR_INTERVAL, CONTOUR_INTERVAL)

# Matplotlib permite pasar X,Y 2D (coordenadas reales por píxel)
fig, ax = plt.subplots(figsize=(8,6))
cs = ax.contour(X, Y, elevation, levels=levels, linewidths=0.6)
ax.set_title(f'Curvas de nivel cada {CONTOUR_INTERVAL}')
ax.set_xlabel('X'); ax.set_ylabel('Y')
ax.set_aspect('equal', adjustable='box')
plt.clabel(cs, inline=True, fmt='%0.0f')
plt.show()

# Convertir colecciones de isolíneas en LineString
geoms = []
elev_vals = []
for lev, coll in zip(cs.levels, cs.collections):
    for path in coll.get_paths():
        v = path.vertices  # Nx2 (x,y) en coordenadas del mapa
        if v.shape[0] < 2:
            continue
        try:
            ls = LineString(v)
            if ls.is_empty or ls.length == 0:
                continue
            geoms.append(ls)
            elev_vals.append(float(lev))
        except Exception:
            # A veces hay paths degenerados: los ignoramos
            pass

gdf = gpd.GeoDataFrame({'elevation': elev_vals, 'geometry': geoms}, crs=crs)

# -------- 6) Guardar Shapefile y descargar ZIP --------
out_dir = "output"
os.makedirs(out_dir, exist_ok=True)
base = os.path.splitext(os.path.basename(dem_path))[0]
shp_path = os.path.join(out_dir, f"{base}_contours.shp")
gdf.to_file(shp_path, driver="ESRI Shapefile")  # esto crea .shp, .shx, .dbf, .prj

# Comprimir
zip_path = f"{base}_contours.zip"
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
    for ext in ('.shp', '.shx', '.dbf', '.prj', '.cpg'):
        f = os.path.join(out_dir, f"{base}_contours{ext}")
        if os.path.exists(f):
            zf.write(f, os.path.basename(f))

print("Descargando shapefile (ZIP)…")
files.download(zip_path) 
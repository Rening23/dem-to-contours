# dem-to-contours
Codigo en python y google colab para cargar un DTM, visualizarlo y generar y descargar las curvas de nivel al intervalo que se defina.
# DEM to Contours (Google Colab + Python)

Genera curvas de nivel (Shapefile) desde un DEM en minutos, 100% gratis (Colab).

## Uso rápido
1. Abre el notebook en Colab (botón arriba).
2. Sube tu `.dem`.
3. Ajusta `CONTOUR_INTERVAL`.
4. Ejecuta todo → descarga `*_contours.zip`.

## Requisitos (local opcional)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

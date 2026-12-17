# TravelSafe · Riesgo de viaje por carretera

Mapa web de riesgo para viajes por carretera en España. Eliges origen, destino, día y hora de salida y TravelSafe calcula la ruta, su **índice de riesgo de 0 a 100**, la mejor hora para salir, los puntos donde extremar la atención y las zonas a evitar, con el tiempo previsto a la hora de paso por cada tramo, los avisos de AEMET y las incidencias de la DGT en tiempo real.

**Web:** https://sinehcb.github.io/travelsafe/

Desde la ruta se puede:
- abrir la navegación en Google Maps, Waze o Apple Maps;
- descargar un **informe PDF** del viaje;
- descargar un **GPX** (OsmAnd, Garmin, TomTom) y un **KML** (Google My Maps, Google Earth) con toda la información de riesgo.

## Datos

| Datos | Fuente | Actualización |
|---|---|---|
| Accidentes con víctimas (microdatos 2022–2025) | DGT | anual |
| Incidencias en tiempo real (DATEX II) | DGT · Punto de Acceso Nacional | cada 15 min |
| Red de carreteras con puntos kilométricos | IGN / CNIG · Redes de Transporte (CC BY 4.0, scne.es) | anual |
| Avisos meteorológicos | AEMET, a través de MeteoAlarm | cada 15 min |
| Previsión a 14 días | Open-Meteo (CC BY 4.0) | cada 6 h |
| Cartografía base | Natural Earth · IGN (mapa base y PNOA) | estable |

La actualización la hace GitHub Actions (`.github/workflows/actualizar.yml` y `scripts/actualizar.py`) y publica la web en GitHub Pages. Los accidentes y la red de carreteras se regeneran una vez al año con los scripts de `scripts/anual/`.

## Cómo se calcula el índice

Para cada kilómetro de la ruta se compara la densidad y la gravedad de los accidentes con víctimas con la media de su tipo de vía, y se multiplica por factores de hora y día de la semana (obtenidos de los mismos datos de la DGT), del tiempo previsto a la hora de paso y de los avisos de AEMET vigentes. Índice = 100·(1 − e^(−R/1,9)).

El índice es orientativo: no predice accidentes ni sustituye a la información oficial de la DGT y de AEMET.

---
TravelSafe · iAcere

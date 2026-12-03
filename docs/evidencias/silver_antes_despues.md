# Silver: antes y después de la limpieza

Generado por `src/silver.py` el 03/12/2026 17:34.

| Fuente | Filas antes | Columnas antes | Filas después | Columnas después | Duplicados por clave (antes) |
|---|---|---|---|---|---|
| valenbisi | 517.054 | 14 | 515.440 | 13 | 331 |
| meteo | 1.607 | 10 | 1.172 | 8 | 435 |
| renfe_retrasos | 53.421 | 6 | 53.418 | 8 | 0 |
| renfe_avisos | 33.430 | 8 | 411 | 8 | 33019 |
| trafico | 900.438 | 7 | 900.438 | 5 | 0 |

## Detalle por fuente

### valenbisi

Nulos en el original: ninguno.

| Acción | Filas |
|---|---|
| Tipos corregidos (números, fechas, booleanos) y nombre sin prefijo numérico | 517.054 |
| Hora de actualización ilegible: se usa la hora de captura | 0 |
| Eliminadas: estación fuera de Valencia (299 'LABMAD', pruebas en un laboratorio de Madrid) | 1.337 |
| Eliminadas: bicis + anclajes libres mayor que el total (imposible) | 2 |
| Eliminadas: misma estación y misma actualización recogidas dos veces | 275 |
| Calculada anclajes_no_operativos (filas con alguno > 0) | 126.709 |

| Validación | Correcto |
|---|---|
| Clave estación + actualización única | Sí |
| Sin nulos en estación, hora, bicis y anclajes | Sí |
| Bicis y anclajes no negativos | Sí |
| Bicis + libres <= total | Sí |
| Todas las estaciones en Valencia | Sí |

### meteo

Nulos en el original: ninguno.

| Acción | Filas |
|---|---|
| Tipos corregidos | 1.607 |
| Eliminadas: mismo intervalo de 15 min leído en varias capturas (se queda la última) | 435 |

| Validación | Correcto |
|---|---|
| Un registro por intervalo | Sí |
| Temperatura entre -10 y 50 °C | Sí |
| Humedad entre 0 y 100 % | Sí |
| Precipitación y viento no negativos | Sí |

### renfe_retrasos

Nulos en el original: proxima_parada (226).

| Acción | Filas |
|---|---|
| Tipos corregidos y línea extraída de route_id | 53.421 |
| Eliminadas: route_id sin línea reconocible | 0 |
| Eliminadas: adelanto de más de 30 min (imposible en la práctica, error de la fuente) | 3 |
| Conservadas: retraso negativo de hasta 30 min (el tren va adelantado) | 1.809 |
| Conservadas: trenes cancelados (sin próxima parada) | 226 |
| Conservadas y marcadas: retraso > 60 min (poco habitual; revisar con los avisos) | 41 |
| Eliminadas: mismo tren repetido en la misma captura | 0 |

| Validación | Correcto |
|---|---|
| Clave captura + tren única | Sí |
| Todas las filas con línea | Sí |
| Retraso sin nulos | Sí |
| Retraso entre -30 min y 6 h | Sí |

### renfe_avisos

Nulos en el original: titulo (33430), lineas (23156), paradas (10816).

| Acción | Filas |
|---|---|
| Resumido: una fila por aviso con su primera y última aparición | 411 |
| Eliminada la columna 'titulo' (vacía en el 100 % de filas) y tabuladores del texto | 411 |

| Validación | Correcto |
|---|---|
| Un registro por aviso | Sí |
| Primera aparición <= última | Sí |

### trafico

Nulos en el original: denominacion (93552), estado (95501), idtramo (93552), fiwareid (42878), the_geom (900438).

| Acción | Filas |
|---|---|
| Tipos corregidos; eliminada la columna 'the_geom' (vacía) | 900.438 |
| Recuperado tramo_id desde 'fiwareid' cuando falta 'idtramo' | 93.552 |
| Conservadas con estado nulo (sin dato de la fuente, no es tráfico fluido) | 95.501 |
| Eliminadas: mismo tramo repetido en la misma captura | 0 |

| Validación | Correcto |
|---|---|
| Clave captura + gid única | Sí |
| Estado dentro de los códigos de la fuente (0-9) o nulo | Sí |

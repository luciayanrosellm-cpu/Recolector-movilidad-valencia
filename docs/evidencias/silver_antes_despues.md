# Silver: antes y después de la limpieza

Generado por `src/silver.py` el 01/12/2026 20:48.

| Fuente | Filas antes | Columnas antes | Filas después | Columnas después | Duplicados por clave (antes) |
|---|---|---|---|---|---|
| valenbisi | 475.254 | 14 | 473.915 | 13 | 56 |
| meteo | 1.415 | 10 | 1.035 | 8 | 380 |
| renfe_retrasos | 46.332 | 6 | 46.330 | 8 | 0 |
| renfe_avisos | 29.779 | 8 | 379 | 8 | 29400 |
| trafico | 796.950 | 7 | 796.950 | 5 | 0 |

## Detalle por fuente

### valenbisi

Nulos en el original: ninguno.

| Acción | Filas |
|---|---|
| Tipos corregidos (números, fechas, booleanos) y nombre sin prefijo numérico | 475.254 |
| Hora de actualización ilegible: se usa la hora de captura | 0 |
| Eliminadas: estación fuera de Valencia (299 'LABMAD', pruebas en un laboratorio de Madrid) | 1.337 |
| Eliminadas: bicis + anclajes libres mayor que el total (imposible) | 2 |
| Eliminadas: misma estación y misma actualización recogidas dos veces | 0 |
| Calculada anclajes_no_operativos (filas con alguno > 0) | 116.623 |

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
| Tipos corregidos | 1.415 |
| Eliminadas: mismo intervalo de 15 min leído en varias capturas (se queda la última) | 380 |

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
| Tipos corregidos y línea extraída de route_id | 46.332 |
| Eliminadas: route_id sin línea reconocible | 0 |
| Eliminadas: adelanto de más de 30 min (imposible en la práctica, error de la fuente) | 2 |
| Conservadas: retraso negativo de hasta 30 min (el tren va adelantado) | 1.793 |
| Conservadas: trenes cancelados (sin próxima parada) | 226 |
| Conservadas y marcadas: retraso > 60 min (poco habitual; revisar con los avisos) | 37 |
| Eliminadas: mismo tren repetido en la misma captura | 0 |

| Validación | Correcto |
|---|---|
| Clave captura + tren única | Sí |
| Todas las filas con línea | Sí |
| Retraso sin nulos | Sí |
| Retraso entre -30 min y 6 h | Sí |

### renfe_avisos

Nulos en el original: titulo (29779), lineas (20458), paradas (9815).

| Acción | Filas |
|---|---|
| Resumido: una fila por aviso con su primera y última aparición | 379 |
| Eliminada la columna 'titulo' (vacía en el 100 % de filas) y tabuladores del texto | 379 |

| Validación | Correcto |
|---|---|
| Un registro por aviso | Sí |
| Primera aparición <= última | Sí |

### trafico

Nulos en el original: denominacion (82800), estado (84525), idtramo (82800), fiwareid (37950), the_geom (796950).

| Acción | Filas |
|---|---|
| Tipos corregidos; eliminada la columna 'the_geom' (vacía) | 796.950 |
| Recuperado tramo_id desde 'fiwareid' cuando falta 'idtramo' | 82.800 |
| Conservadas con estado nulo (sin dato de la fuente, no es tráfico fluido) | 84.525 |
| Eliminadas: mismo tramo repetido en la misma captura | 0 |

| Validación | Correcto |
|---|---|
| Clave captura + gid única | Sí |
| Estado dentro de los códigos de la fuente (0-9) o nulo | Sí |

# Ensayo con la noche de 2023 (Ruglio vs. Evaristo)

Cortes reales: participación de @OficialCAP (13:00, 15:30, 18:30), informes oficiales 1 y 2 (imágenes de X
leídas por `model/ocr.py`, aritmética validada) y el primario completo de El País. Final: Montevideo Portal
22/11/2023 con 987 observados. Porcentajes sobre votos a fórmulas. K=5 se calibró con esta misma noche:
la cobertura real es optimista; mirar el ensayo sintético.

| Corte | Votos contados | f (votos) | Fórmula | Contado % | Proyección [10-90] | Final | P(pres.) | Consejo proy./real |
|---|---|---|---|---|---|---|---|---|
| 21:15 (21/64 mesas) | 1467 | 0.12 | ruglio | 48.13 | 47.7 [42.7-53.1] | 44.0 ✓ | 0.96 | 6/5 |
| 21:15 (21/64 mesas) | 1467 | 0.12 | evaristo | 37.15 | 36.8 [32.0-41.8] | 38.7 ✓ | 0.04 | 4/5 |
| 21:15 (21/64 mesas) | 1467 | 0.12 | novick | 12.07 | 11.9 [6.8-16.9] | 14.8 ✓ | 0.00 | 1/1 |
| 21:15 (21/64 mesas) | 1467 | 0.12 | tealdi | 2.66 | 2.7 [0.3-7.9] | 2.4 ✓ | 0.00 | 0/0 |
| 21:45 (40/64 mesas) | 5382 | 0.45 | ruglio | 46.15 | 45.9 [42.7-49.2] | 44.0 ✓ | 0.98 | 6/5 |
| 21:45 (40/64 mesas) | 5382 | 0.45 | evaristo | 37.89 | 37.6 [34.7-40.8] | 38.7 ✓ | 0.02 | 4/5 |
| 21:45 (40/64 mesas) | 5382 | 0.45 | novick | 13.43 | 13.4 [10.1-16.4] | 14.8 ✓ | 0.00 | 1/1 |
| 21:45 (40/64 mesas) | 5382 | 0.45 | tealdi | 2.53 | 2.6 [1.1-5.8] | 2.4 ✓ | 0.00 | 0/0 |
| 22:20 (64/64 mesas) | 11986 | 1.00 | ruglio | 44.48 | 44.4 [43.9-45.0] | 44.0 ✓ | 1.00 | 5/5 |
| 22:20 (64/64 mesas) | 11986 | 1.00 | evaristo | 38.65 | 38.6 [38.1-39.1] | 38.7 ✓ | 0.00 | 5/5 |
| 22:20 (64/64 mesas) | 11986 | 1.00 | novick | 14.46 | 14.4 [13.9-14.9] | 14.8 ✓ | 0.00 | 1/1 |
| 22:20 (64/64 mesas) | 11986 | 1.00 | tealdi | 2.41 | 2.4 [2.2-3.0] | 2.4 ✓ | 0.00 | 0/0 |

Cobertura del intervalo 10-90 en la noche real: 12/12.

## Ensayo sintético (300 noches con sesgo de orden de 5·(1-f)·U(0,3; 1,6) pts sobre una fórmula)

| f (votos contados) | Cobertura 10-90 (ideal 0,80) | Ganador acertado |
|---|---|---|
| 0.12 | 0.97 | 0.92 |
| 0.45 | 0.97 | 0.95 |
| 0.9 | 0.99 | 0.99 |

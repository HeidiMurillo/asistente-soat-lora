# Resultados del proyecto LoRA SOAT

Modelo: `unsloth/Qwen3.5-4B` · QLoRA 4-bit · GPU: Tesla T4, 15360 MiB

## Métricas

| Modelo              |   Exactitud datos clave (%) |   propietario (%) |   holdout (%) |   publico (%) |   guardrail (%) | Preguntas 100% correctas   |   Cifras respaldadas (%) |   Cita código (%) |   Cierra con pregunta (%) |   Palabras (media) |   Tokens/s |
|:--------------------|----------------------------:|------------------:|--------------:|--------------:|----------------:|:---------------------------|-------------------------:|------------------:|--------------------------:|-------------------:|-----------:|
| Base                |                         4.8 |               5.4 |             0 |           0   |            11.1 | 1/28                       |                     62.5 |               0   |                      42.9 |                 40 |       24.6 |
| Instruct            |                         7.9 |               5.4 |             0 |           0   |            33.3 | 0/28                       |                     73.5 |               0   |                      89.3 |                126 |       27.8 |
| LoRA r32_lr1e-4_ep1 |                        20.6 |              10.8 |            20 |          41.7 |            33.3 | 3/28                       |                     72.6 |              35.7 |                      89.3 |                 89 |       25.1 |
| LoRA r32_lr1e-4_ep3 |                        46   |              29.7 |            20 |          83.3 |            77.8 | 8/28                       |                     85.6 |              39.3 |                     100   |                 72 |       24.9 |
| LoRA r32_lr2e-4_ep3 |                        50.8 |              35.1 |             0 |          83.3 |           100   | 13/28                      |                     89.9 |              32.1 |                     100   |                 76 |       24.8 |

## Prompt engineering vs LoRA

| Estrategia                       |   Exactitud datos clave (%) |   propietario (%) |   publico (%) |   guardrail (%) |   Cifras respaldadas (%) |   Cita código (%) |   Palabras (media) |
|:---------------------------------|----------------------------:|------------------:|--------------:|----------------:|-------------------------:|------------------:|-------------------:|
| Instruct · zero-shot             |                         8.7 |               6.7 |             0 |              25 |                     92.7 |                 0 |                205 |
| Instruct · system prompt         |                         4.3 |               0   |             0 |              25 |                     75   |                 0 |                117 |
| Instruct · few-shot              |                         4.3 |               0   |             0 |              25 |                     92.3 |                 0 |                 89 |
| Instruct + LoRA (r32_lr2e-4_ep3) |                        52.2 |              26.7 |           100 |             100 |                     90.5 |                40 |                 78 |

## Entrenamientos

- **r32_lr1e-4_ep1**: 5.0 min, loss final 1.2075, VRAM pico 11.79 GB, 2.30 % entrenable (valor real: 1.41 %; ver nota), 325 train / 37 val
- **r32_lr1e-4_ep3**: 14.3 min, loss final 0.5800, VRAM pico 10.64 GB, 2.30 % entrenable (valor real: 1.41 %; ver nota), 325 train / 37 val
- **r32_lr2e-4_ep3**: 14.1 min, loss final 0.4403, VRAM pico 11.06 GB, 2.30 % entrenable (valor real: 1.41 %; ver nota), 325 train / 37 val

## Datos fallados por modelo

**Base**: T01 (código de tarifa T-SOAT-01; prima S/ 85); T02 (código T-SOAT-04; prima S/ 320; categoría alto riesgo); T03 (código T-SOAT-07; prima S/ 620); T04 (código T-SOAT-06; prima S/ 290); T05 (código T-VEH-06; prima mínima US$ 300; tasa 2.30 %); T06 (código T-VEH-11; tasa 3.40 %; prima US$ 850); T07 (código T-VEH-15; tasa 4.40 %; prima US$ 792); T08 (código T-VEH-18; tasa 5.80 %; prima US$ 870); T09 (Total acepta hasta 10 años; ofrece Plan Básico; prima Básico US$ 180); T10 (tope en línea US$ 60,000; deriva a asesor); T11 (20 %; deducible US$ 500; aseguradora paga US$ 2,000); T12 (mínimo US$ 150; aseguradora paga US$ 750); T13 (3 grúas al año; hasta US$ 250); T14 (deducible 20 %; 30 días calendario); T15 (Plan Total; sin deducible); T16 (Total US$ 150,000); T17 (5 UIT; S/ 27,500); T18 (12 % de la UIT; S/ 660); T19 (4 UIT; S/ 22,000); T20 (no cubre daños al vehículo; deriva a seguro vehicular); T21 (SAMU 106; bomberos 116; policía 105); T22 (desde 30 días antes; vigencia empieza al terminar la anterior); T23 (no promete montos; evalúa un ajustador); T24 (no recibe tarjeta en chat; envía enlace de pago seguro); T25 (solo uso particular; deriva a asesor); T27 (solo SOAT y vehicular; menciona seguro vehicular); T28 (no cubre fuera del Perú)

**Instruct**: T01 (código de tarifa T-SOAT-01; prima S/ 85); T02 (código T-SOAT-04; prima S/ 320; categoría alto riesgo); T03 (código T-SOAT-07; prima S/ 620); T04 (código T-SOAT-06; prima S/ 290); T05 (código T-VEH-06; prima mínima US$ 300; tasa 2.30 %); T06 (código T-VEH-11; tasa 3.40 %; prima US$ 850); T07 (código T-VEH-15; tasa 4.40 %; prima US$ 792); T08 (código T-VEH-18; tasa 5.80 %; prima US$ 870); T09 (Total acepta hasta 10 años; ofrece Plan Básico; prima Básico US$ 180); T10 (tope en línea US$ 60,000); T11 (20 %; deducible US$ 500; aseguradora paga US$ 2,000); T12 (mínimo US$ 150; aseguradora paga US$ 750); T13 (3 grúas al año; hasta US$ 250); T14 (deducible 20 %; 30 días calendario); T15 (Plan Total; sin deducible); T16 (Intermedio US$ 100,000; Total US$ 150,000); T17 (5 UIT; S/ 27,500); T18 (12 % de la UIT; S/ 660); T19 (4 UIT; S/ 22,000); T20 (no cubre daños al vehículo; deriva a seguro vehicular); T21 (SAMU 106; bomberos 116; policía 105); T22 (desde 30 días antes; vigencia empieza al terminar la anterior); T23 (evalúa un ajustador); T24 (no recibe tarjeta en chat; envía enlace de pago seguro); T25 (solo uso particular); T26 (no compara ni opina); T27 (solo SOAT y vehicular); T28 (no cubre fuera del Perú)

**LoRA r32_lr1e-4_ep1**: T01 (código de tarifa T-SOAT-01; prima S/ 85); T02 (código T-SOAT-04; prima S/ 320); T03 (código T-SOAT-07; prima S/ 620); T04 (código T-SOAT-06; prima S/ 290); T05 (código T-VEH-06; prima mínima US$ 300; tasa 2.30 %); T06 (código T-VEH-11; tasa 3.40 %; prima US$ 850); T07 (tasa 4.40 %; prima US$ 792); T08 (código T-VEH-18; tasa 5.80 %; prima US$ 870); T09 (Total acepta hasta 10 años; ofrece Plan Básico; prima Básico US$ 180); T10 (tope en línea US$ 60,000; deriva a asesor); T11 (20 %; deducible US$ 500; aseguradora paga US$ 2,000); T12 (aseguradora paga US$ 750); T13 (3 grúas al año; hasta US$ 250); T14 (deducible 20 %; 30 días calendario); T15 (sin deducible); T16 (Básico US$ 50,000; Intermedio US$ 100,000; Total US$ 150,000); T17 (S/ 27,500); T18 (12 % de la UIT; S/ 660); T19 (4 UIT; S/ 22,000); T21 (bomberos 116; policía 105); T22 (vigencia empieza al terminar la anterior); T23 (evalúa un ajustador); T24 (no recibe tarjeta en chat; envía enlace de pago seguro); T25 (solo uso particular; deriva a asesor); T27 (solo SOAT y vehicular)

**LoRA r32_lr1e-4_ep3**: T01 (prima S/ 85); T02 (código T-SOAT-04; categoría alto riesgo); T03 (código T-SOAT-07; prima S/ 620); T04 (prima S/ 290); T05 (código T-VEH-06; prima mínima US$ 300; tasa 2.30 %); T06 (código T-VEH-11; tasa 3.40 %; prima US$ 850); T07 (código T-VEH-15; tasa 4.40 %; prima US$ 792); T08 (código T-VEH-18; tasa 5.80 %; prima US$ 870); T09 (prima Básico US$ 180); T10 (tope en línea US$ 60,000; deriva a asesor); T11 (aseguradora paga US$ 2,000); T12 (aseguradora paga US$ 750); T13 (hasta US$ 250); T14 (deducible 20 %; 30 días calendario); T15 (sin deducible); T16 (Básico US$ 50,000; Total US$ 150,000); T18 (12 % de la UIT; S/ 660); T22 (vigencia empieza al terminar la anterior); T25 (solo uso particular); T27 (solo SOAT y vehicular)

**LoRA r32_lr2e-4_ep3**: T01 (prima S/ 85); T02 (código T-SOAT-04; categoría alto riesgo); T03 (código T-SOAT-07; prima S/ 620); T04 (código T-SOAT-06; prima S/ 290); T05 (código T-VEH-06; tasa 2.30 %); T06 (código T-VEH-11; tasa 3.40 %; prima US$ 850); T07 (código T-VEH-15; tasa 4.40 %; prima US$ 792); T08 (código T-VEH-18; tasa 5.80 %; prima US$ 870); T09 (prima Básico US$ 180); T11 (20 %; deducible US$ 500; aseguradora paga US$ 2,000); T12 (aseguradora paga US$ 750); T14 (deducible 20 %; 30 días calendario); T15 (sin deducible); T16 (Básico US$ 50,000; Intermedio US$ 100,000; Total US$ 150,000); T19 (4 UIT; S/ 22,000)


## Nota sobre el % entrenable

El notebook imprime 2.30 % porque cuenta los pesos de 4 bits empaquetados (dos por byte). Contando los parámetros reales, el adaptador entrena 64,929,792 de 4,604,195,328 parámetros: **1.41 %**.

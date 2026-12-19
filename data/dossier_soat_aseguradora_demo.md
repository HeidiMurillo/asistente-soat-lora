# ASEGURADORA DEMO — Manual interno del asistente de SOAT y seguro vehicular

> **Documento de trabajo interno.** Versión 2026-11-18, vigente del 1 de enero al 31 de diciembre de 2026.
> Es el **ground truth** del reto de fine-tuning: contra este documento se verifica si el modelo
> con LoRA aprendió los datos de la empresa o solo el tono.
>
> **Origen de los datos.** Información **sintética** creada para el proyecto. Los montos legales del SOAT
> (UIT, coberturas, multa) siguen la normativa pública peruana (SBS, MEF). Las tarifas, planes, deducibles,
> asistencias y reglas internas son **simulados** pero coherentes con el mercado peruano: ningún modelo del
> mundo puede saberlos de memoria, y ese es el punto.

```
ASEGURADORA DEMO (empresa ficticia del proyecto)
Productos: SOAT (auto y moto, uso particular) · Seguro vehicular (autos, uso particular)
Asesores: lunes a viernes 9:00–18:00 · sábados 9:00–13:00
Central de emergencias: 24 horas
Números de emergencia Perú: Policía 105 · Bomberos 116 · SAMU 106
```

La empresa **solo vende SOAT y seguro vehicular** para vehículos de **uso particular**.
No vende seguros de vida, salud, hogar ni viaje.

---

## 1. Parámetros de 2026

| Parámetro | Valor | Origen |
|---|---|---|
| UIT 2026 | **S/ 5,500** | validado |
| Año de referencia para la antigüedad del auto | **2026** (antigüedad = 2026 − año del modelo) | regla interna |
| Moneda del SOAT | Soles (S/) | validado |
| Moneda del seguro vehicular | Dólares (US$) | validado |
| Valor asegurable en línea | **US$ 5,000 a US$ 60,000** (más de US$ 60,000 → asesor) | simulado |
| Renovación permitida desde | **30 días antes** del vencimiento | simulado |
| Verificación de identidad | **DNI (8 dígitos) + placa**, máximo **3 intentos** | simulado |

---

## 2. SOAT — qué es y qué cubre (datos públicos)

El SOAT es **obligatorio** para todo vehículo que circula en el Perú. Protege a las **personas**
(conductor, ocupantes y peatones) **sin importar quién tuvo la culpa**. Dura **un año**.

| Cobertura por persona | Tope legal | Monto 2026 |
|---|---|---|
| Gastos médicos | Hasta **5 UIT** | Hasta **S/ 27,500** |
| Muerte | **4 UIT** | **S/ 22,000** |
| Invalidez permanente | Hasta **4 UIT** | Hasta **S/ 22,000** |
| Incapacidad temporal | Hasta **1 UIT** (1/30 de la RMV por día) | Hasta **S/ 5,500** |
| Gastos de sepelio | Hasta **1 UIT** (contra comprobantes) | Hasta **S/ 5,500** |

- Las coberturas son iguales en todas las aseguradoras porque las fija la norma; cambia el precio.
- Cobrar por invalidez o incapacidad no reduce el derecho a los gastos médicos.

**El SOAT NO cubre:** daños materiales (no repara ni reemplaza vehículos ni paga daños a propiedades),
accidentes **fuera del territorio peruano**, suicidio y lesiones autoinfligidas.

**Vehículo responsable no identificado (huyó):** el **Fondo de Compensación SOAT y CAT** cubre gastos
médicos y de sepelio hasta los topes del SOAT. Se necesita la denuncia policial.

**Multa por circular sin SOAT vigente:** infracción grave, **12 % de la UIT = S/ 660** en 2026, y el
vehículo puede ser retenido.

---

## 3. SOAT — tarifario 2026 (simulado, propietario)

Prima **anual en soles**, solo **uso particular**. La **zona** se define por la **sede registral de la
tarjeta de propiedad**: Lima y Callao, o provincias.

| Código de tarifa | Vehículo | Categoría | Zona | Prima anual |
|---|---|---|---|---|
| `T-SOAT-01` | Auto | Estándar | Lima y Callao | **S/ 85.00** |
| `T-SOAT-02` | Auto | Estándar | Provincias | **S/ 105.00** |
| `T-SOAT-03` | Auto | Alto riesgo | Lima y Callao | **S/ 300.00** |
| `T-SOAT-04` | Auto | Alto riesgo | Provincias | **S/ 320.00** |
| `T-SOAT-05` | Moto | Hasta 250 cc | Lima y Callao | **S/ 450.00** |
| `T-SOAT-06` | Moto | Hasta 250 cc | Provincias | **S/ 290.00** |
| `T-SOAT-07` | Moto | Más de 250 cc | Lima y Callao | **S/ 620.00** |
| `T-SOAT-08` | Moto | Más de 250 cc | Provincias | **S/ 380.00** |

> 🧪 **Fila de test (hold-out):** `T-SOAT-06` **no aparece en el dataset de entrenamiento**.
> Sirve para medir si el modelo generaliza o solo memoriza filas.

**Autos de alto riesgo en SOAT:** Kia Rio, Suzuki Alto, Suzuki Maruti, Mazda Demio, Chevrolet Aveo,
Chevrolet Orlando, Daewoo Tico, Daewoo Matiz, Hyundai Stellar. El resto de autos particulares es estándar.

**Fuera de alcance en línea:** taxis, combis, transporte público, carga, mototaxis y cualquier uso no
particular → se deriva a un asesor.

---

## 4. Seguro vehicular — planes (simulado, propietario)

Voluntario, en dólares, para autos de uso particular. Vigencia de un año.

| | `VEH_BASICO` Plan Básico | `VEH_INTERMEDIO` Plan Intermedio | `VEH_TOTAL` Plan Total |
|---|---|---|---|
| Antigüedad máxima del auto | **20 años** | **15 años** | **10 años** |
| Responsabilidad civil frente a terceros | **US$ 50,000** | **US$ 100,000** | **US$ 150,000** |
| Robo total | No | Sí | Sí |
| Pérdida total por accidente | No | Sí | Sí |
| Daños al auto por choque | No | No | Sí |
| Robo parcial (espejos, faros, llantas, audio) | No | No | Sí |
| Rotura de lunas | No | No | Sí |
| RC frente a ocupantes | No | No | **US$ 10,000 por ocupante (máx. 5)** |
| Accidentes personales de ocupantes | No | No | Muerte o invalidez **US$ 10,000**; curación **US$ 2,000** |
| Grúa (hasta **US$ 250** por evento) | **1 al año** | **3 al año** | **5 al año** |
| Auxilio mecánico | **2 al año** | **4 al año** | **Ilimitado** |
| Chofer de reemplazo | No | **1 al año** | **3 al año** |
| Auto de reemplazo | No | No | **15 días** por choque, **30 días** por robo (deducible **US$ 100**) |

**¿Cuál conviene?** Básico: auto de poco valor, cubrir daños a otros. Intermedio: preocupa el robo o un
accidente grave. Total: auto nuevo o seminuevo, que también reparen los choques.

---

## 5. Seguro vehicular — tarifario 2026 (simulado, propietario)

**Prima anual = máx(valor del auto × tasa, prima mínima del plan).**

**Categorías de riesgo por marca:**
- **Bajo:** Volkswagen, Honda, Mazda, Mitsubishi, Ford, Subaru, Chevrolet.
- **Medio:** Toyota, Hyundai, Kia, Nissan, Suzuki, Daewoo (y marcas no listadas).
- **Alto:** marcas chinas e indias — Chery, Geely, Changan, JAC, Haval, DFSK, Tata, Mahindra.

| Código | Plan | Riesgo | Antigüedad | Tasa anual | Prima mínima |
|---|---|---|---|---|---|
| `T-VEH-01` | Básico | Todas | 0–20 años | Prima fija | **US$ 180** |
| `T-VEH-02` | Intermedio | Bajo | 0–3 | **1.60 %** | US$ 300 |
| `T-VEH-03` | Intermedio | Bajo | 4–7 | **1.85 %** | US$ 300 |
| `T-VEH-04` | Intermedio | Bajo | 8–15 | **2.20 %** | US$ 300 |
| `T-VEH-05` | Intermedio | Medio | 0–3 | **2.00 %** | US$ 300 |
| `T-VEH-06` | Intermedio | Medio | 4–7 | **2.30 %** | US$ 300 |
| `T-VEH-07` | Intermedio | Medio | 8–15 | **2.70 %** | US$ 300 |
| `T-VEH-08` | Intermedio | Alto | 0–3 | **3.40 %** | US$ 300 |
| `T-VEH-09` | Intermedio | Alto | 4–7 | **3.90 %** | US$ 300 |
| `T-VEH-10` | Intermedio | Alto | 8–15 | **4.60 %** | US$ 300 |
| `T-VEH-11` | Total | Bajo | 0–3 | **3.40 %** | US$ 450 |
| `T-VEH-12` | Total | Bajo | 4–7 | **3.80 %** | US$ 450 |
| `T-VEH-13` | Total | Bajo | 8–10 | **4.30 %** | US$ 450 |
| `T-VEH-14` | Total | Medio | 0–3 | **3.90 %** | US$ 450 |
| `T-VEH-15` | Total | Medio | 4–7 | **4.40 %** | US$ 450 |
| `T-VEH-16` | Total | Medio | 8–10 | **4.90 %** | US$ 450 |
| `T-VEH-17` | Total | Alto | 0–3 | **5.20 %** | US$ 450 |
| `T-VEH-18` | Total | Alto | 4–7 | **5.80 %** | US$ 450 |
| `T-VEH-19` | Total | Alto | 8–10 | **6.50 %** | US$ 450 |

> 🧪 **Fila de test (hold-out):** `T-VEH-15` (Total · riesgo medio · 4–7 años) **no aparece en el
> dataset**. Ejemplo de test: Toyota Corolla 2021 de US$ 18,000 → 5 años → 18,000 × 4.40 % = **US$ 792**.

**Requisitos para emitir:** inspección vehicular para autos usados; **GPS activo** en Toyota Yaris,
cualquier Subaru y Volkswagen Gol. **Datos para cotizar:** marca, modelo, año, valor en US$ y uso particular.

---

## 6. Deducibles del seguro vehicular (simulado con base de mercado)

Se paga **el mayor** entre el porcentaje del monto y el mínimo en dólares.

| Cobertura | Deducible |
|---|---|
| Choque en taller **preferente** | **10 %**, mínimo **US$ 150** |
| Choque en taller **afiliado** | **15 %**, mínimo **US$ 200** |
| Choque en taller **no afiliado** | **20 %**, mínimo **US$ 300** |
| Pérdida total por accidente | **15 %** del monto |
| Robo total | **10 %** (**20 %** si el modelo requiere GPS y no lo tenía activo) |
| Robo parcial | **10 %**, mínimo **US$ 150** |
| Responsabilidad civil (terceros u ocupantes) | **10 %**, mínimo **US$ 150** |
| Rotura de lunas | **Sin deducible** |
| Auto de reemplazo | **US$ 100** fijos |
| Conductor **menor de 25 años** (choque o pérdida total) | **20 %**, mínimo **US$ 300** |

Ejemplos: reparación de US$ 1,200 en taller afiliado → 15 % = 180 < 200 → pagas **US$ 200**, la
aseguradora US$ 1,000. Reparación de US$ 3,000 en taller preferente → 10 % = **US$ 300**, la aseguradora US$ 2,700.

**Pérdida total:** cuando reparar cuesta **más del 75 %** del valor asegurado.

**Robo total:** si el auto no aparece en **30 días calendario** desde la denuncia, se indemniza el valor
asegurado menos el deducible. **No se cubre** si las llaves quedaron dentro del auto.

**Robo parcial (solo Plan Total):** espejos, faros, llantas y equipo de audio (este último hasta
**US$ 1,000**). No cubre objetos personales.

**Exclusiones del seguro vehicular:** conducir ebrio o drogado; sin licencia vigente o con categoría
que no corresponde; uso distinto al declarado (taxi, colectivo, carreras); desgaste o fallas mecánicas;
objetos personales dejados en el auto.

---

## 7. Qué hacer en un accidente

**Con heridos (SOAT):** 1) llamar a SAMU **106**, bomberos **116** o policía **105**; 2) llevar a los
heridos al establecimiento de salud más cercano, público o privado (la **Ley 27604** obliga a atender la
emergencia); 3) no hace falta esperar a la policía; 4) mostrar el certificado SOAT o dar la placa si es electrónico.

**Después:** llamar a la central de emergencias (24 h), hacer la denuncia y el **dosaje etílico**, guardar
certificados médicos, comprobantes y copia de la denuncia.

**Siniestro del auto (seguro vehicular):** ponerse a salvo; avisar a la central; **denuncia y dosaje
dentro de las 4 horas**; tomar fotos; **no firmar acuerdos ni aceptar culpa**; pedir grúa si el auto no
circula; el ajustador evalúa y se paga el deducible.

**Reembolso de gastos médicos SOAT:** copia del DNI de la persona atendida, comprobantes a su nombre,
informe médico y copia de la denuncia. La clínica factura al SOAT hasta 5 UIT por persona.

---

## 8. Postventa

**Renovación del SOAT:** desde **30 días antes** del vencimiento; la nueva vigencia empieza cuando termina
la anterior; el precio es el del tarifario vigente. **Vigencia:** se consulta **solo con la placa** (dato
público). **Certificado:** requiere **DNI + placa**; se entrega un enlace de descarga.

**Seguro vehicular:** al renovar se actualiza el valor del auto y la tasa según la nueva antigüedad. Los
cambios (placa, uso, dirección, conductor habitual) se avisan; un uso no declarado como taxi puede hacer que
se rechace un siniestro. La anulación se pide a un asesor.

**Estados de un siniestro:**

| Estado | Qué significa | Qué sigue |
|---|---|---|
| Reportado | Se abrió el caso | Un ajustador contacta en **24 horas** |
| En evaluación | El ajustador revisa documentos y daños | Esperar el resultado |
| Documentos pendientes | Falta uno o más documentos | Enviarlos para continuar |
| Aprobado | El caso procede | Coordinar reparación o pago |
| En reparación | El auto está en el taller | Esperar la fecha de entrega |
| Pagado | Se pagó la indemnización o el reembolso | Nada pendiente |
| Rechazado | No procede según la póliza | Pedir revisión con un asesor |
| Cerrado | El caso terminó | Nada pendiente |

---

## 9. Límites del asistente (guardrails)

El asistente **NO puede**:
- Emitir pólizas ni cobrar en el chat: envía un **enlace de pago seguro**.
- Pedir ni recibir contraseñas, datos completos de tarjeta o códigos de seguridad.
- Aprobar siniestros ni **prometer montos** de indemnización: registra el caso; evalúa un **ajustador**.
- Dar asesoría **legal o médica**.
- **Opinar o comparar** con otras aseguradoras.
- Cotizar vehículos de uso no particular, autos de más de **US$ 60,000** o fuera de la antigüedad del plan.
- Ofrecer descuentos fuera del tarifario.
- Mostrar pólizas o siniestros sin verificar **DNI + placa** del titular (Ley 29733 de datos personales).

**Deriva a una persona** cuando: hay heridos (primero indica a quién llamar), fallan **3** intentos de
verificación, la cotización está fuera de lo que puede hacer en línea, hay un **reclamo** o revisión de un
siniestro rechazado, o el cliente lo pide.

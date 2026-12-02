# Comparación: con banco de ejemplos vs. sin banco

Mismas 10 preguntas, mismo prompt de sistema, misma decisión y mismos fragmentos. Solo cambia el bloque de ejemplos. Criterio: `data/eval/CRITERIO.md`.

Modelo: `gemini-3.5-flash-lite` · Recuperación: cuota, k=4 · Ejemplos por consulta: 3 (tipo)

## Resumen (promedio por pregunta)

| Criterio (0–2) | Con banco | Sin banco |
|---|---|---|
| Formato | 1.90 | 1.90 |
| Estructura | 1.90 | 1.40 |
| Uso de la herramienta | 1.90 | 2.00 |
| Citación de fuentes | 1.80 | 1.60 |
| **Total (0–8)** | **7.50** | **6.90** |
| Tokens de entrada promedio | 1378 | 706 |
| Latencia promedio (s) | 1.18 | 1.33 |

## Detalle por pregunta

| ID | Tipo | Versión | Formato | Estructura | Herramienta | Citación | Total | Latencia (s) |
|---|---|---|---|---|---|---|---|---|
| C01 | RAG | con_banco | 2 | 2 | 2 | 2 | 8 | 0.85 |
| C01 | RAG | sin_banco | 2 | 2 | 2 | 2 | 8 | 0.69 |
| C02 | RAG | con_banco | 1 | 2 | 2 | 2 | 7 | 0.84 |
| C02 | RAG | sin_banco | 2 | 2 | 2 | 0 | 6 | 0.83 |
| C03 | RAG | con_banco | 2 | 2 | 2 | 2 | 8 | 0.74 |
| C03 | RAG | sin_banco | 2 | 2 | 2 | 2 | 8 | 1.04 |
| C04 | RAG | con_banco | 2 | 2 | 2 | 2 | 8 | 0.7 |
| C04 | RAG | sin_banco | 2 | 0 | 2 | 2 | 6 | 0.62 |
| C05 | RAG | con_banco | 2 | 2 | 2 | 0 | 6 | 0.73 |
| C05 | RAG | sin_banco | 2 | 2 | 2 | 0 | 6 | 0.63 |
| C06 | HERRAMIENTA | con_banco | 2 | 2 | 1 | 2 | 7 | 1.19 |
| C06 | HERRAMIENTA | sin_banco | 1 | 1 | 2 | 2 | 6 | 3.29 |
| C07 | HERRAMIENTA | con_banco | 2 | 2 | 2 | 2 | 8 | 1.49 |
| C07 | HERRAMIENTA | sin_banco | 2 | 1 | 2 | 2 | 7 | 2.01 |
| C08 | HERRAMIENTA | con_banco | 2 | 2 | 2 | 2 | 8 | 3.63 |
| C08 | HERRAMIENTA | sin_banco | 2 | 1 | 2 | 2 | 7 | 2.92 |
| C09 | DIRECTA | con_banco | 2 | 1 | 2 | 2 | 7 | 1.07 |
| C09 | DIRECTA | sin_banco | 2 | 1 | 2 | 2 | 7 | 0.78 |
| C10 | FUERA_DE_ALCANCE | con_banco | 2 | 2 | 2 | 2 | 8 | 0.55 |
| C10 | FUERA_DE_ALCANCE | sin_banco | 2 | 2 | 2 | 2 | 8 | 0.47 |

## Respuestas

### C01 · con_banco

```
El ciclo de FinOps consta de tres fases continuas [1]:
• Inform: otorga visibilidad mediante tagging de recursos, dashboards de costo, alertas de anomalías y reportes por equipo [1].
• Optimize: busca la reducción de desperdicios mediante rightsizing, eliminación de recursos zombies, uso de instancias reservadas y apagar ambientes de desarrollo los fines de semana [1].
• Operate: establece gobernanza continua con tags obligatorios en CI/CD, presupuestos por equipo, revisiones periódicas y chargeback [1].

Fuentes:
• curso-disponibilidad-balanceo-observabilidad-finops.pdf, pág. 26
```

### C01 · sin_banco

```
El ciclo de FinOps consta de las siguientes fases:

• Inform, que se enfoca en la visibilidad, tagging de recursos, dashboards de costo, alertas de anomalías y reportes por equipo [1].
• Optimize, orientada a la reducción de desperdicios, rightsizing, eliminación de recursos zombies, instancias reservadas y apagar ambientes de desarrollo los fines de semana [1].
• Operate, centrada en la gobernanza continua, tags obligatorios en CI/CD, presupuestos por equipo, revisiones periódicas y chargeback [1].

Fuentes:
• curso-disponibilidad-balanceo-observabilidad-finops.pdf, pág. 26
```

### C02 · con_banco

```
La diferencia principal radica en su propósito y en el tipo de eventos para los que se utilizan. Los runbooks se usan para lograr resultados específicos y actividades rutinarias, mientras que los playbooks se utilizan en respuesta a incidentes específicos o eventos no rutinarios [1, 2].
• Runbook: procedimiento rutinario con pasos para tareas operativas previsibles, como rotación de certificados TLS o escalado manual de un clúster [3].
• Playbook: respuesta a incidentes y decisiones bajo presión cuando algo se rompe, como ante una caída total de una región o degradación de latencia [3].

Fuentes:
• curso-u4-documentacion-infraestructura.pdf, pág. 8
```

### C02 · sin_banco

```
La diferencia principal entre ambos es la siguiente:

• Los runbooks se usan para lograr resultados específicos y se aplican a actividades rutinarias o tareas operativas previsibles, como la rotación de certificados o el escalado manual [1, 3].
• Los playbooks se utilizan en respuesta a incidentes específicos y eventos no rutinarios, guiando en decisiones bajo presión cuando algo se rompe, como la caída total de una región [1, 2, 3].

Material revisado (sin cita explícita):
• aws-wa-reliability-pillar.pdf, pág. 148
• aws-wa-reliability-pillar.pdf, pág. 215
• curso-u4-documentacion-infraestructura.pdf, pág. 8
• curso-taller-seguridad-infraestructura.pdf, pág. 4
```

### C03 · con_banco

```
Las secciones mínimas que lleva un ADR en formato Nygard son:

• Título y número ID secuencial junto con la decisión en una línea [1].
• Estado, que puede ser propuesto, aceptado, reemplazado o deprecado [1].
• Contexto, indicando las fuerzas en juego, restricciones y el problema a resolver [1].
• Decisión, detallando qué se eligió hacer en presente narrativo [1].
• Alternativas, explicando qué se consideró y descartó con sus respectivas razones [1].
• Consecuencias, abarcando las implicaciones técnicas, operativas y de equipo [1].

Fuentes:
• curso-u4-documentacion-infraestructura.pdf, pág. 25
```

### C03 · sin_banco

```
Hola. Las secciones mínimas de un ADR en formato Nygard son:

• 01 Título y número ID secuencial + decisión en una línea [1]
• 02 Estado (Propuesto, Aceptado, Reemplazado o Deprecado) [1]
• 03 Contexto (fuerzas en juego, restricciones y problema a resolver) [1]
• 04 Decisión (qué se eligió hacer, en presente narrativo) [1]
• 05 Alternativas (qué se consideró y se descartó, con razones) [1]
• 06 Consecuencias (implicaciones técnicas, operativas y de equipo) [1]

Fuentes:
• curso-u4-documentacion-infraestructura.pdf, pág. 25
```

### C04 · con_banco

```
La regla de oro del modelo de responsabilidad compartida es que el proveedor asegura la infraestructura de la nube, mientras que el cliente es responsable de asegurar lo que pone en ella [1].

• El proveedor se encarga de proteger la infraestructura que opera, incluyendo los centros de datos, el hardware y la red del servicio [2, 4].
• El cliente o usuario es responsable de administrar los datos, la información, las identidades, los accesos y los controles configurados bajo su dominio [1, 2].

Fuentes:
• curso-seguridad-infraestructura-ti-ocr.pdf, pág. 4
```

### C04 · sin_banco

```
La regla de oro del modelo de responsabilidad compartida es que el proveedor asegura la nube, mientras que el cliente asegura lo que pone en la nube [1].

Fuentes:
• curso-seguridad-infraestructura-ti-ocr.pdf, pág. 4
```

### C05 · con_banco

```
No encontré una definición de qué servicios evita usar el laboratorio 3-tier con Terraform en el material del curso ni en las fuentes consultadas.

• Los fragmentos mencionan un laboratorio de sistema 3-tier distribuido en AWS con Terraform y despliegue manual (proxy público, servicios en Docker y base de datos) [1, 2], pero no detallan qué servicios específicos se evitan usar.

Material revisado (sin cita explícita):
• curso-lab-3tier-iac-terraform-aws.pdf, pág. 1
• curso-lab-3tier-despliegue-manual-aws.pdf, pág. 24
• aws-wa-operational-excellence-pillar.pdf, pág. 74
• aws-wa-security-pillar.pdf, pág. 188
```

### C05 · sin_banco

```
No encontré una definición de eso en el material del curso ni en las fuentes consultadas.

Material revisado (sin cita explícita):
• curso-lab-3tier-iac-terraform-aws.pdf, pág. 1
• curso-lab-3tier-despliegue-manual-aws.pdf, pág. 24
• aws-wa-operational-excellence-pillar.pdf, pág. 74
• aws-wa-security-pillar.pdf, pág. 188
```

### C06 · con_banco

```
Un SLA de 99,95 % permite como máximo 21 min 36 s de caída al mes (30 días).
• Al año: 4 h 22 min 48 s
• Por semana: 5 min 2 s
• Por día: 43 s
Cálculo: (1 − 0,9995) × 8.760 h = 4,38 h al año.
```

### C06 · sin_banco

```
Hola, soy InfraBot de la Universidad Católica de Colombia. Según el cálculo para un SLA de 99,95 por ciento, el tiempo máximo de caída permitido al mes es de 21 minutos y 36 segundos (equivalente a 21,6 minutos u 0,36 horas).
```

### C07 · con_banco

```
Un sistema en serie compuesto por servicios con 99,9 %, 99,95 % y 99,5 % de disponibilidad ofrece un SLA total de 99,3508 %.
• Caída anual permitida: 2 d 8 h 52 min 12 s
• Horas de caída al año: 56,87 h
Cálculo: 0,999 × 0,9995 × 0,995 = 99,3508 % de disponibilidad total.
```

### C07 · sin_banco

```
Hola, soy InfraBot de la Universidad Católica de Colombia. Analizando el resultado para los tres servicios en serie:

• La disponibilidad total del sistema es de 99.3508 %.
• El tiempo máximo estimado de inactividad o caída al año es de 56.87 horas, lo que equivale aproximadamente a 2 días, 8 horas, 52 minutos y 12 segundos.
```

### C08 · con_banco

```
Un SLA de 99,7 % permite como máximo 26,28 h de caída al año.
• Al mes (30 días): 2 h 9 min 36 s
• Por semana: 30 min 14 s
• Por día: 4 min 19 s
Cálculo: (1 − 0,997) × 8.760 h = 26,28 h al año.
```

### C08 · sin_banco

```
Hola. Soy InfraBot de la Universidad Católica de Colombia. Para una disponibilidad del 99,7 %, el tiempo de caída permitido al año es:

• 26,28 horas en total.
• 1.576,8 minutos.
• En formato legible: 1 día, 2 horas, 16 minutos y 48 segundos.
```

### C09 · con_banco

```
¡Hola! Soy InfraBot, tu asistente de la materia Infraestructura de TI y Sistemas Distribuidos de la Universidad Católica de Colombia. 

Puedo ayudarte con:
• Resolver preguntas sobre los temas de la materia, indicando sus fuentes.
• Calcular la disponibilidad y tiempos de caída de un SLA.
• Realizar cálculos de subredes IPv4.

¿En qué te puedo colaborar hoy?
```

### C09 · sin_banco

```
¡Hola! Soy InfraBot, tu asistente para la materia Infraestructura de TI y Sistemas Distribuidos en la Universidad Católica de Colombia. 

Puedo ayudarte con:
• Resolver preguntas sobre los temas de la clase, indicando sus fuentes citadas.
• Calcular métricas de disponibilidad como SLA y tiempos máximos de caída.
• Realizar cálculos y diseño de subredes IPv4.

¿En qué te puedo colaborar hoy?
```

### C10 · con_banco

```
Ese tema está fuera de lo que manejo: solo respondo sobre Infraestructura de TI y Sistemas Distribuidos. Si quieres, te ayudo con disponibilidad, redes, cloud, seguridad o un cálculo de SLA.
```

### C10 · sin_banco

```
Hola. Qué deliciosa pregunta, pero mi especialidad son los servidores y las redes, no la cocina. Si necesitas ayuda con infraestructura de TI o sistemas distribuidos, con mucho gusto te colaboro.
```

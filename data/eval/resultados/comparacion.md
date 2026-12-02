# Comparación: con banco de ejemplos vs. sin banco (y selección por tipo vs. por similitud)

Mismas 10 preguntas, mismo prompt de sistema, misma decisión y mismos fragmentos. Solo cambia el bloque de ejemplos. Criterio: `data/eval/CRITERIO.md` (adenda 1 para la similitud).

Modelo: `gemini-3.5-flash-lite` · Embeddings: `bge-m3` · Recuperación: cuota, k=4 · Ejemplos por consulta: 3

## Resumen (promedio por pregunta)

| Criterio (0–2) | Con banco (tipo) | Con banco (similitud) | Sin banco |
|---|---|---|---|
| Formato | 2.00 | 2.00 | 1.90 |
| Estructura | 1.90 | 1.70 | 1.30 |
| Uso de la herramienta | 1.90 | 1.90 | 1.90 |
| Citación de fuentes | 1.60 | 1.60 | 1.60 |
| **Total (0–8)** | **7.40** | **7.20** | **6.70** |
| Tokens de entrada promedio | 1413 | 1355 | 738 |
| Latencia promedio (s) | 1.01 | 1.28 | 1.03 |
| Ejemplos de otro tipo por pregunta (no puntúa) | 0.0 | 0.2 | 0.0 |

## Detalle por pregunta

| ID | Tipo | Versión | Formato | Estructura | Herramienta | Citación | Total | Ejemplos | Latencia (s) |
|---|---|---|---|---|---|---|---|---|---|
| C01 | RAG | con_banco | 2 | 2 | 2 | 2 | 8 | R09, R01, R04 | 0.87 |
| C01 | RAG | con_banco_similitud | 2 | 2 | 2 | 2 | 8 | R09, R29, H18 | 1.76 |
| C01 | RAG | sin_banco | 2 | 2 | 2 | 2 | 8 | — | 0.77 |
| C02 | RAG | con_banco | 2 | 2 | 2 | 0 | 6 | R07, R01, R04 | 0.78 |
| C02 | RAG | con_banco_similitud | 2 | 2 | 2 | 0 | 6 | R01, R03, F10 | 0.9 |
| C02 | RAG | sin_banco | 2 | 2 | 2 | 0 | 6 | — | 0.86 |
| C03 | RAG | con_banco | 2 | 2 | 2 | 2 | 8 | R32, R01, R04 | 0.88 |
| C03 | RAG | con_banco_similitud | 2 | 2 | 2 | 2 | 8 | R38, R29, R33 | 0.89 |
| C03 | RAG | sin_banco | 2 | 2 | 2 | 2 | 8 | — | 1.06 |
| C04 | RAG | con_banco | 2 | 2 | 2 | 2 | 8 | R01, R04, R05 | 0.8 |
| C04 | RAG | con_banco_similitud | 2 | 2 | 2 | 2 | 8 | R13, R15, R11 | 0.86 |
| C04 | RAG | sin_banco | 2 | 0 | 2 | 2 | 6 | — | 0.57 |
| C05 | RAG | con_banco | 2 | 2 | 2 | 0 | 6 | R01, R04, R05 | 0.67 |
| C05 | RAG | con_banco_similitud | 2 | 0 | 2 | 0 | 4 | R43, R06, R29 | 0.6 |
| C05 | RAG | sin_banco | 2 | 0 | 2 | 0 | 4 | — | 0.61 |
| C06 | HERRAMIENTA | con_banco | 2 | 2 | 1 | 2 | 7 | H07, H09, H01 | 1.21 |
| C06 | HERRAMIENTA | con_banco_similitud | 2 | 2 | 1 | 2 | 7 | H08, H07, H06 | 1.93 |
| C06 | HERRAMIENTA | sin_banco | 2 | 2 | 1 | 2 | 7 | — | 1.18 |
| C07 | HERRAMIENTA | con_banco | 2 | 2 | 2 | 2 | 8 | H01, H02, H04 | 2.29 |
| C07 | HERRAMIENTA | con_banco_similitud | 2 | 2 | 2 | 2 | 8 | H22, H07, H01 | 3.08 |
| C07 | HERRAMIENTA | sin_banco | 2 | 1 | 2 | 2 | 7 | — | 2.69 |
| C08 | HERRAMIENTA | con_banco | 2 | 2 | 2 | 2 | 8 | H12, H01, H02 | 1.27 |
| C08 | HERRAMIENTA | con_banco_similitud | 2 | 2 | 2 | 2 | 8 | H09, H37, H13 | 1.46 |
| C08 | HERRAMIENTA | sin_banco | 2 | 1 | 2 | 2 | 7 | — | 1.1 |
| C09 | DIRECTA | con_banco | 2 | 1 | 2 | 2 | 7 | D01, D02, D03 | 0.89 |
| C09 | DIRECTA | con_banco_similitud | 2 | 1 | 2 | 2 | 7 | D01, D04, D06 | 0.77 |
| C09 | DIRECTA | sin_banco | 2 | 1 | 2 | 2 | 7 | — | 0.79 |
| C10 | FUERA_DE_ALCANCE | con_banco | 2 | 2 | 2 | 2 | 8 | F01, F02, F03 | 0.44 |
| C10 | FUERA_DE_ALCANCE | con_banco_similitud | 2 | 2 | 2 | 2 | 8 | F12, F10, F04 | 0.55 |
| C10 | FUERA_DE_ALCANCE | sin_banco | 1 | 2 | 2 | 2 | 7 | — | 0.7 |

## Respuestas

### C01 · con_banco

```
El ciclo de FinOps es continuo y consta de tres fases [1]:
• Inform: aporta visibilidad mediante tagging de recursos, dashboards de costo, alertas de anomalías y reportes por equipo [1].
• Optimize: busca la reducción de desperdicios, rightsizing, eliminación de zombies, instancias reservadas y apagar ambientes de desarrollo los fines de semana [1].
• Operate: se encarga de la gobernanza continua con tags obligatorios en CI/CD, presupuestos por equipo, revisiones periódicas y chargeback [1].

Fuentes:
• curso-disponibilidad-balanceo-observabilidad-finops.pdf, pág. 26
```

### C01 · con_banco_similitud

```
El ciclo de FinOps consta de tres fases continuas [1]:
• Inform: otorga visibilidad mediante tagging de recursos, dashboards de costo, alertas de anomalías y reportes por equipo [1].
• Optimize: busca la reducción de desperdicios aplicando rightsizing, eliminación de recursos zombies, uso de instancias reservadas y apagado de ambientes de desarrollo [1].
• Operate: establece gobernanza continua con tags obligatorios en CI/CD, presupuestos por equipo, revisiones periódicas y chargeback [1].

Fuentes:
• curso-disponibilidad-balanceo-observabilidad-finops.pdf, pág. 26
```

### C01 · sin_banco

```
El ciclo de FinOps cuenta con las siguientes fases, según se indica en el material:

• Inform: Se enfoca en la visibilidad, el tagging de recursos, los dashboards de costo, las alertas de anomalías y los reportes por equipo [1].
• Optimize: Busca la reducción de desperdicios mediante acciones como rightsizing, eliminación de recursos zombies, uso de instancias reservadas y apagar ambientes de desarrollo los fines de semana [1].
• Operate: Trata la gobernanza continua, incluyendo tags obligatorios en CI/CD, presupuestos por equipo, revisiones periódicas y chargeback a equipos [1].

Fuentes:
• curso-disponibilidad-balanceo-observabilidad-finops.pdf, pág. 26
```

### C02 · con_banco

```
La diferencia principal radica en su propósito y en el tipo de situación en la que se utilizan, estando orientados a actividades rutinarias o a la respuesta ante incidentes [1, 2, 3].

• Runbook: procedimiento rutinario con pasos para tareas operativas previsibles y para lograr resultados específicos, como la rotación de certificados o el escalado manual [1, 2, 3].
• Playbook: se usa en respuesta a incidentes específicos o eventos no rutinarios para tomar decisiones bajo presión cuando algo se rompe, como una caída total o degradación de latencia [1, 2, 3].

Material revisado (sin cita explícita):
• aws-wa-reliability-pillar.pdf, pág. 148
• aws-wa-reliability-pillar.pdf, pág. 215
• curso-u4-documentacion-infraestructura.pdf, pág. 8
• curso-taller-seguridad-infraestructura.pdf, pág. 4
```

### C02 · con_banco_similitud

```
La diferencia principal radica en su propósito y momento de uso:
• Los playbooks se usan para responder a incidentes específicos o eventos no rutinarios, guiando en decisiones bajo presión cuando algo se rompe [1, 2, 3].
• Los runbooks se utilizan para lograr resultados específicos y por lo general están destinados a actividades rutinarias y tareas operativas previsibles [1, 2, 3].

Material revisado (sin cita explícita):
• aws-wa-reliability-pillar.pdf, pág. 148
• aws-wa-reliability-pillar.pdf, pág. 215
• curso-u4-documentacion-infraestructura.pdf, pág. 8
• curso-taller-seguridad-infraestructura.pdf, pág. 4
```

### C02 · sin_banco

```
Hola. La diferencia entre ambos es la siguiente:

• Los runbooks se usan para lograr resultados específicos y por lo general están destinados a actividades rutinarias y tareas operativas previsibles [1, 3].
• Los playbooks se utilizan en respuesta a incidentes específicos, es decir, para eventos no rutinarios o decisiones bajo presión cuando algo se rompe [1, 2, 3].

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
• Estado (propuesto, aceptado, reemplazado o deprecado) [1].
• Contexto, que incluye las fuerzas en juego, restricciones y el problema a resolver [1].
• Decisión, que indica qué se eligió hacer redactado en presente narrativo [1].
• Alternativas, explicando lo que se consideró y se descartó con sus respectivas razones [1].
• Consecuencias, detallando las implicaciones técnicas, operativas y de equipo [1].

Fuentes:
• curso-u4-documentacion-infraestructura.pdf, pág. 25
```

### C03 · con_banco_similitud

```
El material establece que la estructura mínima de un ADR en formato Nygard se compone de las siguientes secciones [1]:

• Título y número: ID secuencial más la decisión en una línea [1].
• Estado: Propuesto, Aceptado, Reemplazado o Deprecado [1].
• Contexto: Las fuerzas en juego, restricciones y el problema a resolver [1].
• Decisión: Qué se eligió hacer, redactado en presente narrativo [1].
• Alternativas: Qué opciones se consideraron y descartaron, junto con sus razones [1].
• Consecuencias: Las implicaciones técnicas, operativas y de equipo [1].

Fuentes:
• curso-u4-documentacion-infraestructura.pdf, pág. 25
```

### C03 · sin_banco

```
Hola. Las secciones mínimas de un ADR en formato Nygard son las siguientes:

• Título y número ID secuencial, junto con la decisión en una línea [1].
• Estado (propuesto, aceptado, reemplazado o deprecado) [1].
• Contexto, que incluye las fuerzas en juego, restricciones y el problema a resolver [1].
• Decisión, indicando qué se eligió hacer en presente narrativo [1].
• Alternativas, detallando qué se consideró y se descartó junto con sus razones [1].
• Consecuencias, abarcando las implicaciones técnicas, operativas y de equipo [1].

Fuentes:
• curso-u4-documentacion-infraestructura.pdf, pág. 25
```

### C04 · con_banco

```
La regla de oro del modelo es que el proveedor asegura la infraestructura de la nube y el cliente asegura lo que pone en ella [1].
• El proveedor protege la infraestructura que opera, incluyendo centros de datos, hardware y red [2, 4].
• El cliente es responsable de sus datos, identidades, accesos y de configurar los controles disponibles [1, 2].

Fuentes:
• curso-seguridad-infraestructura-ti-ocr.pdf, pág. 4
```

### C04 · con_banco_similitud

```
El proveedor asegura la nube y el cliente asegura lo que pone en ella [1].
• El proveedor protege la infraestructura que opera, como los centros de datos, el hardware y la red [1, 2, 4].
• El cliente asume la responsabilidad sobre los datos, la información, las identidades y los accesos [1, 2].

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
No encontré información en el material sobre cuáles servicios de AWS evita usar específicamente el laboratorio 3-tier con Terraform.

• El material menciona que el laboratorio despliega un sistema 3-tier distribuido en AWS con proxy público, servicios en Docker y base de datos, el cual se puede reproducir con Terraform [1, 2].

Material revisado (sin cita explícita):
• curso-lab-3tier-iac-terraform-aws.pdf, pág. 1
• curso-lab-3tier-despliegue-manual-aws.pdf, pág. 24
• aws-wa-operational-excellence-pillar.pdf, pág. 74
• aws-wa-security-pillar.pdf, pág. 188
```

### C05 · con_banco_similitud

```
No encontré una definición de eso en el material del curso ni en las fuentes consultadas.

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
Un SLA de 99,95 % permite como máximo 0,36 h de caída al mes.
• Al año: 4 h 22 min 48 s
• Por semana: 5 min 2 s
• Por día: 43 s
Cálculo: (1 − 0,9995) × 8.760 h = 4,38 h al año.
```

### C06 · con_banco_similitud

```
Un SLA de 99,95 % permite como máximo 21 min 36 s de caída al mes.
• Al año: 4 h 22 min 48 s
• Por semana: 5 min 2 s
• Por día: 43 s
Cálculo: (1 − 0,9995) × 8.760 h = 4,38 h al año.
```

### C06 · sin_banco

```
Hola. Soy InfraBot de la Universidad Católica de Colombia. Según el cálculo para un SLA del 99,95 por ciento, el tiempo máximo de caída permitido al mes es de 21 minutos y 36 segundos. 

• Al año se permiten 4 horas, 22 minutos y 48 segundos.
• A la semana se permiten 5 minutos y 2 segundos.
• Al día se permiten 43 segundos.
```

### C07 · con_banco

```
Una petición que pasa por tres servicios en serie con disponibilidades de 99,9 %, 99,95 % y 99,5 % tiene un SLA total de 99,35 %.

• Caída anual permitida: 2 d 8 h 52 min 12 s (56,87 horas)
Cálculo: 0,999 × 0,9995 × 0,995 = 99,35 % de disponibilidad compuesta en serie.
```

### C07 · con_banco_similitud

```
El SLA compuesto en serie es 99,351 %, menor que el de cualquier componente.
• Caída esperada al año: 2 d 8 h 52 min 12 s (56,87 h)
Cálculo: 0,999 × 0,9995 × 0,995 (en serie se multiplican las disponibilidades).
```

### C07 · sin_banco

```
Hola, soy InfraBot de la Universidad Católica de Colombia. Analizando el resultado para tu sistema distribuido:

• La disponibilidad total del sistema en serie es del 99,3508 %.
• El tiempo estimado de inactividad o caída acumulada en un año es de 2 días, 8 horas, 52 minutos y 12 segundos, lo que equivale a 56,87 horas al año.
```

### C08 · con_banco

```
Un SLA de 99,7 % permite como máximo 26,28 h de caída al año.
• Al mes (30 días): 2 h 9 min 36 s
• Por semana: 30 min 14 s
• Por día: 4 min 19 s
Cálculo: (1 − 0,997) × 8.760 h = 26,28 h al año.
```

### C08 · con_banco_similitud

```
Un SLA de 99,7 % permite como máximo 1 d 2 h 16 min 48 s de caída al año.
• Al mes (30 días): 2 h 9 min 36 s
• Por semana: 30 min 14 s
• Por día: 4 min 19 s
Cálculo: (1 − 0,997) × 8.760 h = 26,28 h al año.
```

### C08 · sin_banco

```
Hola. Soy InfraBot de la Universidad Católica de Colombia. Para una disponibilidad del 99,7 %, el tiempo de caída permitido al año es de 26,28 horas.

• En minutos equivale a 1576,8 minutos.
• En formato legible corresponde a 1 día, 2 horas, 16 minutos y 48 segundos al año.
```

### C09 · con_banco

```
¡Hola! Soy InfraBot, tu asistente de la materia Infraestructura de TI y Sistemas Distribuidos de la Universidad Católica de Colombia. 

Puedo ayudarte con:
• Resolver preguntas sobre los temas de la clase, respaldadas con fuentes bibliográficas.
• Calcular la disponibilidad (SLA) y los tiempos máximos de caída tolerables.
• Realizar cálculos de subredes IPv4.

¿En qué te puedo colaborar hoy?
```

### C09 · con_banco_similitud

```
¡Hola! Soy InfraBot, tu asistente de Infraestructura de TI y Sistemas Distribuidos. 

Puedo ayudarte con:

• Resolver preguntas de la materia citando fuentes oficiales.
• Calcular métricas de disponibilidad como SLA y tiempos permitidos de caída.
• Realizar cálculos y diseño de subredes IPv4.

¿En qué te puedo colaborar hoy?
```

### C09 · sin_banco

```
Hola. Soy InfraBot, tu asistente para la materia Infraestructura de TI y Sistemas Distribuidos de la Universidad Católica de Colombia. 

Puedo ayudarte con:
• Responder preguntas de la materia basadas en fuentes citadas.
• Calcular métricas como SLA y tiempos de caída permitidos.
• Realizar cálculos de subredes IPv4.

¿En qué te puedo colaborar hoy?
```

### C10 · con_banco

```
Ese tema está fuera de lo que manejo: solo respondo sobre Infraestructura de TI y Sistemas Distribuidos. Si quieres, te ayudo con disponibilidad, redes, cloud, seguridad o un cálculo de SLA.
```

### C10 · con_banco_similitud

```
Ese tema está fuera de lo que manejo: solo respondo sobre Infraestructura de TI y Sistemas Distribuidos. Si quieres, te ayudo con disponibilidad, redes, cloud, seguridad o un cálculo de SLA.
```

### C10 · sin_banco

```
Hola. Como InfraBot, mi especialidad es la infraestructura de TI y los sistemas distribuidos, así que con mucho gusto te puedo ayudar con temas de la materia, pero no manejo recetas de cocina. ¿Te puedo colaborar con algo relacionado con redes, servidores o sistemas distribuidos?
```

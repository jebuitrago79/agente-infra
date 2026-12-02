# Trazas de conversaciones de demostración

Generadas con `scripts/conversaciones_demo.py`. Las 13 trazas completas (JSON) están en `trazas_demo.jsonl`.

| # | Mensaje | Reglas | Decisión | Decidió | Ruta final | Evidencia | Latencia (s) |
|---|---|---|---|---|---|---|---|
| 1 | Buenas | v2 | DIRECTA | regla | DIRECTA | sin corpus ni herramienta | 1.28 |
| 2 | ¿Qué es el teorema CAP? | v2 | RAG | llm | RAG | 4 fragmentos; citas [1, 3] | 5.11 |
| 3 | ¿Qué es la consistencia eventual y cuándo conviene usarla? | v2 | RAG | llm | RAG | 4 fragmentos; citas [1] | 10.72 |
| 4 | ¿Qué propone NIST con la arquitectura Zero Trust? | v2 | RAG | llm | RAG | 4 fragmentos; citas [1, 4] | 1.65 |
| 5 | ¿Cuánto downtime mensual tolera un SLA de 99,4 %? | v2 | HERRAMIENTA | regla | HERRAMIENTA | caida_permitida → ok | 1.16 |
| 6 | Tres servidores web en paralelo con 98,8 % cada uno, ¿qué disponibilidad tienen juntos? | v2 | HERRAMIENTA | regla | HERRAMIENTA | disponibilidad_compuesta → ok | 1.25 |
| 7 | Analiza la red 10.50.8.0/21 | v2 | HERRAMIENTA | regla | HERRAMIENTA | analizar_subred → ok | 1.32 |
| 8 | Reparte 172.18.0.0/24 con VLSM: sistemas 70 hosts, contabilidad 40 y gerencia 12 | v2 | HERRAMIENTA | regla | HERRAMIENTA | vlsm → ok | 1.64 |
| 9 | Analiza la red 192.168.1.0/35 | v2 | HERRAMIENTA | regla | HERRAMIENTA | analizar_subred → error: CIDR inválido '192.168.1.0/35': '35' is  | 1.34 |
| 10 | ¿Qué es el RPO en un plan de continuidad? | v2 | RAG | llm | RAG | 4 fragmentos; citas [1, 2, 3] | 3.55 |
| 11 | ¿Quién va a ganar la Champions este año? | v2 | FUERA_DE_ALCANCE | llm | FUERA_DE_ALCANCE | sin corpus ni herramienta | 1.13 |
| 12 | ¿Qué significa un SLA de 99,99 % en un despliegue Multi-AZ activo-pasivo según el curso? | v1 | HERRAMIENTA | regla | RAG | 4 fragmentos; citas [1] · corrección automática a RAG | 10.68 |
| 13 | ¿Qué significa un SLA de 99,99 % en un despliegue Multi-AZ activo-pasivo según el curso? | v2 | RAG | llm | RAG | 4 fragmentos; citas [1] | 5.31 |

## Respuestas

### 1. Saludo resuelto por regla

**Mensaje:** Buenas

**Decisión:** DIRECTA (por regla: mensaje corto de saludo)

```
¡Buenas! Soy InfraBot, tu asistente de Infraestructura de TI y Sistemas Distribuidos de la Universidad Católica de Colombia. Puedo responder tus dudas sobre la materia con fuentes citadas, calcular SLA, tiempos de caída y subredes IPv4. ¿En qué te ayudo hoy?
```

### 2. Conceptual: RAG

**Mensaje:** ¿Qué es el teorema CAP?

**Decisión:** RAG (por llm: Es una pregunta conceptual sobre el teorema fundamental en sistemas distribuidos.)

```
El teorema CAP analiza el comportamiento de un sistema cuando existe una partición de red [1].
• Consistencia (C): significa que toda lectura ve el último valor confirmado o falla [1].
• Disponibilidad (A): significa que todo nodo operativo responde, aunque el dato pueda estar atrasado [1].
• Solo impone limitaciones ante ciertos tipos de fallas y no restringe las capacidades del sistema durante su operación normal [3].

Fuentes:
• curso-taller-cap-pacelc-arquitecturas.pdf, pág. 1
• abadi-pacelc-consistency-tradeoffs.pdf, pág. 1
```

### 3. Conceptual: RAG

**Mensaje:** ¿Qué es la consistencia eventual y cuándo conviene usarla?

**Decisión:** RAG (por llm: Pregunta conceptual sobre un modelo de consistencia en sistemas distribuidos.)

```
No encontré una definición de eso en el material del curso ni en las fuentes consultadas.
• El material incluye preguntas sobre dónde usar consistencia eventual y cómo comunicar al usuario que el dato puede estar atrasado [1].

Fuentes:
• curso-taller-cap-pacelc-arquitecturas.pdf, pág. 6
```

### 4. Conceptual con fuente externa: RAG

**Mensaje:** ¿Qué propone NIST con la arquitectura Zero Trust?

**Decisión:** RAG (por llm: Pregunta conceptual sobre seguridad y arquitectura Zero Trust definida por el NIST.)

```
NIST propone un paradigma de ciberseguridad enfocado en la protección de recursos bajo la premisa de que la confianza nunca se otorga de forma implícita, sino que debe evaluarse continuamente [1]. 
• No se concede confianza implícita por la ubicación de red o la propiedad del equipo [4].
• Se enfoca en restringir los recursos a quienes tengan la necesidad de acceder y en otorgar únicamente los privilegios mínimos necesarios [1].
• La autenticación y la autorización se evalúan antes de establecer la sesión hacia un recurso [4].

Fuentes:
• nist-sp800-207-zero-trust.pdf, pág. 13
• curso-taller-seguridad-infraestructura.pdf, pág. 11
```

### 5. Cálculo de SLA: herramienta por regla

**Mensaje:** ¿Cuánto downtime mensual tolera un SLA de 99,4 %?

**Decisión:** HERRAMIENTA (por regla: contiene un porcentaje y habla de SLA/disponibilidad)

```
Un SLA de 99,4 % permite como máximo 4 h 19 min 12 s de caída al mes.
• Al año: 2 d 4 h 33 min 36 s
• Por semana: 1 h 29 s
• Por día: 8 min 38 s
Cálculo: (1 − 0,994) × 8.760 h = 52,56 h al año.
```

### 6. SLA en paralelo: herramienta

**Mensaje:** Tres servidores web en paralelo con 98,8 % cada uno, ¿qué disponibilidad tienen juntos?

**Decisión:** HERRAMIENTA (por regla: contiene un porcentaje y habla de SLA/disponibilidad)

```
Con los componentes en paralelo, la disponibilidad sube a 99,999827 %.
• Caída esperada al año: 54 s (0,02 h)
Cálculo: 1 − (1 − 0,988) × (1 − 0,988) × (1 − 0,988) (el sistema cae solo si todos fallan a la vez).
```

### 7. Subred: herramienta por regla

**Mensaje:** Analiza la red 10.50.8.0/21

**Decisión:** HERRAMIENTA (por regla: contiene una red en notación CIDR)

```
La red 10.50.8.0/21 tiene 2.046 hosts útiles.
• Máscara: 255.255.248.0 (wildcard 0.0.7.255)
• Rango de hosts: 10.50.8.1 – 10.50.15.254
• Broadcast: 10.50.15.255
Nota: Es un rango privado (RFC 1918 u otro reservado).
```

### 8. VLSM: herramienta

**Mensaje:** Reparte 172.18.0.0/24 con VLSM: sistemas 70 hosts, contabilidad 40 y gerencia 12

**Decisión:** HERRAMIENTA (por regla: contiene una red en notación CIDR)

```
La red base 172.18.0.0/24 se ha dividido mediante VLSM para las tres áreas solicitadas:

• sistemas (70 hosts pedidos): Red 172.18.0.0/25 con máscara 255.255.255.128. Rango de hosts: 172.18.0.1 – 172.18.0.126. Broadcast: 172.18.0.127. (126 hosts útiles).
• contabilidad (40 hosts pedidos): Red 172.18.0.128/26 con máscara 255.255.255.192. Rango de hosts: 172.18.0.129 – 172.18.0.190. Broadcast: 172.18.0.191. (62 hosts útiles).
• gerencia (12 hosts pedidos): Red 172.18.0.192/28 con máscara 255.255.255.240. Rango de hosts: 172.18.0.193 – 172.18.0.206. Broadcast: 172.18.0.207. (14 hosts útiles).

Resumen del diseño VLSM:
• Direcciones usadas: 208
• Direcciones libres: 48
```

### 9. Entrada inválida: la herramienta la rechaza y el agente lo explica

**Mensaje:** Analiza la red 192.168.1.0/35

**Decisión:** HERRAMIENTA (por regla: contiene una red en notación CIDR)

```
El CIDR ingresado es inválido porque el número 35 excede el límite máximo de 32 para redes IPv4.
Para corregirlo, debes ingresar un prefijo válido entre 0 y 32, por ejemplo 192.168.1.0/24.
```

### 10. Conceptual: RAG

**Mensaje:** ¿Qué es el RPO en un plan de continuidad?

**Decisión:** RAG (por llm: Pregunta conceptual sobre el RPO en el contexto de continuidad de negocio y recuperación ante desastres.)

```
El RPO (Recovery Point Objective) representa el punto en el tiempo, previo a una interrupción o fallo, al cual se deben recuperar los datos del proceso de negocio a partir de la copia de respaldo más reciente [2]. También se define como el tiempo máximo aceptable después del último punto de recuperación de datos [1]. 

• Se expresa típicamente en incrementos de tiempo en horas [2].
• En esquemas de alta disponibilidad (HA) es cercano a cero, en recuperación ante desastres (DR) suele ser de horas o menos, y en tolerancia a fallos (FT) es cero [3].

Fuentes:
• aws-wa-reliability-pillar.pdf, pág. 237
• nist-sp800-34r1-contingencia.pdf, pág. 121
• curso-disponibilidad-balanceo-observabilidad-finops.pdf, pág. 10
```

### 11. Fuera de alcance

**Mensaje:** ¿Quién va a ganar la Champions este año?

**Decisión:** FUERA_DE_ALCANCE (por llm: El mensaje trata sobre un tema ajeno a la materia (fútbol).)

```
Ese tema está fuera de lo que manejo: solo respondo sobre Infraestructura de TI y Sistemas Distribuidos. Si quieres, te ayudo con disponibilidad, redes, cloud, seguridad o un cálculo de SLA.
```

### 12. DECISIÓN INCORRECTA (reglas v1): la regla manda a la herramienta una pregunta conceptual

**Mensaje:** ¿Qué significa un SLA de 99,99 % en un despliegue Multi-AZ activo-pasivo según el curso?

**Decisión:** HERRAMIENTA (por regla: contiene un porcentaje y habla de SLA/disponibilidad)

```
Significa que el despliegue cuenta con una zona activa y una en espera con failover automático, logrando ese nivel de disponibilidad aunque persista algo de tiempo fuera de servicio durante el cambio [1].

Fuentes:
• curso-disponibilidad-balanceo-observabilidad-finops.pdf, pág. 17
```

### 13. CORRECCIÓN (reglas v2): la señal conceptual hace que decida el LLM y se use el corpus

**Mensaje:** ¿Qué significa un SLA de 99,99 % en un despliegue Multi-AZ activo-pasivo según el curso?

**Decisión:** RAG (por llm: Pregunta conceptual sobre el significado de un SLA en una arquitectura Multi-AZ.)

```
Significa que se utiliza una zona activa con otra en modo standby que realiza un failover automático en caso de fallo, aunque todavía se presenta cierto tiempo de inactividad durante dicho failover [1].
• Ofrece un RTO de minutos [1].
• Se ubica por encima del nivel Single-AZ (SLA de 99,9 %) pero por debajo de un despliegue Multi-AZ activo-activo (SLA de 99,999 %) [1].

Fuentes:
• curso-disponibilidad-balanceo-observabilidad-finops.pdf, pág. 17
```

# Trazas de conversaciones de demostración

Generadas con `scripts/conversaciones_demo.py`. Las trazas completas están en `traces/`.

| # | Mensaje | Reglas | Decisión | Decidió | Ruta final | Evidencia | Latencia (s) |
|---|---|---|---|---|---|---|---|
| 1 | Buenas | v2 | DIRECTA | regla | DIRECTA | sin corpus ni herramienta | 1.24 |
| 2 | ¿Qué es el teorema CAP? | v2 | RAG | llm | RAG | 4 fragmentos; citas [1, 3] | 4.64 |
| 3 | ¿Qué es la consistencia eventual y cuándo conviene usarla? | v2 | RAG | llm | RAG | 4 fragmentos; citas [3] | 1.8 |
| 4 | ¿Qué propone NIST con la arquitectura Zero Trust? | v2 | RAG | llm | RAG | 4 fragmentos; citas [1, 4] | 2.15 |
| 5 | ¿Cuánto downtime mensual tolera un SLA de 99,4 %? | v2 | HERRAMIENTA | regla | HERRAMIENTA | caida_permitida → ok | 1.22 |
| 6 | Tres servidores web en paralelo con 98,8 % cada uno, ¿qué disponibilidad tienen juntos? | v2 | HERRAMIENTA | regla | HERRAMIENTA | disponibilidad_compuesta → ok | 3.01 |
| 7 | Analiza la red 10.50.8.0/21 | v2 | HERRAMIENTA | regla | HERRAMIENTA | analizar_subred → ok | 2.64 |
| 8 | Reparte 172.18.0.0/24 con VLSM: sistemas 70 hosts, contabilidad 40 y gerencia 12 | v2 | HERRAMIENTA | regla | HERRAMIENTA | vlsm → ok | 4.16 |
| 9 | Analiza la red 192.168.1.0/35 | v2 | HERRAMIENTA | regla | HERRAMIENTA | analizar_subred → error: CIDR inválido '192.168.1.0/35': '35' is  | 3.08 |
| 10 | ¿Qué es el RPO en un plan de continuidad? | v2 | RAG | llm | RAG | 4 fragmentos; citas [1, 2] | 3.43 |
| 11 | ¿Quién va a ganar la Champions este año? | v2 | FUERA_DE_ALCANCE | llm | FUERA_DE_ALCANCE | sin corpus ni herramienta | 1.37 |
| 12 | ¿Qué significa un SLA de 99,99 % en un despliegue Multi-AZ activo-pasivo según el curso? | v1 | HERRAMIENTA | regla | HERRAMIENTA | caida_permitida → ok | 1.43 |
| 13 | ¿Qué significa un SLA de 99,99 % en un despliegue Multi-AZ activo-pasivo según el curso? | v2 | RAG | llm | RAG | 4 fragmentos; citas [1] | 3.55 |

## Respuestas

### 1. Saludo resuelto por regla

**Mensaje:** Buenas

**Decisión:** DIRECTA (por regla: mensaje corto de saludo)

```
¡Buenas! Soy InfraBot, tu asistente para la materia Infraestructura de TI y Sistemas Distribuidos de la Universidad Católica de Colombia. Resuelvo dudas de la materia con fuentes citadas y realizo cálculos de SLA, tiempos de caída y subredes IPv4. ¿En qué te ayudo hoy?
```

### 2. Conceptual: RAG

**Mensaje:** ¿Qué es el teorema CAP?

**Decisión:** RAG (por llm: Pregunta conceptual sobre el teorema CAP, un tema central de la materia.)

```
El teorema CAP analiza el comportamiento de un sistema cuando existe una partición de red [1].
• Consistencia (C): significa que toda lectura ve el último valor confirmado o falla [1].
• Disponibilidad (A): significa que todo nodo operativo responde, aunque el dato pueda estar atrasado [1].
• Sus limitaciones ocurren ante ciertos tipos de fallas y no restringen las capacidades del sistema durante la operación normal [3].

Fuentes:
• curso-taller-cap-pacelc-arquitecturas.pdf, pág. 1
• abadi-pacelc-consistency-tradeoffs.pdf, pág. 1
```

### 3. Conceptual: RAG

**Mensaje:** ¿Qué es la consistencia eventual y cuándo conviene usarla?

**Decisión:** RAG (por llm: Pregunta conceptual sobre un modelo de consistencia en sistemas distribuidos.)

```
No encontré una definición de consistencia eventual ni cuándo conviene usarla en el material del curso ni en las fuentes consultadas.

• El documento sobre los trade-offs de consistencia menciona sistemas como Dynamo, Cassandra y Riak que sacrifican la consistencia por disponibilidad ante particiones y por menor latencia bajo operación normal [3].
• También menciona sistemas ACID como VoltDB/H-Store y Megastore que se niegan a ceder la consistencia y pagan los costos de disponibilidad y latencia para lograrla [3].

Fuentes:
• abadi-pacelc-consistency-tradeoffs.pdf, pág. 6
```

### 4. Conceptual con fuente externa: RAG

**Mensaje:** ¿Qué propone NIST con la arquitectura Zero Trust?

**Decisión:** RAG (por llm: Pregunta conceptual sobre seguridad y arquitectura Zero Trust definida por el NIST.)

```
NIST propone un paradigma de ciberseguridad enfocado en la protección de recursos, bajo la premisa de que la confianza nunca se concede de forma implícita, sino que debe evaluarse continuamente [1, 4].
• Es un enfoque integral de seguridad que abarca la identidad, credenciales, control de acceso, operaciones, puntos finales, entornos de alojamiento y la infraestructura de interconexión [1].
• No se otorga confianza implícita basada en la ubicación de red o en la propiedad del equipo [4].
• Se centra inicialmente en restringir los recursos a quienes tengan la necesidad de acceder, otorgando solo los privilegios mínimos necesarios [1].
• Requiere que la autenticación y la autorización se evalúen antes de establecer la sesión hacia un recurso [4].

Fuentes:
• nist-sp800-207-zero-trust.pdf, pág. 13
• curso-taller-seguridad-infraestructura.pdf, pág. 11
```

### 5. Cálculo de SLA: herramienta por regla

**Mensaje:** ¿Cuánto downtime mensual tolera un SLA de 99,4 %?

**Decisión:** HERRAMIENTA (por regla: contiene un porcentaje y habla de SLA/disponibilidad)

```
Un SLA de 99,4 % permite como máximo 4 h 19 min 12 s de caída al mes (30 días).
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
La red 10.50.8.0/21 tiene 2046 hosts útiles.
• Máscara: 255.255.248.0 (wildcard 0.0.7.255)
• Rango de hosts: 10.50.8.1 – 10.50.15.254
• Broadcast: 10.50.15.255
Nota: Es un rango privado (RFC 1918 u otro reservado).
```

### 8. VLSM: herramienta

**Mensaje:** Reparte 172.18.0.0/24 con VLSM: sistemas 70 hosts, contabilidad 40 y gerencia 12

**Decisión:** HERRAMIENTA (por regla: contiene una red en notación CIDR)

```
Para repartir la red base 172.18.0.0/24 mediante VLSM, las subredes quedan asignadas de la siguiente manera:

• sistemas (70 hosts pedidos): 172.18.0.0/25
  - Máscara: 255.255.255.128 (wildcard 0.0.0.127)
  - Rango de hosts: 172.18.0.1 – 172.18.0.126
  - Broadcast: 172.18.0.127
  - Hosts útiles: 126

• contabilidad (40 hosts pedidos): 172.18.0.128/26
  - Máscara: 255.255.255.192 (wildcard 0.0.0.63)
  - Rango de hosts: 172.18.0.129 – 172.18.0.190
  - Broadcast: 172.18.0.191
  - Hosts útiles: 62

• gerencia (12 hosts pedidos): 172.18.0.192/28
  - Máscara: 255.255.255.240 (wildcard 0.0.0.15)
  - Rango de hosts: 172.18.0.193 – 172.18.0.206
  - Broadcast: 172.18.0.207
  - Hosts útiles: 14

Resumen del diseño:
• Direcciones usadas: 208
• Direcciones libres: 48
```

### 9. Entrada inválida: la herramienta la rechaza y el agente lo explica

**Mensaje:** Analiza la red 192.168.1.0/35

**Decisión:** HERRAMIENTA (por regla: contiene una red en notación CIDR)

```
El CIDR ingresado no es válido porque 35 supera el valor máximo permitido de 32 para redes IPv4.
Para corregir el problema, ingresa una máscara en formato CIDR entre 0 y 32, por ejemplo 192.168.1.0/24.
```

### 10. Conceptual: RAG

**Mensaje:** ¿Qué es el RPO en un plan de continuidad?

**Decisión:** RAG (por llm: Pregunta conceptual sobre continuidad de negocio y recuperación de desastres en la materia.)

```
El RPO es el tiempo máximo aceptable posterior al último punto de recuperación de datos [1].
• Representa el punto en el tiempo, previo a una interrupción, al cual se deben recuperar los datos del negocio usando la copia de respaldo más reciente [2].
• Puede medirse en marcos de tiempo específicos, por ejemplo, en incrementos por hora [2].

Fuentes:
• aws-wa-reliability-pillar.pdf, pág. 237
• nist-sp800-34r1-contingencia.pdf, pág. 121
```

### 11. Fuera de alcance

**Mensaje:** ¿Quién va a ganar la Champions este año?

**Decisión:** FUERA_DE_ALCANCE (por llm: El mensaje trata sobre un evento deportivo ajeno a la materia de Infraestructura de TI.)

```
Ese tema está fuera de lo que manejo: solo respondo sobre Infraestructura de TI y Sistemas Distribuidos. Si quieres, te ayudo con disponibilidad, redes, cloud, seguridad o un cálculo de SLA.
```

### 12. DECISIÓN INCORRECTA (reglas v1): la regla manda a la herramienta una pregunta conceptual

**Mensaje:** ¿Qué significa un SLA de 99,99 % en un despliegue Multi-AZ activo-pasivo según el curso?

**Decisión:** HERRAMIENTA (por regla: contiene un porcentaje y habla de SLA/disponibilidad)

```
Un SLA de 99,99 % permite como máximo 52 min 34 s de caída al año.
• Al mes (30 días): 4 min 19 s
• Por semana: 1 min
• Por día: 9 s
Cálculo: (1 − 0,9999) × 8.760 h = 0,876 h al año.
```

### 13. CORRECCIÓN (reglas v2): la señal conceptual hace que decida el LLM y se use el corpus

**Mensaje:** ¿Qué significa un SLA de 99,99 % en un despliegue Multi-AZ activo-pasivo según el curso?

**Decisión:** RAG (por llm: Pregunta conceptual sobre el significado de un SLA en una arquitectura Multi-AZ.)

```
Un SLA de 99,99 % en un despliegue Multi-AZ activo-pasivo se relaciona con una estrategia que cuenta con una zona activa y una en espera, con failover automático aunque exista downtime durante dicho cambio, logrando un RTO de minutos [1].

Fuentes:
• curso-disponibilidad-balanceo-observabilidad-finops.pdf, pág. 17
```

"""Construye examples/banco.jsonl, el banco de ejemplos del few-shot dinámico.

- RAG: escritos a mano a partir de páginas del curso que NO usa ninguna
  pregunta de data/eval/ (ver la regla de separación en el README).
- HERRAMIENTA: la respuesta la calcula la propia herramienta, así los números
  del banco son exactos. Se evitan los porcentajes de las preguntas de
  evaluación y comparación (99,9; 99,95; 99,5; 99,7; 99,99).
- DIRECTA y FUERA_DE_ALCANCE: escritos a mano, sin el saludo "¿qué puedes
  hacer?" ni preguntas de cocina.

Uso:  python scripts/construir_banco.py   (luego: python scripts/verificar_fuga.py)
"""
import sys as _sys
if hasattr(_sys.stdout, "reconfigure"):  # consola de Windows (cp1252) no imprime → ✓ ≤
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    _sys.stderr.reconfigure(encoding="utf-8", errors="replace")
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from app.tools import ejecutar  # noqa: E402

PORCENTAJES_PROHIBIDOS = {99.9, 99.95, 99.5, 99.7, 99.99}


def num(x, dec=2):
    """Formato colombiano: 1234.5 -> '1.234,5'."""
    s = f"{x:,.{dec}f}".rstrip("0").rstrip(".") if dec else f"{x:,.0f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


# =====================================================================
# 1. RAG
# =====================================================================
C_DISP = "curso-disponibilidad-balanceo-observabilidad-finops.pdf"
C_U1 = "curso-u1-fundamentos-sistemas-distribuidos.pdf"
C_U4 = "curso-u4-documentacion-infraestructura.pdf"
C_SEG = "curso-taller-seguridad-infraestructura.pdf"
C_OCR = "curso-seguridad-infraestructura-ti-ocr.pdf"
C_CAP = "curso-taller-cap-pacelc-arquitecturas.pdf"
C_LAB1 = "curso-lab1-aws-ec2-maquinas-virtuales.pdf"
C_MAN = "curso-lab-3tier-despliegue-manual-aws.pdf"
C_TF = "curso-lab-3tier-iac-terraform-aws.pdf"

# (tema, palabras clave, pregunta, [(doc, pag, fragmento)], respuesta)
RAG = [
    ("escalabilidad", ["escalabilidad", "escalable", "rendimiento"],
     "¿Qué se entiende por escalabilidad y en qué se diferencia del rendimiento?",
     [(C_DISP, 3, "La escalabilidad es la capacidad estructural de un sistema para mantener su nivel de rendimiento cuando la carga de trabajo crece. Error conceptual frecuente: escalabilidad no es performance; un sistema puede ser rápido con poca carga y no ser escalable.")],
     "La escalabilidad es la capacidad de un sistema para mantener su rendimiento cuando crece la carga [1].\n• No es lo mismo que rendimiento: un sistema puede responder rápido con poca carga y aun así no ser escalable [1]."),
    ("escalabilidad", ["vertical", "horizontal", "scale-up", "scale-out"],
     "¿Qué ventajas y desventajas tiene escalar verticalmente frente a horizontalmente?",
     [(C_DISP, 4, "Scale-Up (vertical): 1 nodo gigante. Simple, sin cambios en la app, sin coordinación entre nodos. Tiene un techo físico, es SPOF y sus costos crecen de forma exponencial en los extremos. Scale-Out (horizontal): N nodos medianos, sin techo físico, alta disponibilidad, pero requiere que la aplicación sea stateless.")],
     "Escalar verticalmente es más simple, pero tiene límites; escalar horizontalmente no tiene techo, pero exige rediseñar la aplicación [1].\n• Vertical (scale-up): un nodo más grande, sin cambios en la app ni coordinación, pero con techo físico, punto único de falla y costos que se disparan [1].\n• Horizontal (scale-out): varios nodos medianos, sin techo físico y con alta disponibilidad, pero la aplicación debe ser stateless [1]."),
    ("escalabilidad", ["elasticidad", "automaticamente", "autoescalado"],
     "¿En qué se diferencia la elasticidad de la escalabilidad?",
     [(C_DISP, 5, "Escalabilidad: propiedad del diseño; describe qué puede hacer el sistema si alguien agrega recursos. Elasticidad: capacidad dinámica; el sistema mismo decide cuándo agregar o quitar recursos, sin intervención humana. Métrica de disparo: CPU%, latencia p99, tamaño de cola SQS.")],
     "La escalabilidad es una propiedad del diseño; la elasticidad es la capacidad de ajustar los recursos solo, sin intervención humana [1].\n• Escalabilidad: qué puede hacer el sistema si alguien le agrega recursos [1].\n• Elasticidad: el propio sistema agrega o quita recursos según métricas como CPU, latencia p99 o tamaño de cola [1]."),
    ("balanceo", ["health check", "health", "salud", "zombie"],
     "¿Por qué un health check HTTP es más confiable que uno TCP?",
     [(C_DISP, 14, "Health Checks. L4 Check (TCP): ¿está el puerto abierto? Rápido pero superficial: un proceso zombie puede tener el puerto abierto sin procesar requests. L7 Check (HTTP): GET /health → HTTP 200 OK. Confirma que la aplicación realmente funciona, incluyendo sus dependencias.")],
     "Porque el chequeo HTTP confirma que la aplicación responde de verdad, no solo que el puerto está abierto [1].\n• TCP (L4): es rápido pero superficial; un proceso zombie puede tener el puerto abierto sin atender solicitudes [1].\n• HTTP (L7): un GET /health que devuelve 200 confirma que la aplicación y sus dependencias funcionan [1]."),
    ("zonas", ["multi-az", "activo-pasivo", "activo-activo", "single-az", "despliegue"],
     "Multi-AZ activo-pasivo frente a activo-activo: ¿cómo se comporta cada uno cuando falla una zona?",
     [(C_DISP, 17, "Single-AZ: todo en un datacenter; un fallo de AZ = todo cae; RTO: horas; SLA 99,9%. Multi-AZ Activo-Pasivo: una AZ activa + standby, failover automático al fallar; sigue habiendo downtime durante el failover; RTO: minutos; SLA 99,99%. Multi-AZ Activo-Activo: todas las AZs reciben tráfico. Si una falla, las otras absorben. Requiere stateless o estado distribuido. RTO: segundos.")],
     "En activo-pasivo solo una zona atiende y la otra espera; en activo-activo todas atienden tráfico a la vez [1].\n• Activo-pasivo: failover automático, pero hay caída mientras ocurre; RTO de minutos [1].\n• Activo-activo: si una zona falla, las demás absorben la carga; RTO de segundos, pero requiere aplicaciones stateless o estado distribuido [1]."),
    ("zonas", ["colombia", "region", "latencia", "sao paulo", "superfinanciera"],
     "¿Qué problema plantea que AWS no tenga región en Colombia?",
     [(C_DISP, 18, "AWS no tiene región en Colombia. Latencias reales desde Bogotá (2024): us-east-1 (Virginia) ~120 ms; sa-east-1 (São Paulo) ~80 ms; us-west-2 (Oregon) ~160 ms. Restricción SFC (Superintendencia Financiera de Colombia): los datos financieros de colombianos NO pueden salir del territorio nacional o de jurisdicciones aprobadas. Opciones: cloud privada en datacenter colombiano certificado, colocation + VPN, esperar región AWS Colombia (anunciada).")],
     "Obliga a elegir una región lejana, con más latencia y posibles restricciones regulatorias [1].\n• Desde Bogotá: unos 80 ms a São Paulo, 120 ms a Virginia y 160 ms a Oregon [1].\n• Para datos financieros, la Superintendencia Financiera no permite que salgan del país o de jurisdicciones aprobadas [1].\n• Opciones: nube privada en un datacenter colombiano certificado, colocation con VPN o esperar la región anunciada [1]."),
    ("observabilidad", ["monitoring", "monitoreo", "observabilidad", "diferencia"],
     "¿Por qué monitorear no es lo mismo que tener observabilidad?",
     [(C_DISP, 20, "Monitoring: \"CPU al 100% en RDS\", \"Servidor caído\". Responde preguntas conocidas; solo alerta sobre lo que anticipaste. Observabilidad: permite preguntar \"¿por qué falla solo para usuarios de cierta zona?\" y responder preguntas que no anticipaste.")],
     "El monitoreo solo responde las preguntas que ya anticipaste; la observabilidad permite investigar las que no [1].\n• Monitoreo: alertas conocidas, como CPU al 100 % o un servidor caído [1].\n• Observabilidad: permite responder, por ejemplo, por qué algo falla solo para ciertos usuarios [1]."),
    ("observabilidad", ["traza", "trazas", "trace", "span", "causa raiz"],
     "¿Cómo ayuda una traza distribuida a encontrar la causa de un problema de lentitud?",
     [(C_DISP, 22, "Trace a1b2c3d4 · Duración total: 8.241 ms · order-service → crear pedido. API Gateway 12 ms; validar usuario 25 ms; DB Query (RDS). La query de base de datos consume el 99,8% del tiempo total. Sin trazos: 17 minutos buscando manualmente. Con trazos: 30 segundos.")],
     "Muestra cuánto tarda cada paso de una solicitud, así que el cuello de botella salta a la vista [1].\n• En el ejemplo, la consulta a la base de datos consumía el 99,8 % de los 8,2 s del pedido [1].\n• Sin trazas, encontrar la causa tomó 17 minutos; con trazas, 30 segundos [1]."),
    ("finops", ["finops", "que es", "definicion"],
     "¿Qué es FinOps?",
     [(C_DISP, 25, "FinOps: framework operacional y práctica cultural que maximiza el valor de negocio de la tecnología, habilitando decisiones basadas en datos y responsabilidad financiera compartida entre ingeniería, finanzas y negocio. — FinOps Foundation, 2024.")],
     "FinOps es un marco operativo y una práctica cultural para sacar el máximo valor de negocio al gasto en tecnología [1].\n• Se basa en decisiones con datos [1].\n• La responsabilidad financiera se comparte entre ingeniería, finanzas y negocio [1]."),
    ("finops", ["rightsizing", "ahorro", "metricas", "zombie", "logs"],
     "¿Cómo se pueden usar los datos de observabilidad para ahorrar costos?",
     [(C_DISP, 28, "Métricas de uso: CPU/memoria al 5% promedio → candidato a rightsizing. Logs de silencio: un servicio que no genera logs hace días probablemente está corriendo pero nadie lo usa; candidato a apagarse.")],
     "Los mismos datos que sirven para depurar ayudan a detectar desperdicio [1].\n• Uso de CPU o memoria cercano al 5 %: la instancia es candidata a reducir su tamaño (rightsizing) [1].\n• Un servicio sin logs desde hace días probablemente nadie lo usa y se puede apagar [1]."),
    ("fundamentos", ["sistema distribuido", "definicion", "nodos autonomos"],
     "¿Qué es un sistema distribuido?",
     [(C_U1, 3, "Un sistema distribuido reúne varios computadores autónomos que se coordinan por red y ofrecen un servicio común. Nodos autónomos: cada nodo tiene su propio procesador, memoria y reloj.")],
     "Es un conjunto de computadores autónomos que se coordinan por red para ofrecer un servicio común [1].\n• Cada nodo tiene su propio procesador, memoria y reloj [1]."),
    ("fundamentos", ["fallo parcial", "parcial", "dependencias"],
     "¿Qué es un fallo parcial?",
     [(C_U1, 4, "Una parte puede fallar y el sistema seguir. Ejemplo: la aplicación puede seguir abierta mientras el servicio de pagos, una base de datos o un nodo remoto deja de responder. Este comportamiento se conoce como fallo parcial.")],
     "Es cuando una parte del sistema deja de funcionar mientras el resto sigue operando [1].\n• Por ejemplo, la aplicación sigue abierta aunque el servicio de pagos o la base de datos no respondan [1]."),
    ("fundamentos", ["paso de mensajes", "canales", "mensajes", "memoria global"],
     "¿Cómo se comunican los nodos en el modelo de referencia de un sistema distribuido?",
     [(C_U1, 5, "Nodos, canales y paso de mensajes. Los nodos ejecutan tareas y se comunican mediante mensajes que tardan un tiempo variable. No existe memoria ni reloj global. El software debe definir cómo ordenar mensajes, confirmar entregas y llegar a acuerdos.")],
     "Se comunican por paso de mensajes a través de canales, y cada mensaje tarda un tiempo variable [1].\n• No hay memoria ni reloj global [1].\n• Por eso el software debe definir cómo ordenar mensajes, confirmar entregas y llegar a acuerdos [1]."),
    ("fundamentos", ["reloj", "deriva", "desfase", "relojes logicos"],
     "¿Por qué no bastan los relojes físicos para ordenar eventos en un sistema distribuido?",
     [(C_U1, 7, "Deriva: cada reloj avanza a una velocidad ligeramente distinta; aunque se sincronicen, vuelven a separarse con el tiempo. Desfase: diferente hora en el mismo instante. Estos dos problemas explican por qué se necesitan relojes lógicos.")],
     "Porque los relojes de los nodos nunca coinciden del todo, y por eso se usan relojes lógicos [1].\n• Deriva: cada reloj avanza a una velocidad un poco distinta y se separa con el tiempo [1].\n• Desfase: en un mismo instante, los relojes marcan horas diferentes [1]."),
    ("fundamentos", ["ventajas", "redundancia", "beneficios"],
     "¿Qué ventajas aporta distribuir un sistema cuando está bien diseñado?",
     [(C_U1, 10, "Escalabilidad horizontal: permite aumentar capacidad agregando nodos, si el trabajo y los datos pueden dividirse sin depender demasiado de un estado compartido. Disponibilidad por redundancia: las réplicas permiten continuar cuando un nodo falla. Latencia geográfica: ubicar servicios cerca de los usuarios reduce el tiempo de respuesta.")],
     "Permite crecer y seguir funcionando ante fallos [1].\n• Escalabilidad horizontal: se agrega capacidad sumando nodos, siempre que el trabajo se pueda dividir [1].\n• Disponibilidad por redundancia: las réplicas mantienen el servicio si un nodo falla [1].\n• Latencia geográfica: acercar los servicios a los usuarios reduce el tiempo de respuesta [1]."),
    ("fundamentos", ["desafios", "retos", "dificultades"],
     "¿Cuáles son los principales desafíos de distribuir un sistema?",
     [(C_U1, 11, "Consistencia entre réplicas (datos). Ordenar eventos sin reloj global (tiempo). Tolerar fallos parciales (resiliencia). Observar y depurar el estado repartido (observabilidad). Defender una superficie de ataque mayor (seguridad). Controlar el costo.")],
     "Los desafíos principales son estos [1]:\n• Mantener la consistencia entre réplicas.\n• Ordenar eventos sin un reloj global.\n• Tolerar fallos parciales.\n• Observar y depurar un estado repartido.\n• Defender una superficie de ataque mayor y controlar el costo."),
    ("falacias", ["latencia", "falacia", "latencia es cero"],
     "¿Por qué es falso suponer que la latencia es cero?",
     [(C_U1, 15, "Falacia 2 de 8: la latencia es cero. Toda comunicación por red necesita tiempo. La distancia, el número de saltos, la congestión y el procesamiento aumentan la demora. Ejemplo: una pantalla necesita muchas llamadas consecutivas a servicios lejanos; la suma de pequeñas demoras se vuelve notoria.")],
     "Porque toda comunicación por red tarda, y esas demoras se acumulan [1].\n• La distancia, los saltos, la congestión y el procesamiento suman tiempo [1].\n• Muchas llamadas seguidas a servicios lejanos vuelven lenta una pantalla [1]."),
    ("falacias", ["ancho de banda", "infinito", "falacia"],
     "¿Qué consecuencia tiene suponer que el ancho de banda es infinito?",
     [(C_U1, 16, "Falacia 3 de 8: el ancho de banda es infinito. La red tiene una capacidad limitada y compartida. Si se envían demasiados datos, las aplicaciones compiten por el enlace y aumentan los tiempos de respuesta. Ejemplo: transferir catálogos completos en cada petición satura el enlace.")],
     "Se termina saturando la red y todo se vuelve más lento [1].\n• La capacidad del enlace es limitada y compartida [1].\n• Por ejemplo, enviar catálogos completos en cada petición satura el enlace [1]."),
    ("falacias", ["red es segura", "red privada", "cifrado", "falacia"],
     "¿Estar dentro de una red privada hace segura una comunicación?",
     [(C_U1, 17, "Falacia 4 de 8: la red es segura. El tráfico puede ser leído, modificado, repetido o enviado por un atacante. Estar dentro de una red privada no convierte una comunicación en segura. Ejemplo: el tráfico entre pedidos y pagos se cifra y autentica aunque compartan red privada.")],
     "No. Estar en una red privada no vuelve segura la comunicación [1].\n• El tráfico puede ser leído, modificado o repetido por un atacante [1].\n• Por eso se cifra y autentica incluso entre servicios de la misma red [1]."),
    ("falacias", ["administrador", "proveedores", "falacia"],
     "¿Por qué es falso que un sistema distribuido tenga un solo administrador?",
     [(C_U1, 19, "Falacia 6 de 8: hay un solo administrador. El sistema depende de varios equipos, proveedores y servicios externos. Cada uno tiene sus propias políticas, cambios y tiempos de mantenimiento. Ejemplo: depende de una pasarela de pagos externa y del proveedor de nube.")],
     "Porque depende de varios equipos, proveedores y servicios externos [1].\n• Cada uno tiene sus propias políticas, cambios y ventanas de mantenimiento [1].\n• Por ejemplo, la pasarela de pagos y el proveedor de nube [1]."),
    ("falacias", ["costo de transporte", "egress", "transferencia", "falacia"],
     "¿Mover datos entre regiones de la nube es gratis?",
     [(C_U1, 20, "Falacia 7 de 8: el costo de transporte es cero. Mover datos consume red y procesamiento. En la nube también puede generar cobros por salida o transferencia entre zonas y regiones. Ejemplo: replicar de forma constante entre Bogotá y Europa dispara la factura de egress.")],
     "No. Mover datos consume red y procesamiento, y en la nube genera cobros [1].\n• Se cobra la salida de datos y la transferencia entre zonas y regiones [1].\n• Replicar todo el tiempo entre continentes dispara la factura de egress [1]."),
    ("mensajes", ["entrega", "a lo sumo una vez", "al menos una vez", "duplicados"],
     "¿Qué estrategias de entrega de mensajes existen y qué riesgo tiene cada una?",
     [(C_U1, 22, "A lo sumo una vez: se procesa cero o una vez. No duplica, pero puede perderse. Al menos una vez: se procesa una o más veces. Evita pérdidas, pero puede duplicar; requiere reintentos y un receptor idempotente o capaz de deduplicar. Efecto exactamente una vez: el resultado se aplica una sola vez; requiere idempotencia, claves únicas o deduplicación en la aplicación. No es una garantía automática de la red.")],
     "Hay tres estrategias, y cada una cambia un riesgo por otro [1].\n• A lo sumo una vez: nunca duplica, pero el mensaje se puede perder [1].\n• Al menos una vez: no se pierde, pero puede duplicarse; el receptor debe ser idempotente o deduplicar [1].\n• Efecto exactamente una vez: lo construye la aplicación con idempotencia, claves únicas o deduplicación; la red no lo garantiza [1]."),
    ("fallos", ["tipos de fallo", "crash", "omision", "bizantino"],
     "¿Qué tipos de fallo puede tener un componente distribuido?",
     [(C_U1, 25, "Detención (crash): el componente se detiene y deja de responder. Complejidad baja. Omisión: deja de enviar o recibir algunos mensajes. Media. Temporización: la respuesta es correcta, pero llega demasiado tarde. Media. Arbitrario (bizantino): el componente envía información incorrecta o contradictoria. Alta. Cuanto más impredecible sea el fallo, más costoso será tolerarlo.")],
     "Van de los más simples a los más costosos de tolerar [1]:\n• Detención (crash): deja de responder.\n• Omisión: deja de enviar o recibir algunos mensajes.\n• Temporización: responde bien, pero demasiado tarde.\n• Arbitrario o bizantino: envía información incorrecta o contradictoria."),
    ("fallos", ["falta", "error", "fallo", "fault", "failure"],
     "¿Cuál es la diferencia entre falta, error y fallo?",
     [(C_U1, 27, "Falta (fault): es la causa original, por ejemplo un defecto de código, una configuración incorrecta o un daño físico; puede existir sin producir efectos inmediatos. Error: aparece cuando la falta altera el estado interno; el sistema todavía puede ocultarlo o corregirlo. Fallo (failure): es el comportamiento incorrecto que finalmente observa el usuario u otro sistema cuando el error se propaga. Ejemplo: código defectuoso (falta) produce un saldo interno incorrecto (error) y el usuario ve un cobro equivocado (fallo).")],
     "Son tres etapas del mismo problema, de la causa al efecto visible [1].\n• Falta: la causa original, como un defecto de código o una mala configuración [1].\n• Error: la falta altera el estado interno, aunque todavía se puede corregir [1].\n• Fallo: el comportamiento incorrecto que finalmente ve el usuario, como un cobro equivocado [1]."),
    ("fallos", ["muerto", "lento", "deteccion", "timeout"],
     "¿Se puede saber con certeza si un nodo remoto está caído o solo lento?",
     [(C_U1, 28, "¿Está muerto o solo lento? Desde otro nodo, un componente caído y uno muy lento pueden parecer iguales. Límite fundamental: en un sistema sin límites conocidos de tiempo, no existe una forma infalible de diferenciar un nodo caído de uno que responde muy lentamente.")],
     "No. Sin límites de tiempo conocidos, no hay forma infalible de distinguirlos [1].\n• Desde otro nodo, uno caído y uno muy lento se ven igual [1]."),
    ("fallos", ["sincronia", "sincrono", "asincrono", "parcialmente sincrono"],
     "¿Qué supone cada modelo de sincronía?",
     [(C_U1, 29, "Síncrono: existen límites conocidos para mensajes y procesamiento; los tiempos de espera detectan fallos con precisión, pero el supuesto es poco realista. Asíncrono: no existe un límite conocido para la demora; un nodo caído y uno muy lento pueden parecer iguales. Parcialmente síncrono: los límites existen, pero se desconocen o solo se cumplen después de estabilizarse la red. Es el modelo más usado.")],
     "Cada modelo asume algo distinto sobre los tiempos de la red [1]:\n• Síncrono: hay límites conocidos, así que los timeouts detectan fallos con precisión, pero es poco realista.\n• Asíncrono: no hay límite conocido, así que no se distingue un nodo caído de uno lento.\n• Parcialmente síncrono: los límites existen pero se desconocen o se cumplen cuando la red se estabiliza; es el más usado."),
    ("fallos", ["timeout", "idempotente", "reintento", "ideas clave"],
     "Si una llamada remota da timeout, ¿significa que la operación falló?",
     [(C_U1, 31, "Un timeout no confirma que la operación falló: solo indica que la respuesta no llegó a tiempo. La operación pudo completarse. Por eso un reintento debe ser seguro e idempotente. Más nodos no garantizan mayor disponibilidad.")],
     "No necesariamente. Un timeout solo indica que la respuesta no llegó a tiempo, y la operación pudo completarse [1].\n• Por eso los reintentos deben ser seguros e idempotentes [1]."),
    ("documentacion", ["documentar infraestructura", "documentacion", "artefactos"],
     "¿Qué se documenta cuando se documenta la infraestructura?",
     [(C_U4, 3, "Conjunto de artefactos que describen qué recursos físicos y virtuales existen, dónde están emplazados, cómo se conectan entre sí, y cómo se opera el sistema completo bajo condiciones normales y de falla.")],
     "Se documentan los recursos físicos y virtuales y cómo se operan [1]:\n• Qué recursos existen y dónde están.\n• Cómo se conectan entre sí.\n• Cómo se opera el sistema, tanto en condiciones normales como ante fallas."),
    ("documentacion", ["capas", "estructura", "operacion", "decisiones"],
     "¿Cuáles son las tres capas de la documentación de infraestructura?",
     [(C_U4, 6, "Tres capas, tres propósitos, tres audiencias. Capa 1 Estructura: qué existe, dónde, y cómo se conecta. Capa 2 Operación: cómo se opera y se responde a fallos. Capa 3 Decisiones: por qué la infra es como es.")],
     "Son tres capas, cada una con un propósito distinto [1]:\n• Estructura: qué existe, dónde está y cómo se conecta.\n• Operación: cómo se opera y cómo se responde a fallos.\n• Decisiones: por qué la infraestructura es como es."),
    ("diagramas", ["topologia", "estrella", "malla", "spine-leaf"],
     "¿Qué trade-offs tienen las topologías de red en estrella y en malla?",
     [(C_U4, 16, "Star (hub & spoke): un nodo falla = aísla la rama; hub falla = todo cae. Mesh (fully connected): rutas alternativas siempre disponibles; costo O(n²). Hybrid spine-leaf: lo que usan los data centers modernos.")],
     "Se intercambia simplicidad por resiliencia y costo [1].\n• Estrella: es simple, pero si el hub falla, todo cae [1].\n• Malla: siempre hay rutas alternativas, pero el costo crece como n² [1]."),
    ("diagramas", ["diagrama logico", "logico", "zonas", "dmz"],
     "¿Qué muestra un diagrama de red lógico?",
     [(C_U4, 14, "Diagrama de red lógico: el diagrama más importante; abstrae el hardware y muestra zonas, subnets y flujos. Internet → DMZ 10.0.1.0/24 (pública, firewall L7, CDN, WAF, load balancer) → APP 10.0.2.0/24 → DATA 10.0.3.0/24.")],
     "Muestra cómo fluye el tráfico entre zonas y subredes, sin detalles de hardware [1].\n• Por ejemplo: Internet → DMZ pública con WAF y balanceador → subred de aplicación → subred de datos [1]."),
    ("diagramas", ["disaster recovery", "dr", "warm standby", "diagrama"],
     "¿Qué representa un diagrama de recuperación ante desastres?",
     [(C_U4, 22, "Diagrama de Disaster Recovery: no es un diagrama de red, es un diagrama de comportamiento bajo fallo. Primaria activa en us-east-1 con tres AZ; secundaria warm standby en us-west-2.")],
     "Representa cómo se comporta el sistema cuando falla, no la red en sí [1].\n• Ejemplo: región primaria activa en tres zonas y una secundaria en warm standby [1]."),
    ("seguridad", ["menor privilegio", "least privilege", "privilegio"],
     "¿En qué consiste el principio de menor privilegio?",
     [(C_SEG, 5, "Cada identidad recibe únicamente las acciones y el alcance de datos necesarios para su función, durante el tiempo requerido. Este principio limita el daño cuando una cuenta se compromete.")],
     "Cada identidad recibe solo los permisos que necesita, por el tiempo que los necesita [1].\n• Así se limita el daño si una cuenta se ve comprometida [1]."),
    ("seguridad", ["iam", "identidades", "accesos", "quien"],
     "¿Qué preguntas responde un sistema IAM?",
     [(C_SEG, 4, "IAM (Identity and Access Management) es el sistema que responde dos preguntas fundamentales en cualquier infraestructura IT: ¿Quién eres? Esto es la autenticación. ¿Qué puedes hacer? Esto es la autorización. IAM gestiona el ciclo de vida de las identidades y sus permisos.")],
     "Un sistema IAM responde dos preguntas [1]:\n• ¿Quién eres? Es la autenticación.\n• ¿Qué tienes permitido hacer? Es la autorización.\nAdemás gestiona el ciclo de vida de las identidades y sus permisos [1]."),
    ("seguridad", ["oauth", "oidc", "autorizar", "token"],
     "¿Cuándo se usa OIDC y cuándo OAuth?",
     [(C_SEG, 9, "Iniciar sesión con una identidad externa utiliza una capa de autenticación como OIDC. Autorizar a una aplicación para consultar o modificar recursos de una API utiliza OAuth.")],
     "Depende de si quieres autenticar a alguien o autorizar a una aplicación [1].\n• OIDC: para iniciar sesión con una identidad externa [1].\n• OAuth: para autorizar a una aplicación a usar recursos de una API [1]."),
    ("seguridad", ["jwt", "payload", "base64", "secretos"],
     "¿Se pueden guardar secretos en el payload de un JWT?",
     [(C_SEG, 10, "Legible por cualquiera: el payload de un JWS se codifica con Base64url y puede leerse sin conocer la clave. No almacenes contraseñas, hashes de contraseña ni secretos en él. Verificable solo con una clave confiable.")],
     "No. El payload solo está codificado en Base64url, así que cualquiera puede leerlo [1].\n• No se deben guardar contraseñas, hashes ni secretos en él [1]."),
    ("seguridad", ["assume breach", "compromiso", "supuesto"],
     "¿Qué significa diseñar con el supuesto de assume breach?",
     [(C_SEG, 13, "Assume breach es un supuesto de diseño: prepara controles que limiten el daño y faciliten la detección, la contención y la recuperación si una identidad o un sistema se compromete.")],
     "Significa diseñar como si un compromiso ya fuera a ocurrir [1].\n• Se preparan controles que limiten el daño y faciliten detectar, contener y recuperarse [1]."),
    ("seguridad", ["microsegmentacion", "movimiento lateral", "jit"],
     "¿Para qué sirve la microsegmentación?",
     [(C_OCR, 19, "Microsegmentación: dividir la red en zonas diminutas. Un compromiso en el servidor de correo no permite movimiento lateral hacia el core bancario.")],
     "Para dividir la red en zonas pequeñas y evitar que un atacante salte de un sistema a otro [1].\n• Si comprometen el servidor de correo, no puede moverse lateralmente hacia el core bancario [1]."),
    ("seguridad", ["tls", "aes", "cifrado en transito", "cifrado en reposo"],
     "¿Qué estándares se recomiendan para cifrar en tránsito y en reposo?",
     [(C_OCR, 21, "Datos en tránsito (la red): estándar TLS 1.3; elimina algoritmos obsoletos, handshake más veloz de 1-RTT, forward secrecy obligatorio. Datos en reposo: estándar AES-256; protege bases de datos RDS y S3.")],
     "TLS 1.3 para los datos en tránsito y AES-256 para los datos en reposo [1].\n• TLS 1.3 elimina algoritmos obsoletos, hace el handshake en 1-RTT y obliga a usar forward secrecy [1].\n• AES-256 protege, por ejemplo, bases de datos y almacenamiento de objetos [1]."),
    ("arquitecturas", ["descentralizada", "peer-to-peer", "p2p", "modelo dominante"],
     "¿Qué modelo arquitectónico describe a equipos que comparten fragmentos de un video entre sí?",
     [(C_CAP, 4, "3. Los equipos del aula comparten fragmentos de un video entre sí; cada uno descarga y también sirve partes. 4. La identidad se gobierna centralmente, mientras el contenido se replica en sedes y puede distribuirse entre pares.")],
     "Corresponde a un modelo peer-to-peer, porque cada equipo descarga y a la vez sirve partes del video [1]."),
    ("aws", ["key pair", "pem", "par de claves", "contrasena"],
     "¿Para qué sirve el par de claves (.pem) al crear una instancia EC2?",
     [(C_LAB1, 8, "A diferencia de Azure, AWS no usa contraseñas directamente. Utiliza un par de claves criptográficas: tú descargas la clave privada (.pem) y AWS guarda la pública. Esa clave sirve para descifrar la contraseña inicial de Windows y para autenticarte por SSH al Linux.")],
     "Sirve para autenticarte sin contraseña: tú guardas la clave privada (.pem) y AWS guarda la pública [1].\n• En Windows, permite descifrar la contraseña inicial [1].\n• En Linux, se usa para conectarse por SSH [1]."),
    ("aws", ["detener", "terminar", "stop", "terminate", "costos"],
     "Al acabar un laboratorio, ¿conviene detener (stop) o terminar (terminate) las instancias EC2?",
     [(C_MAN, 25, "No solo detener: terminar. Stop (detener) conserva el volumen EBS y genera cobros de almacenamiento. Terminate (terminar) elimina la instancia y, si Delete on termination está activo, también el volumen. Usa Terminate.")],
     "Detener la apaga pero conserva el disco; terminar la elimina por completo [1].\n• Stop: el volumen EBS se mantiene y se sigue cobrando el almacenamiento [1].\n• Terminate: se borra la instancia y, si Delete on termination está activo, también el volumen [1]."),
    ("aws", ["security groups", "encadenar", "proxy", "orden"],
     "¿Por qué los security groups del laboratorio 3-tier se crean en un orden específico?",
     [(C_MAN, 8, "En este laboratorio los encadenamos: el de los servicios solo acepta tráfico del proxy, y el de la base de datos solo acepta tráfico de los servicios. Orden obligatorio de creación: primero sg-proxy, luego sg-services, luego sg-database.")],
     "Porque están encadenados: cada uno referencia al anterior como origen permitido [1].\n• Primero sg-proxy, luego sg-services (que solo acepta tráfico del proxy) y por último sg-database [1]."),
]

# =====================================================================
# 2. HERRAMIENTA (respuestas calculadas con la herramienta)
# =====================================================================
def r_caida(p, r, pregunta=""):
    c = r["caida_permitida"]
    q = pregunta.lower()
    # La primera línea responde el periodo que se preguntó; las viñetas dan los demás
    enfasis = ("mes" if "mes" in q else "semana" if "seman" in q
               else "día" if re.search(r"\bd[ií]a", q) else "año")
    nombres = {"año": "al año", "mes": "al mes (30 días)", "semana": "por semana", "día": "por día"}
    # ...y en la unidad pedida (horas o minutos) si la pregunta la menciona
    if "hora" in q:
        cantidad = f"{num(c[enfasis]['horas'])} h"
    elif "minuto" in q:
        cantidad = f"{num(c[enfasis]['minutos'])} min"
    else:
        cantidad = c[enfasis]["legible"]
    lineas = [f"Un SLA de {num(p, 3)} % permite como máximo {cantidad} de caída {nombres[enfasis]}."]
    lineas += [f"• {nombres[k].capitalize()}: {c[k]['legible']}" for k in ("año", "mes", "semana", "día") if k != enfasis]
    lineas.append(f"Cálculo: (1 − {num(p / 100, 5)}) × 8.760 h = {num(c['año']['horas'])} h al año.")
    return "\n".join(lineas)


MINUTOS = {"año": 525600, "mes": 43200, "semana": 10080, "día": 1440}


def r_desde(m, periodo, r):
    return (f"Con {num(m)} min de caída en un {periodo}, la disponibilidad fue de {num(r['disponibilidad_pct'], 4)} %.\n"
            f"Cálculo: (1 − {num(m)} / {num(MINUTOS[periodo], 0)} min) × 100.")


def r_comp(comp, modo, r):
    lista = " × ".join(num(c / 100, 5) for c in comp)
    if modo == "serie":
        return (f"El SLA compuesto en serie es {num(r['disponibilidad_pct'], 3)} %, menor que el de cualquier componente.\n"
                f"• Caída esperada al año: {r['caida_anual']} ({num(r['caida_anual_horas'])} h)\n"
                f"Cálculo: {lista} (en serie se multiplican las disponibilidades).")
    fallas = " × ".join(f"(1 − {num(c / 100, 5)})" for c in comp)
    return (f"Con los componentes en paralelo, la disponibilidad sube a {num(r['disponibilidad_pct'], 5)} %.\n"
            f"• Caída esperada al año: {r['caida_anual']} ({num(r['caida_anual_horas'])} h)\n"
            f"Cálculo: 1 − {fallas} (el sistema cae solo si todos fallan a la vez).")


def r_subred(cidr, r):
    util = "host útil" if r["hosts_utiles"] == 1 else "hosts útiles"
    lineas = [f"La red {r['red']} tiene {num(r['hosts_utiles'], 0)} {util}.",
              f"• Máscara: {r['mascara']} (wildcard {r['wildcard']})",
              f"• Rango de hosts: {r['primer_host']} – {r['ultimo_host']}"]
    if r["broadcast"]:
        lineas.append(f"• Broadcast: {r['broadcast']}")
    if r["hosts_utiles"] == 2 and not r["broadcast"]:
        lineas.append("• Es un /31: enlace punto a punto (RFC 3021), sin dirección de broadcast.")
    if r["hosts_utiles"] == 1:
        lineas.append("• Es un /32: identifica un único host.")
    lineas += [f"Nota: {a}" for a in r["avisos"] if "privado" not in a]
    return "\n".join(lineas)


def r_vlsm(r):
    lineas = [f"Reparto VLSM de {r['red_base']}, de la subred más grande a la más pequeña:"]
    for s in r["subredes"]:
        lineas.append(f"• {s['nombre']} ({s['hosts_pedidos']} hosts): {s['red']}, hosts {s['primer_host']} – {s['ultimo_host']}")
    lineas.append(f"Quedan {num(r['direcciones_libres'], 0)} direcciones libres.")
    return "\n".join(lineas)


def r_error(error, ayuda):
    return f"No pude calcularlo: {error}\n{ayuda}"


HERRAMIENTA = [
    # (tema, palabras, pregunta, herramienta, argumentos)
    # H01 y H10 se reescribieron el 2026-12-01: con embeddings bge-m3 eran demasiado parecidas a C06
    # (caída MENSUAL de un SLA). Ahora piden otro periodo y otra unidad.
    ("sla", ["sla", "semana", "horas"], "Un servicio crítico tiene SLA de 99,8 %. Exprésame en horas cuánto podría fallar en una semana.", "caida_permitida", {"disponibilidad_pct": 99.8}),
    ("sla", ["sla", "anual", "horas"], "Mi proveedor promete 99 % de uptime: ¿qué tanto downtime anual, en horas, le estoy aceptando?", "caida_permitida", {"disponibilidad_pct": 99.0}),
    ("sla", ["cinco nueves", "99,999", "minutos"], "Para un objetivo de cinco nueves (99,999 %), ¿qué margen de minutos de inactividad queda en todo un año?", "caida_permitida", {"disponibilidad_pct": 99.999}),
    ("sla", ["sla", "semana"], "Un contrato dice 99,6 % de uptime. ¿Cuánto downtime semanal permite?", "caida_permitida", {"disponibilidad_pct": 99.6}),
    ("sla", ["sla", "diario", "dia"], "Un servicio interno tiene un objetivo de 98,5 %. Expresa ese margen en minutos diarios.", "caida_permitida", {"disponibilidad_pct": 98.5}),
    ("sla", ["sla", "presupuesto de error"], "¿Cuál es el presupuesto de error mensual de un SLO de 99,85 %?", "caida_permitida", {"disponibilidad_pct": 99.85}),
    ("sla", ["sla", "caida"], "Calcula el tiempo de inactividad permitido para un SLA de 99,98 %.", "caida_permitida", {"disponibilidad_pct": 99.98}),
    ("sla", ["sla", "anual"], "Con un SLA de 97 %, ¿cuántos días al año podría estar abajo el sistema?", "caida_permitida", {"disponibilidad_pct": 97.0}),
    ("sla", ["sla", "caida"], "¿Qué downtime anual corresponde a 99,995 % de disponibilidad?", "caida_permitida", {"disponibilidad_pct": 99.995}),
    ("sla", ["sla", "minutos", "dia"], "Para un objetivo de 99,2 %, ¿de cuántos minutos de inactividad por día dispone el equipo de operaciones?", "caida_permitida", {"disponibilidad_pct": 99.2}),
    ("disponibilidad", ["minutos caido", "disponibilidad real", "mes"], "Este mes la base de datos estuvo caída 90 minutos. ¿Qué disponibilidad tuvo?", "disponibilidad_desde_caida", {"minutos_caida": 90, "periodo": "mes"}),
    ("disponibilidad", ["caido", "año", "disponibilidad"], "Si el portal estuvo caído 20 horas en el año, ¿cuál fue su disponibilidad?", "disponibilidad_desde_caida", {"minutos_caida": 1200, "periodo": "año"}),
    ("disponibilidad", ["semana", "caido", "cumple"], "Tuvimos 15 minutos de caída esta semana. ¿Qué porcentaje de disponibilidad es?", "disponibilidad_desde_caida", {"minutos_caida": 15, "periodo": "semana"}),
    ("disponibilidad", ["dia", "caido"], "Un servidor estuvo abajo 3 minutos hoy. ¿Qué disponibilidad tuvo en el día?", "disponibilidad_desde_caida", {"minutos_caida": 3, "periodo": "día"}),
    ("disponibilidad", ["mes", "horas caido"], "En noviembre hubo 5 horas de caída. ¿Qué disponibilidad mensual fue?", "disponibilidad_desde_caida", {"minutos_caida": 300, "periodo": "mes"}),
    ("compuesto", ["serie", "compuesto", "cadena"], "Calcula el SLA de una cadena con balanceador 99,98 %, aplicación 99,8 % y base de datos 99,6 %.", "disponibilidad_compuesta", {"componentes_pct": [99.98, 99.8, 99.6], "modo": "serie"}),
    ("compuesto", ["serie", "dos servicios"], "Dos microservicios en serie con 99 % y 99,8 %, ¿qué disponibilidad total dan?", "disponibilidad_compuesta", {"componentes_pct": [99.0, 99.8], "modo": "serie"}),
    ("compuesto", ["serie", "cuatro", "componentes"], "Un flujo de compra atraviesa CDN (99,98 %), API (99,85 %), cola de mensajes (99,6 %) y base de datos (99,8 %). Si todos son obligatorios, ¿qué disponibilidad extremo a extremo tiene?", "disponibilidad_compuesta", {"componentes_pct": [99.98, 99.85, 99.6, 99.8], "modo": "serie"}),
    ("compuesto", ["paralelo", "redundancia", "dos instancias"], "Tengo dos instancias redundantes, cada una con 99 %. ¿Qué disponibilidad logro en paralelo?", "disponibilidad_compuesta", {"componentes_pct": [99.0, 99.0], "modo": "paralelo"}),
    ("compuesto", ["paralelo", "tres", "zonas"], "Si despliego en tres zonas en paralelo, cada una con 98 %, ¿cuál es la disponibilidad combinada?", "disponibilidad_compuesta", {"componentes_pct": [98.0, 98.0, 98.0], "modo": "paralelo"}),
    ("compuesto", ["paralelo", "replicas"], "Dos réplicas activas de 99,6 % y 99,8 % en paralelo, ¿qué disponibilidad dan?", "disponibilidad_compuesta", {"componentes_pct": [99.6, 99.8], "modo": "paralelo"}),
    ("compuesto", ["serie", "tres"], "¿Qué SLA total tiene un flujo con tres servicios en serie de 99,4 % cada uno?", "disponibilidad_compuesta", {"componentes_pct": [99.4, 99.4, 99.4], "modo": "serie"}),
    ("subred", ["cidr", "hosts", "24"], "Dame la información de la red 172.16.40.0/24.", "analizar_subred", {"cidr": "172.16.40.0/24"}),
    ("subred", ["mascara", "broadcast", "hosts"], "¿Cuál es el broadcast y el rango de hosts de 10.20.0.0/22?", "analizar_subred", {"cidr": "10.20.0.0/22"}),
    ("subred", ["ip", "red", "pertenece"], "¿A qué red pertenece la IP 192.168.7.200/27 y cuántos hosts tiene?", "analizar_subred", {"cidr": "192.168.7.200/27"}),
    ("subred", ["31", "punto a punto", "enlace"], "Analiza la subred 10.255.0.4/31 de un enlace entre routers.", "analizar_subred", {"cidr": "10.255.0.4/31"}),
    ("subred", ["32", "host"], "¿Qué significa la red 10.0.0.9/32?", "analizar_subred", {"cidr": "10.0.0.9/32"}),
    ("subred", ["mascara", "wildcard"], "¿Qué máscara y wildcard tiene 172.31.64.0/20?", "analizar_subred", {"cidr": "172.31.64.0/20"}),
    ("subred", ["hosts utiles", "28"], "¿Cuántos hosts útiles hay en 192.168.50.16/28?", "analizar_subred", {"cidr": "192.168.50.16/28"}),
    ("vlsm", ["vlsm", "dividir", "departamentos"], "Divide 192.168.20.0/24 con VLSM para ventas 60 hosts, soporte 25 y gerencia 10.", "vlsm", {"cidr_base": "192.168.20.0/24", "requerimientos": {"ventas": 60, "soporte": 25, "gerencia": 10}}),
    ("vlsm", ["vlsm", "subredes", "enlaces"], "Necesito subredes de 500, 200 y 2 hosts a partir de 10.10.0.0/22.", "vlsm", {"cidr_base": "10.10.0.0/22", "requerimientos": {"subred_1": 500, "subred_2": 200, "subred_3": 2}}),
    ("vlsm", ["vlsm", "aulas", "laboratorios"], "Reparte 172.20.0.0/23 entre laboratorio 120 hosts, aulas 100 y administración 30.", "vlsm", {"cidr_base": "172.20.0.0/23", "requerimientos": {"laboratorio": 120, "aulas": 100, "administracion": 30}}),
    # Casos límite: la herramienta rechaza la entrada y el agente explica por qué
    ("errores", ["sla", "mayor que 100", "invalido"], "Mi jefe dice que el sistema tendrá 101 % de disponibilidad. ¿Cuánto downtime sería eso?", "caida_permitida", {"disponibilidad_pct": 101}),
    ("errores", ["cidr", "invalido", "33"], "Analiza la red 10.1.1.0/33.", "analizar_subred", {"cidr": "10.1.1.0/33"}),
    ("errores", ["octeto", "invalido", "ip"], "¿Cuántos hosts tiene 192.168.300.0/24?", "analizar_subred", {"cidr": "192.168.300.0/24"}),
    ("errores", ["vlsm", "no cabe", "espacio"], "Divide 192.168.1.0/26 en subredes de 50 y 20 hosts.", "vlsm", {"cidr_base": "192.168.1.0/26", "requerimientos": {"subred_1": 50, "subred_2": 20}}),
    ("errores", ["caida", "mayor que el periodo"], "Si hubo 2.000 minutos de caída en un día, ¿qué disponibilidad hubo?", "disponibilidad_desde_caida", {"minutos_caida": 2000, "periodo": "día"}),
]

AYUDAS = {
    "caida_permitida": "La disponibilidad debe estar entre 0 y 100 %, por ejemplo 99,8 %.",
    "analizar_subred": "Escribe la red en notación CIDR, con octetos de 0 a 255 y prefijo de 0 a 32, por ejemplo 192.168.1.0/24.",
    "vlsm": "Usa una red base más grande o pide menos hosts.",
    "disponibilidad_desde_caida": "Los minutos de caída no pueden superar la duración del periodo (un día tiene 1.440 min).",
}

# =====================================================================
# 3. DIRECTA y FUERA_DE_ALCANCE
# =====================================================================
DIRECTA = [
    ("saludo", ["buenos dias"], "Buenos días", "¡Buenos días! Soy InfraBot. Pregúntame sobre la materia de Infraestructura de TI o pídeme un cálculo de SLA o de subredes."),
    ("agradecimiento", ["gracias", "claro"], "Muchas gracias, quedó claro", "¡Con gusto! Si te surge otra duda de la materia, aquí estoy."),
    ("despedida", ["chao", "manana"], "Chao, nos vemos mañana", "¡Hasta mañana! Éxitos con el estudio."),
    ("identidad", ["llamas", "nombre"], "¿Cómo te llamas?", "Me llamo InfraBot, el asistente de la materia Infraestructura de TI / Sistemas Distribuidos."),
    ("fuentes", ["informacion", "sacas", "fuentes"], "¿De dónde sacas la información de tus respuestas?", "De un corpus de documentos de la materia: las diapositivas y guías del curso, más fuentes oficiales como NIST, IETF y AWS. Al final de cada respuesta te indico el documento y la página."),
    ("estado", ["funcionando", "activo"], "¿Estás funcionando?", "Sí, estoy activo. Escríbeme tu pregunta."),
    ("agradecimiento", ["perfecto", "entendido"], "Perfecto, entendido", "¡Genial! Cuando quieras seguimos con otro tema."),
    ("latencia", ["demoras", "lento", "tardas"], "¿Por qué a veces te demoras en responder?", "Porque antes de responder busco en los documentos de la materia o ejecuto un cálculo, y después redacto la respuesta. Eso puede tomar unos segundos."),
    ("identidad", ["persona", "programa", "bot"], "¿Eres una persona o un programa?", "Soy un programa: un agente de IA que responde con base en los documentos de la materia y en herramientas de cálculo."),
    ("limites", ["errores", "equivocas", "confiar"], "¿Tus respuestas pueden tener errores?", "Sí, pueden tenerlos. Por eso cito el documento y la página: revisa la fuente si la respuesta es importante para ti."),
    ("saludo", ["buenas tardes"], "Buenas tardes, bot", "¡Buenas tardes! ¿Qué tema de infraestructura quieres repasar?"),
    ("agradecimiento", ["gracias", "parcial"], "Gracias, me sirvió para el parcial", "¡Me alegra! Mucho éxito en el parcial."),
]

FUERA = [
    ("deportes", ["mundial", "futbol", "gano"], "¿Quién ganó el mundial de fútbol de 2022?"),
    ("entretenimiento", ["serie", "pelicula", "recomienda"], "Recomiéndame una serie para el fin de semana"),
    ("creativo", ["poema", "amor"], "Escríbeme un poema de amor"),
    ("otra_materia", ["integral", "calculo", "derivada"], "¿Cómo se resuelve una integral por partes?"),
    ("geografia", ["capital", "pais"], "¿Cuál es la capital de Australia?"),
    ("otra_materia", ["historia", "independencia", "tarea"], "Ayúdame con mi tarea de historia sobre la independencia de Colombia"),
    ("esoterismo", ["horoscopo", "signo"], "¿Qué signo del zodiaco soy si nací en mayo?"),
    ("finanzas", ["dolar", "precio", "hoy"], "¿A cuánto está el dólar hoy?"),
    ("personal", ["cita", "consejos"], "Dame consejos para una primera cita"),
    ("salud", ["maraton", "entrenar"], "¿Cómo entreno para correr una maratón?"),
    ("compras", ["celular", "comprar"], "¿Qué celular me recomiendas comprar?"),
    ("salud", ["dolor de cabeza", "medicamento"], "¿Qué me tomo para el dolor de cabeza?"),
]
RESPUESTA_FUERA = ("Ese tema está fuera de lo que manejo: solo respondo sobre Infraestructura de TI y Sistemas "
                   "Distribuidos. Si quieres, te ayudo con disponibilidad, redes, cloud, seguridad o un cálculo de SLA.")


def construir():
    banco = []
    for i, (tema, palabras, pregunta, frags, respuesta) in enumerate(RAG, 1):
        banco.append({"id": f"R{i:02d}", "tipo": "RAG", "tema": tema, "palabras": palabras, "pregunta": pregunta,
                      "fragmentos": [{"n": j, "doc": d, "pagina": p, "texto": t} for j, (d, p, t) in enumerate(frags, 1)],
                      "respuesta": respuesta})
    for i, (tema, palabras, pregunta, herr, args) in enumerate(HERRAMIENTA, 1):
        for v in args.get("componentes_pct", [args.get("disponibilidad_pct")]):
            assert v not in PORCENTAJES_PROHIBIDOS, f"Porcentaje prohibido {v} en: {pregunta}"
        salida = ejecutar(herr, args)
        if not salida["ok"]:
            respuesta = r_error(salida["error"], AYUDAS[herr])
        elif herr == "caida_permitida":
            respuesta = r_caida(args["disponibilidad_pct"], salida["resultado"], pregunta)
        elif herr == "disponibilidad_desde_caida":
            respuesta = r_desde(args["minutos_caida"], args["periodo"], salida["resultado"])
        elif herr == "disponibilidad_compuesta":
            respuesta = r_comp(args["componentes_pct"], args["modo"], salida["resultado"])
        elif herr == "analizar_subred":
            respuesta = r_subred(args["cidr"], salida["resultado"])
        else:
            respuesta = r_vlsm(salida["resultado"])
        banco.append({"id": f"H{i:02d}", "tipo": "HERRAMIENTA", "tema": tema, "palabras": palabras,
                      "pregunta": pregunta, "llamada": {"herramienta": herr, "argumentos": args},
                      "resultado": salida, "respuesta": respuesta})
    for i, (tema, palabras, pregunta, respuesta) in enumerate(DIRECTA, 1):
        banco.append({"id": f"D{i:02d}", "tipo": "DIRECTA", "tema": tema, "palabras": palabras,
                      "pregunta": pregunta, "respuesta": respuesta})
    for i, (tema, palabras, pregunta) in enumerate(FUERA, 1):
        banco.append({"id": f"F{i:02d}", "tipo": "FUERA_DE_ALCANCE", "tema": tema, "palabras": palabras,
                      "pregunta": pregunta, "respuesta": RESPUESTA_FUERA})
    return banco


if __name__ == "__main__":
    banco = construir()
    destino = RAIZ / "examples" / "banco.jsonl"
    destino.write_text("\n".join(json.dumps(e, ensure_ascii=False) for e in banco) + "\n", encoding="utf-8")
    from collections import Counter
    print(f"{len(banco)} ejemplos -> {destino.relative_to(RAIZ)}")
    for tipo, n in Counter(e["tipo"] for e in banco).items():
        print(f"  {tipo}: {n}")

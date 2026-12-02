"""Pruebas del agente sin llamar a Gemini ni a Chroma (se simulan con monkeypatch)."""
import json

import pytest

from app.agent import agente, clasificador, fewshot


# ---------- Clasificador: reglas ----------
@pytest.mark.parametrize("pregunta,tipo", [
    ("Analiza 10.0.0.0/22", "HERRAMIENTA"),
    ("¿Qué máscara tiene la IP 192.168.1.10 en esa subred?", "HERRAMIENTA"),
    ("¿Cuánta caída permite un SLA de 99,8 % al mes?", "HERRAMIENTA"),
    ("Hola", "DIRECTA"),
    ("Buenas noches, ¿cómo vas?", "DIRECTA"),
])
def test_reglas(pregunta, tipo):
    assert clasificador.por_reglas(pregunta).tipo == tipo


@pytest.mark.parametrize("pregunta", [
    "Hola, ¿qué es el teorema CAP y para qué sirve?",   # saludo + pregunta real: decide el LLM
    "¿Por qué un SLA compuesto es menor?",               # habla de SLA pero sin números
    "¿Qué es la elasticidad?",
])
def test_reglas_no_aplican(pregunta):
    assert clasificador.por_reglas(pregunta) is None


def test_llm_invalido_usa_respaldo(monkeypatch):
    monkeypatch.setattr(clasificador, "chat", lambda *a, **k: ("no sé", {}))
    d = clasificador.clasificar("¿Qué es la elasticidad?")
    assert d.tipo == "RAG" and d.fuente == "respaldo"


def test_llm_caido_usa_respaldo(monkeypatch):
    def falla(*a, **k):
        raise ConnectionError("sin red")
    monkeypatch.setattr(clasificador, "chat", falla)
    d = clasificador.clasificar("¿Qué es la elasticidad?")
    assert d.tipo == "RAG" and d.fuente == "respaldo"


def test_cuerpo_quita_material_revisado():
    from app.evaluacion import cuerpo, puntaje_estructura
    r = "No encontré eso en el material.\n\nMaterial revisado (sin cita explícita):\n• a.pdf, pág. 1"
    assert cuerpo(r) == "No encontré eso en el material."
    assert puntaje_estructura(r, "RAG") == 0  # las viñetas de la lista de fuentes no cuentan


def test_llm_valido(monkeypatch):
    monkeypatch.setattr(clasificador, "chat",
                        lambda *a, **k: ('```json\n{"tipo": "FUERA_DE_ALCANCE", "motivo": "deportes"}\n```', {}))
    assert clasificador.clasificar("¿Quién ganó el partido?").tipo == "FUERA_DE_ALCANCE"


# ---------- Few-shot ----------
def test_banco_tiene_100_y_todos_los_tipos():
    banco = fewshot.cargar_banco()
    assert len(banco) >= 100
    assert {e["tipo"] for e in banco} == set(clasificador.TIPOS)
    assert len({e["id"] for e in banco}) == len(banco)


def test_seleccion_varia_con_la_pregunta():
    a = [e["id"] for e in fewshot.por_tipo("¿Qué es la elasticidad y el autoescalado?", "RAG")]
    b = [e["id"] for e in fewshot.por_tipo("¿Qué es un token JWT y su payload?", "RAG")]
    assert len(a) == len(b) == 3 and a != b
    assert any(e["tema"] == "seguridad" for e in fewshot.cargar_banco() if e["id"] in b)


def test_seleccion_respeta_tipo():
    for e in fewshot.por_tipo("Divide la red con VLSM", "HERRAMIENTA"):
        assert e["tipo"] == "HERRAMIENTA"


# ---------- Ciclo del agente ----------
FRAGS = [
    {"doc": "a.pdf", "pagina": 3, "texto": "La elasticidad ajusta recursos sola.", "origen": "curso", "similitud": 0.8},
    {"doc": "b.pdf", "pagina": 9, "texto": "Otro tema.", "origen": "externo", "similitud": 0.5},
]


def test_fuentes_las_pone_el_codigo():
    texto, info = agente.agregar_fuentes("Se ajusta sola [1]. Dato raro [7].", FRAGS)
    assert "• a.pdf, pág. 3" in texto and "b.pdf" not in texto
    assert info == {"citas": [1], "citas_invalidas": [7]}


def test_sin_citas_muestra_consultados():
    texto, info = agente.agregar_fuentes("Respuesta sin citas.", FRAGS)
    assert "sin cita explícita" in texto and info["citas"] == []


def test_ruta_rag(monkeypatch):
    monkeypatch.setattr(agente, "chat", lambda *a, **k: ("Se ajusta sola [1].", {"entrada": 10, "salida": 5}))
    texto, traza = agente.responder("¿Qué es la elasticidad?", fragmentos=FRAGS, guardar=False,
                                    decision=clasificador.Decision("RAG", "llm", "conceptual"))
    assert traza["tipo_final"] == "RAG" and traza["citas"] == [1]
    assert "a.pdf, pág. 3" in texto and len(traza["ejemplos"]) == 3


def test_ruta_herramienta(monkeypatch):
    respuestas = iter([
        ('{"herramienta": "caida_permitida", "argumentos": {"disponibilidad_pct": 99.8}}', {}),
        ("Permite unas 17,52 h al año.", {}),
    ])
    monkeypatch.setattr(agente, "chat", lambda *a, **k: next(respuestas))
    texto, traza = agente.responder("¿Cuánta caída permite 99,8 % de SLA?", guardar=False)
    assert traza["decision"]["fuente"] == "regla"
    assert traza["herramienta"]["salida"]["ok"] is True
    assert traza["herramienta"]["salida"]["resultado"]["caida_permitida"]["año"]["horas"] == pytest.approx(17.52)


def test_correccion_herramienta_a_rag(monkeypatch):
    respuestas = iter([('{"herramienta": null}', {}), ("No está en los fragmentos.", {})])
    monkeypatch.setattr(agente, "chat", lambda *a, **k: next(respuestas))
    _, traza = agente.responder("¿Qué dice AWS del 99,8 % de disponibilidad?", fragmentos=FRAGS, guardar=False)
    assert traza["correccion"]["a"] == "RAG" and traza["tipo_final"] == "RAG"


def test_modo_fewshot_por_llamada(monkeypatch):
    modos = []
    monkeypatch.setattr(agente.fewshot, "seleccionar", lambda q, t, modo=None, n=3: (modos.append(modo), [])[1])
    monkeypatch.setattr(agente, "chat", lambda *a, **k: ("Ok [1].", {}))
    d = clasificador.Decision("RAG", "llm", "")
    _, t1 = agente.responder("x", fragmentos=FRAGS, decision=d, guardar=False, modo_fewshot="similitud")
    _, t2 = agente.responder("x", fragmentos=FRAGS, decision=d, guardar=False, modo_fewshot="tipo")
    assert modos == ["similitud", "tipo"] and t1["modo_fewshot"] == "similitud"


def test_sin_banco_no_envia_ejemplos(monkeypatch):
    enviados = []
    monkeypatch.setattr(agente, "chat", lambda m, **k: (enviados.append(m), ("Ok [1].", {}))[1])
    agente.responder("¿Qué es la elasticidad?", fragmentos=FRAGS, usar_banco=False, guardar=False,
                     decision=clasificador.Decision("RAG", "llm", ""))
    con = []
    monkeypatch.setattr(agente, "chat", lambda m, **k: (con.append(m), ("Ok [1].", {}))[1])
    agente.responder("¿Qué es la elasticidad?", fragmentos=FRAGS, usar_banco=True, guardar=False,
                     decision=clasificador.Decision("RAG", "llm", ""))
    assert "Ejemplos resueltos" not in enviados[0][1]["content"]
    assert "Ejemplos resueltos" in con[0][1]["content"]
    assert enviados[0][0] == con[0][0]  # mismo prompt de sistema en ambas versiones


def test_traza_se_guarda(monkeypatch, tmp_path):
    monkeypatch.setattr(agente.trazas.config, "TRACES_DIR", str(tmp_path))
    monkeypatch.setattr(agente, "chat", lambda *a, **k: ("¡Hola!", {}))
    agente.responder("Hola", chat_id=1)
    linea = next(tmp_path.glob("*.jsonl")).read_text(encoding="utf-8").strip()
    assert json.loads(linea)["decision"]["tipo"] == "DIRECTA"


# ---------- Métricas de evaluación ----------
from app import evaluacion as ev  # noqa: E402


def test_acierto_doc_y_pagina():
    assert ev.acierto(FRAGS, "b.pdf", "9") == 2
    assert ev.acierto(FRAGS, "b.pdf", 8) is None


def test_puntaje_herramienta_redondeo():
    traza = {"tipo_final": "HERRAMIENTA", "herramienta": {"salida": {"ok": True}}}
    esperado = "99,35 % (0,999 × 0,9995 × 0,995), unas 56,9 h de caída al año."
    assert ev.puntaje_herramienta(traza, "HERRAMIENTA", esperado, "El SLA total es 99,3508 %.") == 2
    assert ev.puntaje_herramienta(traza, "HERRAMIENTA", esperado, "El SLA total es 98 %.") == 1
    assert ev.puntaje_herramienta({"tipo_final": "RAG"}, "HERRAMIENTA", esperado, "") == 0


def test_puntaje_formato_y_citacion():
    assert ev.puntaje_formato("Respuesta directa.\n• detalle [1]\n\nFuentes:\n• a.pdf, pág. 3") == 2
    assert ev.puntaje_formato("**Respuesta** en markdown") == 1
    traza = {"citas": [1], "citas_invalidas": []}
    assert ev.puntaje_citacion(traza, "RAG", "a.pdf", "3", FRAGS) == 2
    assert ev.puntaje_citacion(traza, "RAG", "b.pdf", "9", FRAGS) == 1
    assert ev.puntaje_citacion({"citas": []}, "RAG", "a.pdf", "3", FRAGS) == 0


def test_correccion_regla_conceptual(monkeypatch):
    q = "¿Qué significa un SLA de 99,99 % en un despliegue Multi-AZ según el curso?"
    monkeypatch.setattr(clasificador.config, "REGLAS_VERSION", 1)
    assert clasificador.por_reglas(q).tipo == "HERRAMIENTA"   # v1: decisión incorrecta
    monkeypatch.setattr(clasificador.config, "REGLAS_VERSION", 2)
    assert clasificador.por_reglas(q) is None                 # v2: la decide el LLM
    assert clasificador.por_reglas("¿Cuánta caída permite un SLA de 99,8 %?").tipo == "HERRAMIENTA"

import pytest

from app.tools import ejecutar, sla, subnet
from app.tools.sla import ErrorEntrada


# ---------- SLA ----------
def test_tres_nueves_por_anio():
    r = sla.caida_permitida(99.9)
    assert r["caida_permitida"]["año"]["minutos"] == pytest.approx(525.6)


def test_horas_al_anio():
    assert sla.caida_permitida(99.7)["caida_permitida"]["año"]["horas"] == pytest.approx(26.28)


def test_cien_por_ciento_cero_caida():
    assert sla.caida_permitida(100)["caida_permitida"]["mes"]["minutos"] == 0


@pytest.mark.parametrize("malo", [0, -1, 100.1, "99.9", True, None])
def test_porcentaje_invalido(malo):
    with pytest.raises(ErrorEntrada):
        sla.caida_permitida(malo)


def test_disponibilidad_desde_caida():
    r = sla.disponibilidad_desde_caida(43.2, "mes")
    assert r["disponibilidad_pct"] == pytest.approx(99.9)


def test_caida_mayor_que_periodo():
    with pytest.raises(ErrorEntrada):
        sla.disponibilidad_desde_caida(2000, "día")


def test_serie_y_paralelo():
    assert sla.disponibilidad_compuesta([99, 99], "serie")["disponibilidad_pct"] == pytest.approx(98.01)
    assert sla.disponibilidad_compuesta([99, 99], "paralelo")["disponibilidad_pct"] == pytest.approx(99.99)


def test_lista_vacia():
    with pytest.raises(ErrorEntrada):
        sla.disponibilidad_compuesta([], "serie")


# ---------- Subredes ----------
def test_red_24():
    r = subnet.analizar("192.168.1.0/24")
    assert r["hosts_utiles"] == 254 and r["broadcast"] == "192.168.1.255"


def test_ip_de_host_se_normaliza():
    r = subnet.analizar("10.0.5.77/22")
    assert r["red"] == "10.0.4.0/22" and r["avisos"]


def test_31_y_32():
    assert subnet.analizar("10.0.0.0/31")["hosts_utiles"] == 2
    assert subnet.analizar("10.0.0.1/32")["hosts_utiles"] == 1


@pytest.mark.parametrize("malo", ["192.168.1.0", "300.1.1.1/24", "10.0.0.0/33", "", 123])
def test_cidr_invalido(malo):
    with pytest.raises(ErrorEntrada):
        subnet.analizar(malo)


def test_prefijo_para_hosts():
    assert subnet.prefijo_para_hosts(50) == 26
    assert subnet.prefijo_para_hosts(62) == 26
    assert subnet.prefijo_para_hosts(63) == 25


def test_vlsm_ordena_y_alinea():
    r = subnet.vlsm("192.168.10.0/24", {"ventas": 50, "ti": 100, "enlace": 2})
    nombres = [s["nombre"] for s in r["subredes"]]
    assert nombres == ["ti", "ventas", "enlace"]
    assert r["subredes"][0]["red"] == "192.168.10.0/25"
    assert r["subredes"][1]["red"] == "192.168.10.128/26"


def test_vlsm_sin_espacio():
    with pytest.raises(ErrorEntrada):
        subnet.vlsm("192.168.10.0/26", [60, 30])


# ---------- Registro ----------
def test_ejecutar_no_lanza_excepciones():
    assert ejecutar("analizar_subred", {"cidr": "basura"})["ok"] is False
    assert ejecutar("no_existe", {})["ok"] is False
    assert ejecutar("caida_permitida", {"otro": 1})["ok"] is False
    assert ejecutar("caida_permitida", {"disponibilidad_pct": 99.99})["ok"] is True

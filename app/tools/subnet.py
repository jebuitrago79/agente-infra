"""Calculadora de subredes IPv4 (análisis de una red y VLSM).

Usa el módulo estándar `ipaddress` para la aritmética binaria; lo que
aportamos es la validación, los casos límite y el formato de salida.
"""
import ipaddress
from math import ceil, log2

from .sla import ErrorEntrada


def _parsear(cidr):
    if not isinstance(cidr, str) or "/" not in cidr:
        raise ErrorEntrada(f"Escribe la red en notación CIDR, por ejemplo 192.168.1.0/24; recibí {cidr!r}.")
    try:
        red = ipaddress.IPv4Network(cidr.strip(), strict=False)
    except (ipaddress.AddressValueError, ipaddress.NetmaskValueError, ValueError) as e:
        raise ErrorEntrada(f"CIDR inválido {cidr!r}: {e}")
    ip_dada = ipaddress.IPv4Address(cidr.strip().split("/")[0])
    return red, ip_dada


def analizar(cidr):
    """Datos de la subred que contiene la IP/prefijo dado."""
    red, ip_dada = _parsear(cidr)
    p = red.prefixlen
    if p == 32:          # una sola dirección (loopback, ruta de host)
        primera = ultima = red.network_address
        utiles = 1
    elif p == 31:        # enlaces punto a punto, RFC 3021: ambas direcciones usables
        primera, ultima = red.network_address, red.broadcast_address
        utiles = 2
    else:
        primera, ultima = red.network_address + 1, red.broadcast_address - 1
        utiles = red.num_addresses - 2
    avisos = []
    if ip_dada != red.network_address and p < 31:
        avisos.append(f"{ip_dada} no es la dirección de red; se usó {red.network_address}/{p}.")
    if red.is_private:
        avisos.append("Es un rango privado (RFC 1918 u otro reservado).")
    return {
        "red": str(red),
        "mascara": str(red.netmask),
        "wildcard": str(red.hostmask),
        "broadcast": str(red.broadcast_address) if p < 31 else None,
        "primer_host": str(primera),
        "ultimo_host": str(ultima),
        "total_direcciones": red.num_addresses,
        "hosts_utiles": utiles,
        "avisos": avisos,
    }


def prefijo_para_hosts(hosts):
    """Prefijo más pequeño que aloja `hosts` hosts útiles (resta red y broadcast)."""
    if not isinstance(hosts, int) or isinstance(hosts, bool) or hosts < 1:
        raise ErrorEntrada("La cantidad de hosts debe ser un entero mayor o igual a 1.")
    if hosts == 1:
        return 32
    if hosts == 2:
        return 31
    bits = ceil(log2(hosts + 2))
    if bits > 32:
        raise ErrorEntrada("Ninguna red IPv4 aloja tantos hosts.")
    return 32 - bits


def vlsm(cidr_base, requerimientos):
    """Reparte una red base en subredes de distinto tamaño (de mayor a menor).

    requerimientos: dict {"nombre": hosts} o lista de enteros.
    """
    base, _ = _parsear(cidr_base)
    if isinstance(requerimientos, list):
        requerimientos = {f"subred_{i+1}": h for i, h in enumerate(requerimientos)}
    if not isinstance(requerimientos, dict) or not requerimientos:
        raise ErrorEntrada("Indica al menos una subred con su cantidad de hosts.")
    if len(requerimientos) > 64:
        raise ErrorEntrada("Máximo 64 subredes.")

    # Ordenar de mayor a menor evita fragmentar el espacio de direcciones
    orden = sorted(requerimientos.items(), key=lambda kv: kv[1], reverse=True)
    siguiente = int(base.network_address)
    fin = int(base.broadcast_address)
    asignadas = []
    for nombre, hosts in orden:
        pref = prefijo_para_hosts(hosts)
        if pref < base.prefixlen:
            raise ErrorEntrada(f"'{nombre}' necesita un /{pref}, más grande que la red base /{base.prefixlen}.")
        tam = 2 ** (32 - pref)
        siguiente = ceil(siguiente / tam) * tam  # alinear al límite del bloque
        if siguiente + tam - 1 > fin:
            raise ErrorEntrada(f"No hay espacio en {base} para '{nombre}' ({hosts} hosts, /{pref}).")
        sub = ipaddress.IPv4Network((siguiente, pref))
        datos = analizar(str(sub))
        asignadas.append({"nombre": nombre, "hosts_pedidos": hosts, **datos})
        siguiente += tam
    usadas = sum(a["total_direcciones"] for a in asignadas)
    return {
        "red_base": str(base),
        "subredes": asignadas,
        "direcciones_usadas": usadas,
        "direcciones_libres": base.num_addresses - usadas,
    }

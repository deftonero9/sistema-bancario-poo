from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_DOWN


def formatear_mxn(centavos: int) -> str:
    monto = Decimal(centavos) / Decimal("100")
    return f"${monto:,.2f}"


def parsear_importe_mxn(valor_texto: str) -> int:
    limpio = valor_texto.strip().replace("$", "").replace(",", "")
    if not limpio:
        raise ValueError("El importe no puede estar vacío.")
    try:
        monto = Decimal(limpio)
    except InvalidOperation as exc:
        raise ValueError("Ingresa un importe numérico válido.") from exc

    if monto <= Decimal("0"):
        raise ValueError("El importe debe ser mayor a $0.00.")

    if monto.as_tuple().exponent < -2:
        raise ValueError("El importe acepta como máximo dos decimales.")

    centavos = int((monto * Decimal("100")).quantize(Decimal("1"), rounding=ROUND_DOWN))
    if centavos <= 0:
        raise ValueError("El importe debe ser mayor a $0.00.")
    return centavos


def validar_nombre_completo(nombre: str) -> str:
    partes = [p for p in nombre.strip().split() if p]
    if len(partes) < 2:
        raise ValueError("Ingresa el nombre completo del titular (nombre y apellido).")
    return " ".join(partes)


@dataclass
class Cuenta:
    numero_cuenta: str
    titular: str
    saldo_centavos: int
    fecha_creacion: str


@dataclass
class Movimiento:
    id: int
    numero_cuenta: str
    tipo_operacion: str
    importe_centavos: int
    saldo_resultante_centavos: int
    fecha_hora: str
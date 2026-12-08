"""Entidades y errores compartidos por todas las capas."""
from dataclasses import dataclass

DEPOSITO = "DEPOSITO"
RETIRO = "RETIRO"


@dataclass(frozen=True)
class Cuenta:
    """Datos de una cuenta bancaria."""
    numero: str
    titular: str
    saldo_centavos: int
    fecha_apertura: str


@dataclass(frozen=True)
class Movimiento:
    """Un depósito o retiro registrado."""
    id: int
    numero_cuenta: str
    tipo: str
    importe_centavos: int
    fecha: str


def formatear_dinero(centavos: int) -> str:
    """Convierte centavos en texto: 65000 -> $650.00."""
    pesos, resto = divmod(centavos, 100)
    return f"${pesos:,}.{resto:02d}"


class ErrorBancario(Exception):
    """Error esperado, con un mensaje apto para mostrar al usuario."""


class NombreInvalido(ErrorBancario):
    """El nombre del titular no es válido."""


class ImporteInvalido(ErrorBancario):
    """El importe no es válido."""


class CuentaNoEncontrada(ErrorBancario):
    """No existe la cuenta."""


class SaldoInsuficiente(ErrorBancario):
    """El retiro supera el saldo."""


class NumeroDuplicado(ErrorBancario):
    """El número de cuenta ya existe."""


class ErrorDeDatos(ErrorBancario):
    """Falló la base de datos."""

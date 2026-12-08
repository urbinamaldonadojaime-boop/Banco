"""Reglas bancarias: validaciones y operaciones. No conoce Tkinter ni SQL."""
import re
import secrets
import unicodedata
from datetime import datetime

from .modelos import (DEPOSITO, RETIRO, Cuenta, CuentaNoEncontrada, ErrorDeDatos,
                      ImporteInvalido, NombreInvalido, NumeroDuplicado,
                      SaldoInsuficiente, formatear_dinero)

PATRON_IMPORTE = re.compile(r"([0-9]+)(?:\.([0-9]{1,2}))?")
IMPORTE_MAXIMO_CENTAVOS = 1_000_000_000_00
SALDO_MAXIMO_CENTAVOS = 1_000_000_000_000_00


def generar_numero_cuenta() -> str:
    """Número aleatorio de 10 dígitos."""
    return str(secrets.randbelow(9_000_000_000) + 1_000_000_000)


def validar_titular(nombre: str) -> str:
    """Exige nombre y apellido; devuelve el nombre sin espacios sobrantes."""
    palabras = unicodedata.normalize("NFC", nombre).split()
    solo_letras = all(
        palabra[0].isalpha() and all(c.isalpha() or c in "'-." for c in palabra)
        for palabra in palabras)
    if not palabras:
        raise NombreInvalido("Escriba el nombre del titular.")
    if not solo_letras:
        raise NombreInvalido("El nombre solo puede contener letras.")
    if sum(len(p.strip("'-.")) >= 2 for p in palabras) < 2:
        raise NombreInvalido("Escriba el nombre completo (nombre y apellido).")
    nombre_limpio = " ".join(palabras)
    if len(nombre_limpio) > 80:
        raise NombreInvalido("El nombre no puede superar 80 caracteres.")
    return nombre_limpio


def convertir_importe(texto: str) -> int:
    """Convierte '150.5' en 15050 centavos (sin usar float)."""
    coincidencia = PATRON_IMPORTE.fullmatch(texto.strip())
    if not coincidencia:
        raise ImporteInvalido(
            "Importe inválido. Use un número positivo con hasta dos decimales, "
            "sin comas ni signos. Ejemplo: 1500.50")
    pesos, decimales = coincidencia.groups()
    if len(pesos.lstrip("0")) > 10:
        raise ImporteInvalido("El importe es demasiado grande.")
    centavos = int(pesos) * 100 + int((decimales or "").ljust(2, "0"))
    if centavos == 0:
        raise ImporteInvalido("El importe debe ser mayor que cero.")
    if centavos > IMPORTE_MAXIMO_CENTAVOS:
        raise ImporteInvalido(
            f"El máximo por operación es {formatear_dinero(IMPORTE_MAXIMO_CENTAVOS)}.")
    return centavos


class ServicioBancario:
    """Operaciones que un cliente puede realizar."""

    def __init__(self, repositorio, generador=generar_numero_cuenta, reloj=datetime.now):
        """Recibe el repositorio; generador y reloj se pueden sustituir en pruebas."""
        self._repositorio = repositorio
        self._generador = generador
        self._reloj = reloj

    def abrir_cuenta(self, titular: str) -> Cuenta:
        """Valida el titular y crea una cuenta con saldo cero."""
        titular = validar_titular(titular)
        for _ in range(20):
            cuenta = Cuenta(self._generador(), titular, 0, self._ahora())
            try:
                with self._repositorio.transaccion():
                    self._repositorio.insertar_cuenta(cuenta)
                return cuenta
            except NumeroDuplicado:
                continue
        raise ErrorDeDatos("No se pudo generar un número de cuenta único.")

    def buscar_cuenta(self, numero: str) -> Cuenta:
        """Devuelve la cuenta o lanza CuentaNoEncontrada."""
        numero = numero.strip()
        cuenta = self._repositorio.obtener_cuenta(numero)
        if cuenta is None:
            raise CuentaNoEncontrada(f"No existe la cuenta '{numero}'.")
        return cuenta

    def listar_cuentas(self):
        """Todas las cuentas."""
        return self._repositorio.listar_cuentas()

    def historial(self, numero: str):
        """Movimientos de una cuenta existente."""
        return self._repositorio.listar_movimientos(self.buscar_cuenta(numero).numero)

    def depositar(self, numero: str, importe: str) -> Cuenta:
        """Suma un importe válido al saldo."""
        return self._registrar(numero, DEPOSITO, convertir_importe(importe))

    def retirar(self, numero: str, importe: str) -> Cuenta:
        """Resta un importe válido si hay saldo suficiente."""
        return self._registrar(numero, RETIRO, convertir_importe(importe))

    def _registrar(self, numero, tipo, centavos):
        """Guarda saldo y movimiento en una sola transacción."""
        # Lectura, validación y escritura ocurren dentro de la misma transacción.
        with self._repositorio.transaccion():
            cuenta = self.buscar_cuenta(numero)
            if tipo == RETIRO:
                if centavos > cuenta.saldo_centavos:
                    raise SaldoInsuficiente(
                        "Saldo insuficiente. Disponible: "
                        f"{formatear_dinero(cuenta.saldo_centavos)}.")
                saldo = cuenta.saldo_centavos - centavos
            else:
                saldo = cuenta.saldo_centavos + centavos
                if saldo > SALDO_MAXIMO_CENTAVOS:
                    raise ImporteInvalido("El depósito supera el saldo máximo permitido.")
            self._repositorio.actualizar_saldo(cuenta.numero, saldo)
            self._repositorio.insertar_movimiento(cuenta.numero, tipo, centavos, self._ahora())
        return self.buscar_cuenta(cuenta.numero)

    def _ahora(self):
        """Fecha y hora actual como texto."""
        return self._reloj().strftime("%Y-%m-%d %H:%M:%S")

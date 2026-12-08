"""Acceso a datos: es el único módulo que conoce SQL y SQLite."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from .modelos import Cuenta, ErrorDeDatos, Movimiento, NumeroDuplicado

RUTA_BD = Path(__file__).resolve().parent.parent / "banco.db"

ESQUEMA = (
    """CREATE TABLE IF NOT EXISTS cuentas (
        numero         TEXT PRIMARY KEY,
        titular        TEXT NOT NULL,
        saldo_centavos INTEGER NOT NULL DEFAULT 0 CHECK (saldo_centavos >= 0),
        fecha_apertura TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS movimientos (
        id               INTEGER PRIMARY KEY AUTOINCREMENT,
        numero_cuenta    TEXT NOT NULL REFERENCES cuentas (numero),
        tipo             TEXT NOT NULL CHECK (tipo IN ('DEPOSITO', 'RETIRO')),
        importe_centavos INTEGER NOT NULL CHECK (importe_centavos > 0),
        fecha            TEXT NOT NULL
    )""",
)


class RepositorioBanco:
    """Guarda y consulta cuentas y movimientos."""

    def __init__(self, ruta_bd):
        """Abre (o crea) la base de datos y sus tablas."""
        try:
            # isolation_level=None: las transacciones se controlan a mano.
            self._conexion = sqlite3.connect(ruta_bd, isolation_level=None)
            self._conexion.execute("PRAGMA foreign_keys = ON")
            for sentencia in ESQUEMA:
                self._conexion.execute(sentencia)
        except sqlite3.Error as error:
            raise ErrorDeDatos(f"No se pudo abrir la base de datos: {error}") from error

    def cerrar(self):
        """Cierra la conexión."""
        self._conexion.close()

    @contextmanager
    def transaccion(self):
        """Todo lo ejecutado dentro se confirma junto o no se guarda nada."""
        try:
            self._conexion.execute("BEGIN IMMEDIATE")
            yield
            self._conexion.execute("COMMIT")
        except sqlite3.Error as error:
            self._revertir()
            raise ErrorDeDatos(f"No se pudo guardar la operación: {error}") from error
        except BaseException:
            self._revertir()
            raise

    def _revertir(self):
        """Deshace la transacción en curso."""
        if self._conexion.in_transaction:
            self._conexion.execute("ROLLBACK")

    def _consultar(self, sql, parametros=()):
        """Ejecuta una consulta parametrizada."""
        try:
            return self._conexion.execute(sql, parametros).fetchall()
        except sqlite3.Error as error:
            raise ErrorDeDatos(f"No se pudo consultar la base de datos: {error}") from error

    def insertar_cuenta(self, cuenta: Cuenta):
        """Guarda una cuenta nueva."""
        try:
            self._conexion.execute(
                "INSERT INTO cuentas (numero, titular, saldo_centavos, fecha_apertura) "
                "VALUES (?, ?, ?, ?)",
                (cuenta.numero, cuenta.titular, cuenta.saldo_centavos, cuenta.fecha_apertura),
            )
        except sqlite3.IntegrityError as error:
            if "UNIQUE" in str(error):
                raise NumeroDuplicado("El número de cuenta ya existe.") from error
            raise ErrorDeDatos(f"No se pudo crear la cuenta: {error}") from error
        except sqlite3.Error as error:
            raise ErrorDeDatos(f"No se pudo crear la cuenta: {error}") from error

    def obtener_cuenta(self, numero):
        """Devuelve la cuenta o None si no existe."""
        filas = self._consultar(
            "SELECT numero, titular, saldo_centavos, fecha_apertura "
            "FROM cuentas WHERE numero = ?", (numero,))
        return Cuenta(*filas[0]) if filas else None

    def listar_cuentas(self):
        """Devuelve todas las cuentas ordenadas por titular."""
        filas = self._consultar(
            "SELECT numero, titular, saldo_centavos, fecha_apertura "
            "FROM cuentas ORDER BY titular, numero")
        return [Cuenta(*fila) for fila in filas]

    def actualizar_saldo(self, numero, saldo_centavos):
        """Cambia el saldo (usar dentro de transaccion)."""
        self._conexion.execute(
            "UPDATE cuentas SET saldo_centavos = ? WHERE numero = ?",
            (saldo_centavos, numero))

    def insertar_movimiento(self, numero, tipo, importe_centavos, fecha):
        """Registra un movimiento (usar dentro de transaccion)."""
        self._conexion.execute(
            "INSERT INTO movimientos (numero_cuenta, tipo, importe_centavos, fecha) "
            "VALUES (?, ?, ?, ?)", (numero, tipo, importe_centavos, fecha))

    def listar_movimientos(self, numero):
        """Historial de una cuenta, del más reciente al más antiguo."""
        filas = self._consultar(
            "SELECT id, numero_cuenta, tipo, importe_centavos, fecha "
            "FROM movimientos WHERE numero_cuenta = ? ORDER BY id DESC", (numero,))
        return [Movimiento(*fila) for fila in filas]

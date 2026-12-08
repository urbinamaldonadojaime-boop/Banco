import sqlite3
import tempfile
import unittest
from pathlib import Path

from banco.datos import RepositorioBanco
from banco.modelos import (CuentaNoEncontrada, ErrorDeDatos, ImporteInvalido,
                           NombreInvalido, SaldoInsuficiente)
from banco.reglas import ServicioBancario, convertir_importe


class PruebasBanco(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.ruta = Path(carpeta.name) / "prueba.db"
        self._abrir()
        self.numero = self.servicio.abrir_cuenta("Ana López").numero

    def _abrir(self):
        self.repositorio = RepositorioBanco(self.ruta)
        self.addCleanup(self.repositorio.cerrar)
        self.servicio = ServicioBancario(self.repositorio)

    def estado(self):
        return (self.servicio.buscar_cuenta(self.numero).saldo_centavos,
                self.servicio.historial(self.numero))

    def test_cuenta_nueva_en_cero(self):
        self.assertEqual(self.estado(), (0, []))

    def test_nombres_invalidos(self):
        for nombre in ("", "   ", "Ana", "Ana L", "Ana 123", "- -"):
            with self.subTest(nombre=nombre), self.assertRaises(NombreInvalido):
                self.servicio.abrir_cuenta(nombre)
        self.assertEqual(len(self.servicio.listar_cuentas()), 1)

    def test_numero_repetido_se_regenera(self):
        numeros = iter([self.numero, "2222222222"])
        servicio = ServicioBancario(self.repositorio, generador=lambda: next(numeros))
        self.assertEqual(servicio.abrir_cuenta("Luis Pérez").numero, "2222222222")

    def test_importes(self):
        for texto, centavos in (("1", 100), ("0.01", 1), ("10.5", 1050), (" 3.25 ", 325)):
            self.assertEqual(convertir_importe(texto), centavos)
        malos = ("", "0", "0.00", "-5", "+5", "1.234", "1,50", "abc", "1e3",
                 "nan", ".5", "5.", "9" * 5000)
        for texto in malos:
            antes = self.estado()
            with self.subTest(texto=texto[:10]), self.assertRaises(ImporteInvalido):
                self.servicio.depositar(self.numero, texto)
            self.assertEqual(self.estado(), antes)

    def test_retiro_total_deja_cero_sin_error_de_redondeo(self):
        self.servicio.depositar(self.numero, "0.10")
        self.servicio.depositar(self.numero, "0.20")
        self.assertEqual(self.servicio.retirar(self.numero, "0.30").saldo_centavos, 0)

    def test_saldo_insuficiente_no_cambia_nada(self):
        self.servicio.depositar(self.numero, "100")
        antes = self.estado()
        with self.assertRaises(SaldoInsuficiente):
            self.servicio.retirar(self.numero, "100.01")
        self.assertEqual(self.estado(), antes)

    def test_cuenta_inexistente(self):
        for numero in ("0000000000", "", "' OR 1=1 --"):
            with self.assertRaises(CuentaNoEncontrada):
                self.servicio.depositar(numero, "10")

    def test_fallo_al_guardar_movimiento_revierte_el_saldo(self):
        self.servicio.depositar(self.numero, "50")
        antes = self.estado()
        with sqlite3.connect(self.ruta) as conexion:
            conexion.execute("CREATE TRIGGER fallo BEFORE INSERT ON movimientos "
                             "BEGIN SELECT RAISE(ABORT, 'fallo simulado'); END")
        conexion.close()
        with self.assertRaises(ErrorDeDatos):
            self.servicio.depositar(self.numero, "25")
        self.assertEqual(self.estado(), antes)

    def test_persiste_al_reiniciar(self):
        self.servicio.depositar(self.numero, "75.25")
        self.servicio.retirar(self.numero, "25")
        antes = self.estado()
        self.repositorio.cerrar()
        self._abrir()
        self.assertEqual(self.estado(), antes)
        self.assertEqual([m.tipo for m in antes[1]], ["RETIRO", "DEPOSITO"])
        self.assertTrue(all(m.numero_cuenta == self.numero and m.fecha for m in antes[1]))


if __name__ == "__main__":
    unittest.main()

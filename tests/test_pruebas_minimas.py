"""Pruebas mínimas del enunciado, en orden y sobre una base temporal.

Ejecutar para ver la tabla: python -m tests.test_pruebas_minimas
"""
import tempfile
import unittest
from pathlib import Path

from banco.datos import RepositorioBanco
from banco.modelos import ImporteInvalido, SaldoInsuficiente, formatear_dinero
from banco.reglas import ServicioBancario


class PruebasMinimas(unittest.TestCase):
    def test_escenario_del_enunciado(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "prueba.db"
            repositorio = RepositorioBanco(ruta)
            try:
                servicio = ServicioBancario(repositorio)
                numero = servicio.abrir_cuenta("Ana López Ramírez").numero

                def comprobar(paso, saldo, movimientos):
                    obtenido = servicio.buscar_cuenta(numero).saldo_centavos
                    cantidad = len(servicio.historial(numero))
                    print(f"{paso:<34} esperado {formatear_dinero(saldo):>9}, "
                          f"{movimientos} mov. | obtenido "
                          f"{formatear_dinero(obtenido):>9}, {cantidad} mov.")
                    self.assertEqual((obtenido, cantidad), (saldo, movimientos))

                comprobar("1. Abrir cuenta", 0, 0)
                servicio.depositar(numero, "1000.00")
                comprobar("2. Depositar 1000.00", 100000, 1)
                servicio.retirar(numero, "350.00")
                comprobar("3. Retirar 350.00", 65000, 2)
                antes = servicio.historial(numero)
                with self.assertRaises(SaldoInsuficiente):
                    servicio.retirar(numero, "700.00")
                comprobar("4. Retirar 700.00 (rechazado)", 65000, 2)
                with self.assertRaises(ImporteInvalido):
                    servicio.depositar(numero, "abc")
                comprobar("5. Depositar 'abc' (rechazado)", 65000, 2)
                self.assertEqual(servicio.historial(numero), antes)

                repositorio.cerrar()
                repositorio = RepositorioBanco(ruta)
                servicio = ServicioBancario(repositorio)
                comprobar("6. Cerrar y reabrir la base", 65000, 2)
                self.assertEqual(servicio.historial(numero), antes)
                servicio.retirar(numero, "650.00")
                comprobar("7. Retirar 650.00", 0, 3)
            finally:
                repositorio.cerrar()


if __name__ == "__main__":
    unittest.main(verbosity=2)

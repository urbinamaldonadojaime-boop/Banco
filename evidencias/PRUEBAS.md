# Evidencia de pruebas

## 1. Pruebas automáticas (reglas y base de datos, sin la ventana)
Ejecutadas el 2026-12-08 con Python 3.13.18 en Linux.

Escenario mínimo (`python -m tests.test_pruebas_minimas`):

```
test_escenario_del_enunciado (__main__.PruebasMinimas.test_escenario_del_enunciado) ... 1. Abrir cuenta                    esperado     $0.00, 0 mov. | obtenido     $0.00, 0 mov.
2. Depositar 1000.00               esperado $1,000.00, 1 mov. | obtenido $1,000.00, 1 mov.
3. Retirar 350.00                  esperado   $650.00, 2 mov. | obtenido   $650.00, 2 mov.
4. Retirar 700.00 (rechazado)      esperado   $650.00, 2 mov. | obtenido   $650.00, 2 mov.
5. Depositar 'abc' (rechazado)     esperado   $650.00, 2 mov. | obtenido   $650.00, 2 mov.
6. Cerrar y reabrir la base        esperado   $650.00, 2 mov. | obtenido   $650.00, 2 mov.
7. Retirar 650.00                  esperado     $0.00, 3 mov. | obtenido     $0.00, 3 mov.
ok

----------------------------------------------------------------------
Ran 1 test in 0.009s

OK
```

Todas las pruebas (`python -m unittest -v`):

```
test_cuenta_inexistente (tests.test_banco.PruebasBanco.test_cuenta_inexistente) ... ok
test_cuenta_nueva_en_cero (tests.test_banco.PruebasBanco.test_cuenta_nueva_en_cero) ... ok
test_fallo_al_guardar_movimiento_revierte_el_saldo (tests.test_banco.PruebasBanco.test_fallo_al_guardar_movimiento_revierte_el_saldo) ... ok
test_importes (tests.test_banco.PruebasBanco.test_importes) ... ok
test_nombres_invalidos (tests.test_banco.PruebasBanco.test_nombres_invalidos) ... ok
test_numero_repetido_se_regenera (tests.test_banco.PruebasBanco.test_numero_repetido_se_regenera) ... ok
test_persiste_al_reiniciar (tests.test_banco.PruebasBanco.test_persiste_al_reiniciar) ... ok
test_retiro_total_deja_cero_sin_error_de_redondeo (tests.test_banco.PruebasBanco.test_retiro_total_deja_cero_sin_error_de_redondeo) ... ok
test_saldo_insuficiente_no_cambia_nada (tests.test_banco.PruebasBanco.test_saldo_insuficiente_no_cambia_nada) ... ok
test_escenario_del_enunciado (tests.test_pruebas_minimas.PruebasMinimas.test_escenario_del_enunciado) ... 1. Abrir cuenta                    esperado     $0.00, 0 mov. | obtenido     $0.00, 0 mov.
2. Depositar 1000.00               esperado $1,000.00, 1 mov. | obtenido $1,000.00, 1 mov.
3. Retirar 350.00                  esperado   $650.00, 2 mov. | obtenido   $650.00, 2 mov.
4. Retirar 700.00 (rechazado)      esperado   $650.00, 2 mov. | obtenido   $650.00, 2 mov.
5. Depositar 'abc' (rechazado)     esperado   $650.00, 2 mov. | obtenido   $650.00, 2 mov.
6. Cerrar y reabrir la base        esperado   $650.00, 2 mov. | obtenido   $650.00, 2 mov.
7. Retirar 650.00                  esperado     $0.00, 3 mov. | obtenido     $0.00, 3 mov.
ok

----------------------------------------------------------------------
Ran 10 tests in 0.036s

OK
```

## 2. Pruebas manuales en la aplicación
Complete la columna "Obtenido" y guarde cada captura en esta carpeta con el nombre indicado.

| # | Acción | Esperado | Obtenido | Captura |
|---|---|---|---|---|
| 1 | Abrir cuenta | Saldo $0.00 | | 01.png |
| 2 | Depositar 1000.00 | Saldo $1,000.00 | | 02.png |
| 3 | Retirar 350.00 | Saldo $650.00 | | 03.png |
| 4 | Retirar 700.00 | Saldo insuficiente; saldo $650.00 y 2 movimientos | | 04.png |
| 5 | Depositar abc | Importe inválido; saldo $650.00 y 2 movimientos | | 05.png |
| 6 | Cerrar y abrir la aplicación | Saldo $650.00 y 2 movimientos | | 06.png |
| 7 | Retirar 650.00 | Saldo $0.00 y 3 movimientos | | 07.png |

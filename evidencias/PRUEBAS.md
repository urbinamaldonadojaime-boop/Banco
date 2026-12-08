# Evidencia de pruebas

## Pruebas manuales en la aplicación
Complete la columna "Obtenido" y guarde cada captura en esta carpeta con el nombre indicado.

| # | Acción | Esperado | Obtenido | Captura |
|---|---|---|---|---|
| 1 | Abrir cuenta | Saldo $0.00 |Saldo $0.00, historial vacío | 01.png |
| 2 | Depositar 1000.00 | Saldo $1,000.00 |Saldo $1,000.00, 1 movimiento | 02.png |
| 3 | Retirar 350.00 | Saldo $650.00 |Saldo $650.00, 2 movimientos | 03.png |
| 4 | Retirar 700.00 | Saldo insuficiente; saldo $650.00 y 2 movimientos |Mensaje "Saldo insuficiente"; saldo $650.00, 2 movimientos | 04.png |
| 5 | Depositar abc | Importe inválido; saldo $650.00 y 2 movimientos |Mensaje "Importe inválido"; saldo $650.00, 2 movimientos | 05.png |
| 6 | Cerrar y abrir la aplicación | Saldo $650.00 y 2 movimientos |Saldo $650.00 y 2 movimientos tras reiniciar | 06.png |
| 7 | Retirar 650.00 | Saldo $0.00 y 3 movimientos |Saldo $0.00, 3 movimientos | 07.png |

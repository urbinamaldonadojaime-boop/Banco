# Cómo colaboran las clases

```mermaid
flowchart LR
    V[VentanaBanco<br/>interfaz] --> S[ServicioBancario<br/>reglas]
    S --> R[RepositorioBanco<br/>datos]
    R --> B[(SQLite)]
    S -. devuelve .-> M[Cuenta / Movimiento]
```

| Clase | Responsabilidad |
|---|---|
| `VentanaBanco` | Lee los formularios, llama al servicio y muestra resultados |
| `ServicioBancario` | Valida y ejecuta las operaciones |
| `RepositorioBanco` | Consultas SQL parametrizadas y transacciones |
| `Cuenta`, `Movimiento` | Datos inmutables que viajan entre capas |
| `ErrorBancario` y subclases | Errores con mensajes para el usuario |

## Ejemplo: un retiro
1. `VentanaBanco.retirar` toma el importe escrito.
2. `ServicioBancario.retirar` lo convierte a centavos y lo valida.
3. `_registrar` abre `RepositorioBanco.transaccion` y comprueba el saldo.
4. Se actualiza el saldo y se inserta el movimiento; ambos se confirman juntos.
5. Si algo falla, se revierte todo y la ventana muestra el mensaje.

## Base de datos
- `cuentas(numero, titular, saldo_centavos, fecha_apertura)`
- `movimientos(id, numero_cuenta, tipo, importe_centavos, fecha)`

El dinero se guarda en centavos enteros para evitar errores de redondeo.

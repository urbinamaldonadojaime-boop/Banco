# Sistema bancario de escritorio

Aplicación en Python con Tkinter y SQLite para abrir cuentas, depositar,
retirar y consultar saldo e historial. **Todos los datos son ficticios.**

- [Instalación y ejecución desde cero](docs/INSTALACION.md)
- [Manual de usuario](docs/MANUAL_DE_USUARIO.md)
- [Arquitectura y colaboración entre clases](docs/ARQUITECTURA.md)
- [Evidencia de pruebas](evidencias/PRUEBAS.md)

| Archivo | Contenido |
|---|---|
| `main.py` | Punto de entrada |
| `Interfaz.ui` | Diseño de la ventana (Pygubu Designer) |
| `banco/` | Interfaz, reglas, acceso a datos y modelos |
| `inicializar_bd.py` | Crea la base de datos y sus tablas |
| `datos_demo.py` | Clientes ficticios opcionales |
| `tests/` | Pruebas automáticas |

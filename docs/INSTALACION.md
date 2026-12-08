# Instalación y ejecución desde cero (Windows)

1. Instale Python 3.10 o superior desde python.org o Microsoft Store.
2. En la página del repositorio: **Code → Download ZIP** y extraiga el archivo.
3. Abra una terminal en la carpeta que contiene `main.py`.
4. Instale la dependencia: `python -m pip install -r requirements.txt`
5. Cree la base de datos: `python inicializar_bd.py`
6. (Opcional) Cargue clientes ficticios: `python datos_demo.py`
7. Ejecute la aplicación: `python main.py`
8. Ejecute las pruebas: `python -m unittest -v`

En Mac o Linux use `python3`. En Linux, si falta Tkinter: `sudo apt install python3-tk`.

Tkinter y SQLite vienen con Python; solo se instala `pygubu`.
La base se guarda en `banco.db`. Para empezar de cero, cierre la aplicación y borre ese archivo.
Para editar el diseño: `python -m pip install pygubu-designer` y `python -m pygubudesigner`.

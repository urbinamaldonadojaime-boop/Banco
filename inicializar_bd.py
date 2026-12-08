"""Crea la base de datos vacía (banco.db): python inicializar_bd.py

El esquema de las tablas está en banco/datos.py. Si la base ya existe,
no se borra ni se modifica su contenido.
"""
from banco.datos import RUTA_BD, RepositorioBanco

if __name__ == "__main__":
    RepositorioBanco(RUTA_BD).cerrar()
    print(f"Base de datos lista: {RUTA_BD}")

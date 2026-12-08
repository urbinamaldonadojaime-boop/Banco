"""Punto de entrada: python main.py"""
import tkinter as tk
from tkinter import messagebox

from banco.datos import RUTA_BD, RepositorioBanco
from banco.interfaz import VentanaBanco
from banco.modelos import ErrorBancario
from banco.reglas import ServicioBancario


def main():
    raiz = tk.Tk()
    try:
        repositorio = RepositorioBanco(RUTA_BD)
        VentanaBanco(raiz, ServicioBancario(repositorio))
    except ErrorBancario as error:
        raiz.withdraw()
        messagebox.showerror("No se pudo iniciar", str(error))
        raiz.destroy()
        return
    try:
        raiz.mainloop()
    finally:
        repositorio.cerrar()


if __name__ == "__main__":
    main()

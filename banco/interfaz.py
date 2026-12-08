"""Interfaz gráfica. Solo usa ServicioBancario; no contiene reglas ni SQL."""
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

import pygubu

from .modelos import DEPOSITO, ErrorBancario, formatear_dinero

RUTA_DISENO = Path(__file__).resolve().parent.parent / "Interfaz.ui"
COLOR_FONDO = "#d6eaf8"


class VentanaBanco:
    """Carga el diseño de Interfaz.ui (editable con Pygubu Designer)."""

    def __init__(self, raiz, servicio):
        """Carga el diseño, conecta botones y muestra las cuentas."""
        self.servicio = servicio
        self.numero_actual = None

        raiz.title("Banco Demo - datos ficticios")
        raiz.minsize(900, 650)
        raiz.configure(background=COLOR_FONDO)
        raiz.report_callback_exception = self._error_inesperado

        estilo = ttk.Style(raiz)
        estilo.configure("TFrame", background=COLOR_FONDO)
        estilo.configure("TLabel", background=COLOR_FONDO)

        constructor = pygubu.Builder()
        constructor.add_from_file(RUTA_DISENO)
        marco = constructor.get_object("ventana_principal", raiz)
        constructor.connect_callbacks(self)

        # Las columnas de la derecha y la fila de las tablas crecen con la ventana.
        marco.columnconfigure(2, weight=1)
        marco.rowconfigure(10, weight=1)

        for nombre in ("entrada_titular", "entrada_busqueda", "entrada_importe",
                       "tabla_cuentas", "tabla_historial"):
            setattr(self, nombre, constructor.get_object(nombre))

        self.texto_cuenta = tk.StringVar(value="Seleccione una cuenta")
        self.texto_saldo = tk.StringVar(value="--")
        self.texto_estado = tk.StringVar(value="Listo")
        for etiqueta, variable in (("etiqueta_cuenta", self.texto_cuenta),
                                   ("etiqueta_saldo", self.texto_saldo),
                                   ("etiqueta_estado", self.texto_estado)):
            constructor.get_object(etiqueta).configure(textvariable=variable)

        self._configurar_tabla(self.tabla_cuentas, (
            ("numero", "Número", 100), ("titular", "Titular", 170)))
        self._configurar_tabla(self.tabla_historial, (
            ("fecha", "Fecha", 140), ("cuenta", "Cuenta", 100),
            ("tipo", "Operación", 90), ("importe", "Importe", 110)))

        self.entrada_titular.bind("<Return>", lambda _: self.abrir_cuenta())
        self.entrada_busqueda.bind("<Return>", lambda _: self.buscar_cuenta())
        self.tabla_cuentas.bind("<<TreeviewSelect>>", self._al_seleccionar)
        self._cargar_cuentas()

    def _configurar_tabla(self, tabla, columnas):
        """Define columnas y barra de desplazamiento."""
        tabla.configure(columns=[c[0] for c in columnas], show="headings")
        for clave, titulo, ancho in columnas:
            tabla.heading(clave, text=titulo)
            tabla.column(clave, width=ancho)
        barra = ttk.Scrollbar(tabla, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        barra.place(relx=1, rely=0, relheight=1, anchor="ne")

    # ----- acciones -----
    def abrir_cuenta(self):
        """Botón Abrir cuenta."""
        try:
            cuenta = self.servicio.abrir_cuenta(self.entrada_titular.get())
            self.entrada_titular.delete(0, "end")
            self._cargar_cuentas()
            self._mostrar_cuenta(cuenta.numero)
        except ErrorBancario as error:
            messagebox.showerror("No se pudo abrir la cuenta", str(error))
            return
        messagebox.showinfo("Cuenta creada", f"Número de cuenta: {cuenta.numero}")

    def buscar_cuenta(self):
        """Botón Buscar."""
        try:
            cuenta = self.servicio.buscar_cuenta(self.entrada_busqueda.get())
            self._mostrar_cuenta(cuenta.numero)
        except ErrorBancario as error:
            # Se quita la selección para no operar sobre otra cuenta por error.
            self._limpiar_seleccion()
            messagebox.showerror("Búsqueda", str(error))

    def consultar_saldo(self):
        """Botón Consultar saldo."""
        if not self._hay_cuenta():
            return
        try:
            self._mostrar_cuenta(self.numero_actual)
            self.texto_estado.set("Saldo actualizado.")
        except ErrorBancario as error:
            messagebox.showerror("Consulta de saldo", str(error))

    def depositar(self):
        """Botón Depositar."""
        self._operar(self.servicio.depositar, "Depósito")

    def retirar(self):
        """Botón Retirar."""
        self._operar(self.servicio.retirar, "Retiro")

    def _operar(self, operacion, nombre):
        """Ejecuta un depósito o retiro y muestra el resultado."""
        if not self._hay_cuenta():
            return
        try:
            cuenta = operacion(self.numero_actual, self.entrada_importe.get())
            self.entrada_importe.delete(0, "end")
            self._mostrar_cuenta(cuenta.numero)
            self.texto_estado.set(f"{nombre} realizado correctamente.")
        except ErrorBancario as error:
            self.texto_estado.set("Operación no completada.")
            messagebox.showerror(f"{nombre} no completado", str(error))

    # ----- actualización de pantalla -----
    def _hay_cuenta(self):
        """Avisa si no hay cuenta seleccionada."""
        if self.numero_actual is None:
            messagebox.showwarning("Sin cuenta", "Primero seleccione o busque una cuenta.")
            return False
        return True

    def _cargar_cuentas(self):
        """Rellena la lista de cuentas."""
        self.tabla_cuentas.delete(*self.tabla_cuentas.get_children())
        for cuenta in self.servicio.listar_cuentas():
            self.tabla_cuentas.insert("", "end", iid=cuenta.numero,
                                      values=(cuenta.numero, cuenta.titular))

    def _al_seleccionar(self, _evento):
        """Muestra la cuenta elegida en la lista."""
        seleccion = self.tabla_cuentas.selection()
        if seleccion and seleccion[0] != self.numero_actual:
            try:
                self._mostrar_cuenta(seleccion[0])
            except ErrorBancario as error:
                messagebox.showerror("Cuenta", str(error))

    def _mostrar_cuenta(self, numero):
        """Actualiza titular, saldo e historial."""
        cuenta = self.servicio.buscar_cuenta(numero)
        movimientos = self.servicio.historial(numero)
        if numero != self.numero_actual:
            self.entrada_importe.delete(0, "end")
            self.texto_estado.set("")
        self.numero_actual = numero
        self.texto_cuenta.set(f"{cuenta.titular}\nCuenta {cuenta.numero}")
        self.texto_saldo.set(formatear_dinero(cuenta.saldo_centavos))
        if self.tabla_cuentas.selection() != (numero,):
            self.tabla_cuentas.selection_set(numero)
            self.tabla_cuentas.see(numero)
        self.tabla_historial.delete(*self.tabla_historial.get_children())
        for movimiento in movimientos:
            self.tabla_historial.insert("", "end", values=(
                movimiento.fecha, movimiento.numero_cuenta,
                "Depósito" if movimiento.tipo == DEPOSITO else "Retiro",
                formatear_dinero(movimiento.importe_centavos)))

    def _limpiar_seleccion(self):
        """Deja la pantalla sin cuenta activa."""
        self.numero_actual = None
        self.tabla_cuentas.selection_remove(*self.tabla_cuentas.selection())
        self.texto_cuenta.set("Seleccione una cuenta")
        self.texto_saldo.set("--")
        self.texto_estado.set("")
        self.entrada_importe.delete(0, "end")
        self.tabla_historial.delete(*self.tabla_historial.get_children())

    def _error_inesperado(self, _tipo, error, _traza):
        """Muestra errores no previstos."""
        messagebox.showerror("Error inesperado", str(error))

import tkinter as tk
from tkinter import messagebox, ttk
from database import DatabaseManager
from bank_service import ServicioBancario
from models import formatear_mxn


class SistemaBancarioApp:
    def __init__(self, root: tk.Tk, servicio: ServicioBancario) -> None:
        self.root = root
        self.servicio = servicio
        self.cuenta_activa: str | None = None

        self.root.title("Sistema bancario")
        self.root.geometry("820x560")
        self.root.minsize(760, 520)

        self._construir_ui()

    def _construir_ui(self) -> None:
        contenedor = ttk.Frame(self.root, padding=16)
        contenedor.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            contenedor,
            text="Operaciones bancarias",
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor=tk.W, pady=(0, 12))

        fila_superior = ttk.Frame(contenedor)
        fila_superior.pack(fill=tk.X, pady=(0, 12))
        fila_superior.columnconfigure(0, weight=1)
        fila_superior.columnconfigure(1, weight=1)

        marco_abrir = ttk.LabelFrame(fila_superior, text="Abrir cuenta", padding=12)
        marco_abrir.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        ttk.Label(marco_abrir, text="Nombre del titular").pack(anchor=tk.W)
        self.entry_titular = ttk.Entry(marco_abrir)
        self.entry_titular.pack(fill=tk.X, pady=(4, 10))
        ttk.Button(marco_abrir, text="Crear cuenta", command=self._on_crear_cuenta).pack(anchor=tk.W)

        marco_consultar = ttk.LabelFrame(fila_superior, text="Consultar cuenta", padding=12)
        marco_consultar.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        ttk.Label(marco_consultar, text="Número de cuenta").pack(anchor=tk.W)
        fila_busqueda = ttk.Frame(marco_consultar)
        fila_busqueda.pack(fill=tk.X, pady=(4, 8))

        self.entry_buscar_cuenta = ttk.Entry(fila_busqueda)
        self.entry_buscar_cuenta.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        ttk.Button(fila_busqueda, text="Buscar", command=self._on_buscar_cuenta).pack(side=tk.RIGHT)

        self.lbl_titular = ttk.Label(marco_consultar, text="Titular: -", font=("Segoe UI", 10, "bold"))
        self.lbl_titular.pack(anchor=tk.W)

        marco_operaciones = ttk.LabelFrame(contenedor, text="", padding=12)
        marco_operaciones.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(marco_operaciones, text="Saldo disponible").grid(row=0, column=0, sticky=tk.W)
        self.lbl_saldo = ttk.Label(marco_operaciones, text="$0.00", font=("Segoe UI", 16, "bold"))
        self.lbl_saldo.grid(row=1, column=0, sticky=tk.W, padx=(0, 28))

        ttk.Label(marco_operaciones, text="Importe (MXN)").grid(row=0, column=1, sticky=tk.W)
        self.entry_importe = ttk.Entry(marco_operaciones, width=22)
        self.entry_importe.grid(row=1, column=1, sticky=tk.W, padx=(0, 8))

        ttk.Button(marco_operaciones, text="Depositar", command=self._on_depositar).grid(row=1, column=2, padx=(0, 6))
        ttk.Button(marco_operaciones, text="Retirar", command=self._on_retirar).grid(row=1, column=3)

        marco_historial = ttk.LabelFrame(contenedor, text="Historial de movimientos", padding=12)
        marco_historial.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        columnas = ("fecha", "operacion", "importe", "saldo")
        self.tabla_movimientos = ttk.Treeview(marco_historial, columns=columnas, show="headings", height=8)
        self.tabla_movimientos.heading("fecha", text="Fecha y hora")
        self.tabla_movimientos.heading("operacion", text="Operación")
        self.tabla_movimientos.heading("importe", text="Importe (MXN)")
        self.tabla_movimientos.heading("saldo", text="Saldo (MXN)")

        self.tabla_movimientos.column("fecha", width=160, anchor=tk.W)
        self.tabla_movimientos.column("operacion", width=130, anchor=tk.W)
        self.tabla_movimientos.column("importe", width=140, anchor=tk.E)
        self.tabla_movimientos.column("saldo", width=140, anchor=tk.E)

        scrollbar = ttk.Scrollbar(marco_historial, orient=tk.VERTICAL, command=self.tabla_movimientos.yview)
        self.tabla_movimientos.configure(yscrollcommand=scrollbar.set)
        self.tabla_movimientos.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.lbl_estado = ttk.Label(contenedor, text="Última operación: ninguna registrada aún.")
        self.lbl_estado.pack(anchor=tk.W)

    def _refrescar_vista_cuenta(self, numero_cuenta: str) -> None:
        cuenta = self.servicio.buscar_cuenta(numero_cuenta)
        historial = self.servicio.obtener_historial(numero_cuenta)

        self.cuenta_activa = cuenta.numero_cuenta
        self.entry_buscar_cuenta.delete(0, tk.END)
        self.entry_buscar_cuenta.insert(0, cuenta.numero_cuenta)
        self.lbl_titular.config(text=f"Titular: {cuenta.titular}")
        self.lbl_saldo.config(text=formatear_mxn(cuenta.saldo_centavos))

        for item in self.tabla_movimientos.get_children():
            self.tabla_movimientos.delete(item)

        for mov in historial:
            self.tabla_movimientos.insert(
                "",
                tk.END,
                values=(
                    mov.fecha_hora,
                    mov.tipo_operacion,
                    formatear_mxn(mov.importe_centavos),
                    formatear_mxn(mov.saldo_resultante_centavos),
                ),
            )

    def _mostrar_error(self, mensaje: str) -> None:
        self.lbl_estado.config(text=f"Última operación: rechazada — {mensaje}")
        messagebox.showwarning("Operación no válida", mensaje)

    def _on_crear_cuenta(self) -> None:
        try:
            cuenta = self.servicio.abrir_cuenta(self.entry_titular.get())
            self.entry_titular.delete(0, tk.END)
            self._refrescar_vista_cuenta(cuenta.numero_cuenta)
            msg = f"cuenta {cuenta.numero_cuenta} creada para {cuenta.titular} con saldo $0.00."
            self.lbl_estado.config(text=f"Última operación: {msg}")
            messagebox.showinfo("Cuenta creada", f"Número de cuenta asignado: {cuenta.numero_cuenta}")
        except Exception as exc:
            self._mostrar_error(str(exc))

    def _on_buscar_cuenta(self) -> None:
        try:
            self._refrescar_vista_cuenta(self.entry_buscar_cuenta.get())
            self.lbl_estado.config(text=f"Última operación: consulta de cuenta {self.cuenta_activa}.")
        except Exception as exc:
            self._mostrar_error(str(exc))

    def _on_depositar(self) -> None:
        if not self.cuenta_activa:
            self._mostrar_error("Primero busca o crea una cuenta.")
            return
        try:
            self.servicio.depositar(self.cuenta_activa, self.entry_importe.get())
            self.entry_importe.delete(0, tk.END)
            self._refrescar_vista_cuenta(self.cuenta_activa)
            self.lbl_estado.config(text="Última operación: depósito registrado correctamente.")
        except Exception as exc:
            self._mostrar_error(str(exc))

    def _on_retirar(self) -> None:
        if not self.cuenta_activa:
            self._mostrar_error("Primero busca o crea una cuenta.")
            return
        try:
            self.servicio.retirar(self.cuenta_activa, self.entry_importe.get())
            self.entry_importe.delete(0, tk.END)
            self._refrescar_vista_cuenta(self.cuenta_activa)
            self.lbl_estado.config(text="Última operación: retiro registrado correctamente.")
        except Exception as exc:
            self._mostrar_error(str(exc))


def main() -> None:
    db = DatabaseManager("banco.db")
    servicio = ServicioBancario(db)
    root = tk.Tk()
    app = SistemaBancarioApp(root, servicio)
    root.mainloop()


if __name__ == "__main__":
    main()
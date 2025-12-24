import os
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

DB_NAME = "estudiantes.db"


class EstudianteApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gestión de Estudiantes - CRUD")
        self.geometry("900x520")
        self.resizable(True, True)

        # Estado
        self.selected_id = None

        # Inicializar
        self._init_db()
        self._build_ui()
        self._load_estudiantes()

    # =========================
    # Base de datos (SQLite)
    # =========================
    def _get_conn(self):
        return sqlite3.connect(DB_NAME)

    def _init_db(self):
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS estudiantes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    apellido TEXT NOT NULL,
                    edad INTEGER,
                    email TEXT
                );
                """
            )
            # Check if 'email' column exists and add it if not (for schema evolution)
            cur.execute("PRAGMA table_info(estudiantes)")
            columns = [col[1] for col in cur.fetchall()]
            if 'email' not in columns:
                cur.execute("ALTER TABLE estudiantes ADD COLUMN email TEXT")
            conn.commit()

    # =========================
    # Interfaz (Tkinter)
    # =========================
    def _build_ui(self):
        # Contenedor principal
        container = ttk.Frame(self, padding=10)
        container.pack(fill=tk.BOTH, expand=True)

        # Frame del formulario
        form_frame = ttk.LabelFrame(container, text="Formulario", padding=10)
        form_frame.pack(fill=tk.X, expand=False)

        # Campos
        ttk.Label(form_frame, text="Nombre:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.entry_nombre = ttk.Entry(form_frame)
        self.entry_nombre.grid(row=0, column=1, sticky=tk.EW, padx=5, pady=5)

        ttk.Label(form_frame, text="Apellido:").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        self.entry_apellido = ttk.Entry(form_frame)
        self.entry_apellido.grid(row=0, column=3, sticky=tk.EW, padx=5, pady=5)

        ttk.Label(form_frame, text="Edad:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.entry_edad = ttk.Entry(form_frame)
        self.entry_edad.grid(row=1, column=1, sticky=tk.EW, padx=5, pady=5)

        ttk.Label(form_frame, text="Email:").grid(row=1, column=2, sticky=tk.W, padx=5, pady=5)
        self.entry_email = ttk.Entry(form_frame)
        self.entry_email.grid(row=1, column=3, sticky=tk.EW, padx=5, pady=5)

        for i in range(4):
            form_frame.columnconfigure(i, weight=1)

        # Botones de acción
        btns_frame = ttk.Frame(container)
        btns_frame.pack(fill=tk.X, pady=(10, 5))

        self.btn_agregar = ttk.Button(btns_frame, text="Agregar", command=self._agregar)
        self.btn_agregar.pack(side=tk.LEFT, padx=5)

        self.btn_actualizar = ttk.Button(btns_frame, text="Actualizar", command=self._actualizar)
        self.btn_actualizar.pack(side=tk.LEFT, padx=5)

        self.btn_eliminar = ttk.Button(btns_frame, text="Eliminar", command=self._eliminar)
        self.btn_eliminar.pack(side=tk.LEFT, padx=5)

        self.btn_limpiar = ttk.Button(btns_frame, text="Limpiar", command=self._limpiar_formulario)
        self.btn_limpiar.pack(side=tk.LEFT, padx=5)

        # Treeview (tabla)
        tabla_frame = ttk.LabelFrame(container, text="Estudiantes", padding=10)
        tabla_frame.pack(fill=tk.BOTH, expand=True)

        columnas = ("id", "nombre", "apellido", "edad", "email")
        self.tree = ttk.Treeview(tabla_frame, columns=columnas, show="headings", height=10)

        self.tree.heading("id", text="ID")
        self.tree.heading("nombre", text="Nombre")
        self.tree.heading("apellido", text="Apellido")
        self.tree.heading("edad", text="Edad")
        self.tree.heading("email", text="Email")

        self.tree.column("id", width=60, anchor=tk.CENTER)
        self.tree.column("nombre", width=180)
        self.tree.column("apellido", width=180)
        self.tree.column("edad", width=60, anchor=tk.CENTER)
        self.tree.column("email", width=220)

        vsb = ttk.Scrollbar(tabla_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tabla_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscroll=vsb.set, xscroll=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        tabla_frame.rowconfigure(0, weight=1)
        tabla_frame.columnconfigure(0, weight=1)

        # Eventos
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

    # =========================
    # Lógica de UI / Acciones
    # =========================
    def _validar_formulario(self):
        nombre = self.entry_nombre.get().strip()
        apellido = self.entry_apellido.get().strip()
        edad_txt = self.entry_edad.get().strip()
        email = self.entry_email.get().strip()

        if not nombre:
            messagebox.showwarning("Validación", "El nombre es obligatorio.")
            return None
        if not apellido:
            messagebox.showwarning("Validación", "El apellido es obligatorio.")
            return None

        edad = None
        if edad_txt:
            if not edad_txt.isdigit():
                messagebox.showwarning("Validación", "La edad debe ser un número entero.")
                return None
            edad = int(edad_txt)
            if edad < 0:
                messagebox.showwarning("Validación", "La edad no puede ser negativa.")
                return None

        # Validación simple de email (opcional)
        if email and ("@" not in email or "." not in email):
            messagebox.showwarning("Validación", "El email no parece válido.")
            return None

        return {
            "nombre": nombre,
            "apellido": apellido,
            "edad": edad,
            "email": email if email else None,
        }

    def _agregar(self):
        datos = self._validar_formulario()
        if not datos:
            return
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO estudiantes (nombre, apellido, edad, email) VALUES (?, ?, ?, ?)",
                (datos["nombre"], datos["apellido"], datos["edad"], datos["email"]),
            )
            conn.commit()
        self._load_estudiantes()
        self._limpiar_formulario()
        messagebox.showinfo("Éxito", "Estudiante agregado correctamente.")

    def _actualizar(self):
        if self.selected_id is None:
            messagebox.showwarning("Atención", "Seleccione un registro para actualizar.")
            return
        datos = self._validar_formulario()
        if not datos:
            return
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "UPDATE estudiantes SET nombre=?, apellido=?, edad=?, email=? WHERE id=?",
                (datos["nombre"], datos["apellido"], datos["edad"], datos["email"], self.selected_id),
            )
            conn.commit()
        self._load_estudiantes()
        messagebox.showinfo("Éxito", "Estudiante actualizado correctamente.")

    def _eliminar(self):
        if self.selected_id is None:
            messagebox.showwarning("Atención", "Seleccione un registro para eliminar.")
            return
        if not messagebox.askyesno("Confirmar", "¿Está seguro de eliminar el registro seleccionado?"):
            return
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM estudiantes WHERE id=?", (self.selected_id,))
            conn.commit()
        self._load_estudiantes()
        self._limpiar_formulario()
        messagebox.showinfo("Éxito", "Estudiante eliminado correctamente.")

    def _limpiar_formulario(self):
        self.entry_nombre.delete(0, tk.END)
        self.entry_apellido.delete(0, tk.END)
        self.entry_edad.delete(0, tk.END)
        self.entry_email.delete(0, tk.END)
        self.selected_id = None
        # Quitar selección en la tabla
        for item in self.tree.selection():
            self.tree.selection_remove(item)

    def _on_tree_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        item_id = sel[0]
        valores = self.tree.item(item_id, "values")
        # values: (id, nombre, apellido, edad, email)
        self.selected_id = int(valores[0])
        self.entry_nombre.delete(0, tk.END)
        self.entry_nombre.insert(0, valores[1])
        self.entry_apellido.delete(0, tk.END)
        self.entry_apellido.insert(0, valores[2])
        self.entry_edad.delete(0, tk.END)
        self.entry_edad.insert(0, valores[3] if valores[3] is not None else "")
        self.entry_email.delete(0, tk.END)
        self.entry_email.insert(0, valores[4] if valores[4] is not None else "")

    def _load_estudiantes(self):
        # Limpiar la tabla
        for item in self.tree.get_children():
            self.tree.delete(item)
        # Cargar desde DB
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, nombre, apellido, COALESCE(edad, ''), COALESCE(email, '') FROM estudiantes ORDER BY id DESC")
            filas = cur.fetchall()
        for fila in filas:
            self.tree.insert("", tk.END, values=fila)


if __name__ == "__main__":
    # Crear DB en el mismo directorio del script si no existe
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), DB_NAME)
    if not os.path.exists(db_path):
        # Tocar el archivo para asegurar ubicación
        open(db_path, "a").close()
    app = EstudianteApp()
    app.mainloop()

import sqlite3
from tkinter import *
from tkinter import ttk, messagebox

# Conexión a la base de datos con recuperación si el archivo no es un SQLite válido
import os
import time

DB_PATH = "estudiantes.db"

def open_database(path: str) -> sqlite3.Connection:
    if os.path.exists(path):
        try:
            conn = sqlite3.connect(path)
            # Verificación ligera para asegurar que el archivo es una base de datos SQLite válida
            conn.execute("PRAGMA schema_version;")
            return conn
        except sqlite3.DatabaseError:
            # Cerrar la conexión abierta antes de manipular el archivo
            try:
                conn.close()
            except Exception:
                pass
            # Respaldar el archivo inválido y crear una nueva base de datos
            backup = f"{path}.invalid.{int(time.time())}"
            try:
                os.replace(path, backup)
                print(f"Archivo de base de datos inválido detectado. Se movió a: {backup}")
            except OSError:
                # Si no se puede renombrar, intentar eliminarlo para recrearlo
                os.remove(path)
                print("Archivo de base de datos inválido eliminado para recrearlo.")
            conn = sqlite3.connect(path)
            return conn
    # Si no existe, se crea una nueva base de datos
    return sqlite3.connect(path)

conn = open_database(DB_PATH)
cursor = conn.cursor()

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS estudiantes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        apellido TEXT NOT NULL,
        edad INTEGER NOT NULL
    )
    """
)
conn.commit()


# Funciones CRUD
def agregar():
    if entry_nombre.get() == "" or entry_apellido.get() == "" or entry_edad.get() == "":
        messagebox.showwarning("Advertencia", "Complete todos los campos")
        return

    cursor.execute("INSERT INTO estudiantes(nombre,apellido,edad) VALUES (?,?,?)",
                   (entry_nombre.get(), entry_apellido.get(), entry_edad.get()))
    conn.commit()
    listar()
    limpiar()


def listar():
    for fila in tree.get_children():
        tree.delete(fila)
    cursor.execute("SELECT * FROM estudiantes")
    for row in cursor.fetchall():
        tree.insert("", END, values=row)


def actualizar():
    if entry_id.get() == "":
        messagebox.showwarning("Advertencia", "Seleccione un registro")
        return

    cursor.execute("UPDATE estudiantes SET nombre=?, apellido=?, edad=? WHERE id=?",
                   (entry_nombre.get(), entry_apellido.get(), entry_edad.get(), entry_id.get()))
    conn.commit()
    listar()
    limpiar()


def eliminar():
    if entry_id.get() == "":
        messagebox.showwarning("Advertencia", "Seleccione un registro")
        return

    cursor.execute("DELETE FROM estudiantes WHERE id=?", (entry_id.get(),))
    conn.commit()
    listar()
    limpiar()


def seleccionar(event):
    item = tree.focus()
    datos = tree.item(item)
    fila = datos["values"]
    if len(fila) > 0:
        entry_id.delete(0, END)
        entry_nombre.delete(0, END)
        entry_apellido.delete(0, END)
        entry_edad.delete(0, END)

        entry_id.insert(0, fila[0])
        entry_nombre.insert(0, fila[1])
        entry_apellido.insert(0, fila[2])
        entry_edad.insert(0, fila[3])


def limpiar():
    entry_id.delete(0, END)
    entry_nombre.delete(0, END)
    entry_apellido.delete(0, END)
    entry_edad.delete(0, END)


# Ventana principal
root = Tk()
root.title("Sistema de Gestión de Estudiantes")
root.geometry("600x450")

# Campos
Label(root, text="ID").place(x=20, y=20)
entry_id = Entry(root)
entry_id.place(x=100, y=20)

Label(root, text="Nombre").place(x=20, y=60)
entry_nombre = Entry(root)
entry_nombre.place(x=100, y=60)

Label(root, text="Apellido").place(x=20, y=100)
entry_apellido = Entry(root)
entry_apellido.place(x=100, y=100)

Label(root, text="Edad").place(x=20, y=140)
entry_edad = Entry(root)
entry_edad.place(x=100, y=140)

# Botones
Button(root, text="Agregar", command=agregar).place(x=300, y=40)
Button(root, text="Actualizar", command=actualizar).place(x=300, y=80)
Button(root, text="Eliminar", command=eliminar).place(x=300, y=120)
Button(root, text="Limpiar", command=limpiar).place(x=300, y=160)

# Tabla
tree = ttk.Treeview(root, columns=("ID", "Nombre", "Apellido", "Edad"), show="headings")
tree.heading("ID", text="ID")
tree.heading("Nombre", text="Nombre")
tree.heading("Apellido", text="Apellido")
tree.heading("Edad", text="Edad")
tree.place(x=20, y=200, width=550, height=230)
tree.bind("<ButtonRelease-1>", seleccionar)

listar()

root.mainloop()

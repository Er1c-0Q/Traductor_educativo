import sqlite3
import os

class DatabaseManager:
    def __init__(self, db_name="usuarios.db"):
        self.db_name = db_name
        self.crear_base()

    def crear_base(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()

    def usuario_existe(self, usuario):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM usuarios WHERE usuario = ?", (usuario,))
        existe = cursor.fetchone() is not None
        conn.close()
        return existe

    def registrar_usuario(self, usuario, password):
        if self.usuario_existe(usuario):
            return False
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO usuarios (usuario, password) VALUES (?, ?)", (usuario, password))
        conn.commit()
        conn.close()
        return True

    def validar_usuario(self, usuario, password):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM usuarios WHERE usuario = ? AND password = ?", (usuario, password))
        valido = cursor.fetchone() is not None
        conn.close()
        return valido

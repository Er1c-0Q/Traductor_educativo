from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from auth.database import DatabaseManager

class RegisterWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Registro de Usuario")
        self.resize(300, 250)
        self.db = DatabaseManager()

        layout = QVBoxLayout()

        self.lbl_user = QLabel("Usuario:")
        self.txt_user = QLineEdit()
        
        self.lbl_pass = QLabel("Contraseña:")
        self.txt_pass = QLineEdit()
        self.txt_pass.setEchoMode(QLineEdit.Password)

        self.lbl_confirm = QLabel("Confirmar Contraseña:")
        self.txt_confirm = QLineEdit()
        self.txt_confirm.setEchoMode(QLineEdit.Password)

        self.btn_register = QPushButton("Registrarse")
        self.btn_register.clicked.connect(self.register)

        layout.addWidget(self.lbl_user)
        layout.addWidget(self.txt_user)
        layout.addWidget(self.lbl_pass)
        layout.addWidget(self.txt_pass)
        layout.addWidget(self.lbl_confirm)
        layout.addWidget(self.txt_confirm)
        layout.addWidget(self.btn_register)

        self.setLayout(layout)

    def register(self):
        user = self.txt_user.text().strip()
        password = self.txt_pass.text()
        confirm = self.txt_confirm.text()

        if not user or not password:
            QMessageBox.warning(self, "Error", "Todos los campos son obligatorios.")
            return

        if password != confirm:
            QMessageBox.warning(self, "Error", "Las contraseñas no coinciden.")
            return

        if self.db.usuario_existe(user):
            QMessageBox.warning(self, "Error", "El usuario ya existe.")
            return

        if self.db.registrar_usuario(user, password):
            QMessageBox.information(self, "Éxito", "Usuario registrado correctamente.")
            self.close()
        else:
            QMessageBox.warning(self, "Error", "No se pudo registrar el usuario.")

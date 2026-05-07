from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from auth.database import DatabaseManager
from auth.register_window import RegisterWindow
from ui.editor_window import EditorWindow

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Traductor Educativo - Login")
        self.resize(300, 200)
        self.db = DatabaseManager()

        layout = QVBoxLayout()

        self.lbl_title = QLabel("<b>Traductor Educativo</b>")
        self.lbl_user = QLabel("Usuario:")
        self.txt_user = QLineEdit()
        
        self.lbl_pass = QLabel("Contraseña:")
        self.txt_pass = QLineEdit()
        self.txt_pass.setEchoMode(QLineEdit.Password)

        self.btn_login = QPushButton("Iniciar sesión")
        self.btn_login.clicked.connect(self.login)

        self.btn_register = QPushButton("Registrarse")
        self.btn_register.clicked.connect(self.open_register)

        layout.addWidget(self.lbl_title)
        layout.addWidget(self.lbl_user)
        layout.addWidget(self.txt_user)
        layout.addWidget(self.lbl_pass)
        layout.addWidget(self.txt_pass)
        layout.addWidget(self.btn_login)
        layout.addWidget(self.btn_register)

        self.setLayout(layout)
        self.register_window = None
        self.editor_window = None

    def login(self):
        user = self.txt_user.text().strip()
        password = self.txt_pass.text()

        if not user or not password:
            QMessageBox.warning(self, "Error", "Ingrese usuario y contraseña.")
            return

        if self.db.validar_usuario(user, password):
            self.editor_window = EditorWindow(user)
            self.editor_window.show()
            self.close()
        else:
            QMessageBox.warning(self, "Error", "Usuario o contraseña incorrectos.")

    def open_register(self):
        self.register_window = RegisterWindow()
        self.register_window.show()

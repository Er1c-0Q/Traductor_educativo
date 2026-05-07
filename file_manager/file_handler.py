from PySide6.QtWidgets import QFileDialog, QMessageBox
import os

class FileManager:
    def __init__(self, parent_window, editor_widget):
        self.parent = parent_window
        self.editor = editor_widget
        self.current_filepath = None

    def abrir_archivo(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self.parent, "Abrir archivo", "", "Archivos de texto (*.txt)"
        )
        if filepath:
            try:
                with open(filepath, 'r', encoding='utf-8') as file:
                    content = file.read()
                    self.editor.setPlainText(content)
                    self.current_filepath = filepath
                    self.parent.setWindowTitle(f"Traductor Educativo - {os.path.basename(filepath)}")
            except Exception as e:
                QMessageBox.warning(self.parent, "Error", f"No se pudo abrir el archivo:\n{str(e)}")

    def guardar_archivo(self):
        if self.current_filepath:
            self._guardar_en_ruta(self.current_filepath)
        else:
            self.guardar_como()

    def guardar_como(self):
        filepath, _ = QFileDialog.getSaveFileName(
            self.parent, "Guardar como", "", "Archivos de texto (*.txt)"
        )
        if filepath:
            if not filepath.endswith('.txt'):
                filepath += '.txt'
            self._guardar_en_ruta(filepath)

    def _guardar_en_ruta(self, filepath):
        try:
            with open(filepath, 'w', encoding='utf-8') as file:
                content = self.editor.toPlainText()
                file.write(content)
                self.current_filepath = filepath
                self.parent.setWindowTitle(f"Traductor Educativo - {os.path.basename(filepath)}")
                QMessageBox.information(self.parent, "Éxito", "Archivo guardado correctamente.")
        except Exception as e:
            QMessageBox.warning(self.parent, "Error", f"No se pudo guardar el archivo:\n{str(e)}")

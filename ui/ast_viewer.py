from PySide6.QtWidgets import QTreeWidget, QTreeWidgetItem
from parser.ast_nodes import *

class ASTViewer(QTreeWidget):
    def __init__(self):
        super().__init__()
        self.setHeaderLabel("Árbol de Sintaxis Abstracta (AST)")

    def build_tree(self, node):
        self.clear()
        if node:
            root_item = self._create_item(node)
            self.addTopLevelItem(root_item)
            self.expandAll()

    def _create_item(self, node):
        item = QTreeWidgetItem([type(node).__name__])
        
        if isinstance(node, ProgramNode):
            for instr in node.instructions:
                item.addChild(self._create_item(instr))
        elif isinstance(node, DeclarationNode):
            item.addChild(QTreeWidgetItem([f"Tipo: {node.var_type}"]))
            item.addChild(QTreeWidgetItem([f"ID: {node.id_name}"]))
            item.addChild(self._create_item(node.expression))
        elif isinstance(node, AssignmentNode):
            item.addChild(QTreeWidgetItem([f"ID: {node.id_name}"]))
            item.addChild(self._create_item(node.expression))
        elif isinstance(node, PrintNode):
            item.addChild(self._create_item(node.expression))
        elif isinstance(node, BinaryOpNode):
            item.addChild(QTreeWidgetItem([f"Op: {node.op}"]))
            item.addChild(self._create_item(node.left))
            item.addChild(self._create_item(node.right))
        elif isinstance(node, LiteralNode):
            item.addChild(QTreeWidgetItem([f"Valor: {node.value}"]))
        elif isinstance(node, IdNode):
            item.addChild(QTreeWidgetItem([f"ID: {node.name}"]))
        elif isinstance(node, IfNode):
            item.addChild(self._create_item(node.condition))
            true_block = QTreeWidgetItem(["True Block"])
            for instr in node.true_block:
                true_block.addChild(self._create_item(instr))
            item.addChild(true_block)
            if node.false_block:
                false_block = QTreeWidgetItem(["False Block"])
                for instr in node.false_block:
                    false_block.addChild(self._create_item(instr))
                item.addChild(false_block)
        elif isinstance(node, WhileNode):
            item.addChild(self._create_item(node.condition))
            block = QTreeWidgetItem(["Block"])
            for instr in node.block:
                block.addChild(self._create_item(instr))
            item.addChild(block)
            
        return item

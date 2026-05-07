from parser.ast_nodes import *

class PythonGenerator:
    def __init__(self):
        self.code = []
        self.indent_level = 0

    def generate(self, node):
        self.visit(node)
        return "\n".join(self.code)

    def add_line(self, line):
        indent = "    " * self.indent_level
        self.code.append(f"{indent}{line}")

    def visit(self, node):
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        pass

    def visit_ProgramNode(self, node):
        for instr in node.instructions:
            self.visit(instr)

    def visit_DeclarationNode(self, node):
        expr = self.visit(node.expression)
        self.add_line(f"{node.id_name} = {expr}")

    def visit_AssignmentNode(self, node):
        expr = self.visit(node.expression)
        self.add_line(f"{node.id_name} = {expr}")

    def visit_PrintNode(self, node):
        expr = self.visit(node.expression)
        self.add_line(f"print({expr})")

    def visit_ReadNode(self, node):
        self.add_line(f"{node.id_name} = input()")

    def visit_IfNode(self, node):
        cond = self.visit(node.condition)
        self.add_line(f"if {cond}:")
        self.indent_level += 1
        for instr in node.true_block:
            self.visit(instr)
        self.indent_level -= 1
        
        if node.false_block:
            self.add_line("else:")
            self.indent_level += 1
            for instr in node.false_block:
                self.visit(instr)
            self.indent_level -= 1

    def visit_WhileNode(self, node):
        cond = self.visit(node.condition)
        self.add_line(f"while {cond}:")
        self.indent_level += 1
        for instr in node.block:
            self.visit(instr)
        self.indent_level -= 1

    def visit_ForNode(self, node):
        start = self.visit(node.start_expr)
        end = self.visit(node.end_expr)
        step = self.visit(node.step_expr)
        self.add_line(f"for {node.id_name} in range({start}, {end} + 1, {step}):")
        self.indent_level += 1
        for instr in node.block:
            self.visit(instr)
        self.indent_level -= 1

    def visit_FunctionNode(self, node):
        params = ", ".join(node.params)
        self.add_line(f"def {node.name}({params}):")
        self.indent_level += 1
        for instr in node.block:
            self.visit(instr)
        self.indent_level -= 1

    def visit_ReturnNode(self, node):
        expr = self.visit(node.expression)
        self.add_line(f"return {expr}")

    def visit_CallNode(self, node):
        args = ", ".join([self.visit(arg) for arg in node.args])
        return f"{node.name}({args})"

    def visit_BinaryOpNode(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        return f"({left} {node.op} {right})"

    def visit_LiteralNode(self, node):
        if node.val_type == 'TEXTO':
            return f'"{node.value}"'
        return str(node.value)

    def visit_IdNode(self, node):
        return node.name

from semantic.symbol_table import SymbolTable
from parser.ast_nodes import *

class SemanticAnalyzer:
    def __init__(self):
        self.global_env = SymbolTable()
        self.current_env = self.global_env
        self.errors = []
        self.current_function_return_type = None

    def analyze(self, node):
        try:
            self.visit(node)
        except Exception as e:
            self.errors.append(str(e))
        return self.errors

    def visit(self, node):
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise Exception(f"No visit_{type(node).__name__} method")

    def visit_ProgramNode(self, node):
        for instr in node.instructions:
            self.visit(instr)

    def visit_DeclarationNode(self, node):
        expr_type = self.visit(node.expression)
        
        if expr_type == 'VOID':
            raise Exception(f"No se puede asignar VOID a la variable '{node.id_name}'")
        
        # Reglas de compatibilidad SIMPLIFICADAS
        if node.var_type == 'ENTERO':
            if expr_type not in ['ENTERO', 'DECIMAL']:
                raise Exception(f"Incompatibilidad: Variable '{node.id_name}' es ENTERO pero se asignó {expr_type}")
        elif node.var_type == 'DECIMAL':
            if expr_type not in ['ENTERO', 'DECIMAL']:
                raise Exception(f"Incompatibilidad: Variable '{node.id_name}' es DECIMAL pero se asignó {expr_type}")
        elif node.var_type == 'TEXTO':
            if expr_type != 'TEXTO':
                raise Exception(f"Incompatibilidad: Variable '{node.id_name}' es TEXTO pero se asignó {expr_type}")
        
        self.current_env.define(node.id_name, node.var_type)

    def visit_AssignmentNode(self, node):
        var_info = self.current_env.lookup(node.id_name)
        if not var_info:
            raise Exception(f"Variable '{node.id_name}' no declarada.")
        
        expr_type = self.visit(node.expression)
        var_type = var_info['type']
        
        if var_type == 'ENTERO':
            if expr_type not in ['ENTERO', 'DECIMAL']:
                raise Exception(f"Incompatibilidad: Variable '{node.id_name}' es ENTERO pero se asignó {expr_type}")
        elif var_type == 'DECIMAL':
            if expr_type not in ['ENTERO', 'DECIMAL']:
                raise Exception(f"Incompatibilidad: Variable '{node.id_name}' es DECIMAL pero se asignó {expr_type}")
        elif var_type == 'TEXTO':
            if expr_type != 'TEXTO':
                raise Exception(f"Incompatibilidad: Variable '{node.id_name}' es TEXTO pero se asignó {expr_type}")

    def visit_PrintNode(self, node):
        self.visit(node.expression)

    def visit_ReadNode(self, node):
        if not self.current_env.lookup(node.id_name):
            raise Exception(f"Variable '{node.id_name}' no declarada.")

    def visit_IfNode(self, node):
        self.visit(node.condition)
        for instr in node.true_block:
            self.visit(instr)
        if node.false_block:
            for instr in node.false_block:
                self.visit(instr)

    def visit_WhileNode(self, node):
        self.visit(node.condition)
        for instr in node.block:
            self.visit(instr)

    def visit_ForNode(self, node):
        self.visit(node.start_expr)
        self.visit(node.end_expr)
        self.visit(node.step_expr)
        
        prev_env = self.current_env
        self.current_env = SymbolTable(parent=prev_env)
        self.current_env.define(node.id_name, 'ENTERO')
        
        for instr in node.block:
            self.visit(instr)
            
        self.current_env = prev_env

    def _has_division(self, expr):
        """Verifica si una expresión contiene división"""
        if isinstance(expr, BinaryOpNode):
            if expr.op == '/':
                return True
            return self._has_division(expr.left) or self._has_division(expr.right)
        return False

    def _infer_expression_type(self, expr):
        """Infiere tipo de expresión"""
        if isinstance(expr, LiteralNode):
            return expr.val_type
        elif isinstance(expr, IdNode):
            return 'NUMERIC'
        elif isinstance(expr, BinaryOpNode):
            if expr.op in ['>', '<', '>=', '<=', '==', '!=']:
                return 'BOOLEAN'
            
            # DIVISIÓN siempre produce DECIMAL
            if expr.op == '/':
                return 'DECIMAL'
            
            # Si es multiplicación o suma/resta
            if self._has_division(expr):
                return 'DECIMAL'
            
            left_type = self._infer_expression_type(expr.left)
            right_type = self._infer_expression_type(expr.right)
            
            if left_type == 'TEXTO' or right_type == 'TEXTO':
                if expr.op == '+':
                    return 'TEXTO'
                return 'ERROR'
            
            return 'ENTERO'
        elif isinstance(expr, CallNode):
            func_info = self.global_env.lookup(expr.name)
            if func_info:
                return func_info.get('return_type', 'VOID')
            return 'VOID'
        else:
            return 'VOID'
    
    def _infer_return_type(self, node):
        """Infiera tipo de retorno de función"""
        return_types = []
        
        def collect(instructions):
            for instr in instructions:
                if isinstance(instr, ReturnNode):
                    expr_type = self._infer_expression_type(instr.expression)
                    if expr_type == 'NUMERIC':
                        if self._has_division(instr.expression):
                            return_types.append('DECIMAL')
                        else:
                            return_types.append('ENTERO')
                    elif expr_type not in ['ERROR', 'VOID']:
                        return_types.append(expr_type)
                elif isinstance(instr, IfNode):
                    collect(instr.true_block)
                    if instr.false_block:
                        collect(instr.false_block)
                elif hasattr(instr, 'block'):
                    collect(instr.block)
        
        collect(node.block)
        
        if not return_types:
            return 'VOID'
        
        # Si hay DECIMAL en algún return, la función es DECIMAL
        if 'DECIMAL' in return_types:
            return 'DECIMAL'
        
        return return_types[0]

    def visit_FunctionNode(self, node):
        # Inferir tipo de retorno
        return_type = self._infer_return_type(node)
        
        # Registrar función
        self.global_env.define(node.name, 'FUNCION', return_type=return_type)
        
        # Analizar cuerpo
        prev_env = self.current_env
        self.current_env = SymbolTable(parent=prev_env)
        
        for param in node.params:
            self.current_env.define(param, 'ANY')
        
        self.current_function_return_type = return_type
        
        for instr in node.block:
            self.visit(instr)
        
        self.current_env = prev_env
        self.current_function_return_type = None

    def visit_ReturnNode(self, node):
        expr_type = self.visit(node.expression)
        
        if self.current_function_return_type and self.current_function_return_type != 'VOID':
            # REGLA SIMPLE: DECIMAL puede recibir ENTERO, pero no al revés
            if expr_type == 'ENTERO' and self.current_function_return_type == 'DECIMAL':
                pass  # Permitido
            elif expr_type == 'DECIMAL' and self.current_function_return_type == 'ENTERO':
                pass  # AHORA PERMITIDO (puedes truncar o convertir)
            elif expr_type != self.current_function_return_type and expr_type != 'ANY':
                # Solo error si son tipos completamente diferentes
                if not (self.current_function_return_type in ['ENTERO', 'DECIMAL'] and expr_type in ['ENTERO', 'DECIMAL']):
                    raise Exception(f"Tipo de retorno incorrecto: esperaba {self.current_function_return_type}, obtuvo {expr_type}")

    def visit_CallNode(self, node):
        func_info = self.global_env.lookup(node.name)
        if not func_info:
            raise Exception(f"Función '{node.name}' no declarada.")
        
        if func_info['type'] != 'FUNCION':
            raise Exception(f"'{node.name}' no es una función.")
        
        for arg in node.args:
            self.visit(arg)
        
        return func_info.get('return_type', 'VOID')

    def visit_BinaryOpNode(self, node):
        left_type = self.visit(node.left)
        right_type = self.visit(node.right)
        
        if node.op in ['>', '<', '>=', '<=', '==', '!=']:
            return 'BOOLEAN'
        
        if node.op == '/':
            return 'DECIMAL'
        
        if left_type == 'TEXTO' or right_type == 'TEXTO':
            if node.op == '+':
                return 'TEXTO'
            raise Exception(f"Operación '{node.op}' no válida para TEXTO")
        
        # Permitir ANY (parámetros) en operaciones numéricas
        if left_type in ['ENTERO', 'DECIMAL', 'ANY', 'NUMERIC'] and \
           right_type in ['ENTERO', 'DECIMAL', 'ANY', 'NUMERIC']:
            if left_type == 'DECIMAL' or right_type == 'DECIMAL':
                return 'DECIMAL'
            return 'ENTERO'
        
        return 'ENTERO'

    def visit_LiteralNode(self, node):
        return node.val_type

    def visit_IdNode(self, node):
        var_info = self.current_env.lookup(node.name)
        if not var_info:
            raise Exception(f"Variable '{node.name}' no declarada.")
        return var_info['type']
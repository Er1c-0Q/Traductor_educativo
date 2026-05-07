from semantic.symbol_table import SymbolTable
from parser.ast_nodes import *

class SemanticAnalyzer:
    def __init__(self):
        self.global_env = SymbolTable()
        self.current_env = self.global_env
        self.errors = []
        self.current_function_return_type = None  # Para verificar returns dentro de funciones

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
        
        # Verificar compatibilidad de tipos
        if node.var_type == 'ENTERO' and expr_type != 'ENTERO':
            raise Exception(f"Incompatibilidad de tipos: Variable '{node.id_name}' es ENTERO pero se asignó {expr_type}")
        if node.var_type == 'DECIMAL' and expr_type not in ['ENTERO', 'DECIMAL']:
            raise Exception(f"Incompatibilidad de tipos: Variable '{node.id_name}' es DECIMAL pero se asignó {expr_type}")
        if node.var_type == 'TEXTO' and expr_type != 'TEXTO':
            raise Exception(f"Incompatibilidad de tipos: Variable '{node.id_name}' es TEXTO pero se asignó {expr_type}")
        
        self.current_env.define(node.id_name, node.var_type)

    def visit_AssignmentNode(self, node):
        var_info = self.current_env.lookup(node.id_name)
        if not var_info:
            raise Exception(f"Variable '{node.id_name}' no declarada.")
        
        expr_type = self.visit(node.expression)
        var_type = var_info['type']
        
        if var_type == 'ENTERO' and expr_type != 'ENTERO':
            raise Exception(f"Incompatibilidad de tipos: Variable '{node.id_name}' es ENTERO pero se asignó {expr_type}")
        if var_type == 'DECIMAL' and expr_type not in ['ENTERO', 'DECIMAL']:
            raise Exception(f"Incompatibilidad de tipos: Variable '{node.id_name}' es DECIMAL pero se asignó {expr_type}")
        if var_type == 'TEXTO' and expr_type != 'TEXTO':
            raise Exception(f"Incompatibilidad de tipos: Variable '{node.id_name}' es TEXTO pero se asignó {expr_type}")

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
        
        # Nuevo scope para el for
        prev_env = self.current_env
        self.current_env = SymbolTable(parent=prev_env)
        self.current_env.define(node.id_name, 'ENTERO')
        
        for instr in node.block:
            self.visit(instr)
            
        self.current_env = prev_env

    def visit_FunctionNode(self, node):
        # Inferir el tipo de retorno de la función
        return_type = self._infer_return_type(node)
        
        # Guardar la función en la tabla global con su tipo de retorno
        self.global_env.define(node.name, 'FUNCION', return_type=return_type)
        
        # Crear nuevo scope para la función
        prev_env = self.current_env
        self.current_env = SymbolTable(parent=prev_env)
        
        # Guardar el tipo de retorno esperado para verificar returns
        self.previous_return_type = getattr(self, 'current_function_return_type', None)
        self.current_function_return_type = return_type
        
        # Definir parámetros en el nuevo scope
        for param in node.params:
            self.current_env.define(param, 'ANY')
        
        # Analizar el cuerpo de la función
        for instr in node.block:
            self.visit(instr)
        
        # Restaurar el entorno anterior
        self.current_function_return_type = self.previous_return_type
        self.current_env = prev_env

    def _infer_return_type(self, node):
        """Infiera el tipo de retorno de una función buscando nodos ReturnNode"""
        return_types = []
        
        class ReturnTypeCollector:
            def __init__(self, analyzer):
                self.analyzer = analyzer
                self.return_types = []
                
            def visit_block(self, instructions):
                for instr in instructions:
                    if isinstance(instr, ReturnNode):
                        # Evaluar el tipo de la expresión de retorno
                        try:
                            expr_type = self.analyzer.visit(instr.expression)
                            self.return_types.append(expr_type)
                        except:
                            # Si no se puede determinar, ignorar
                            pass
                    elif isinstance(instr, IfNode):
                        self.visit_block(instr.true_block)
                        if instr.false_block:
                            self.visit_block(instr.false_block)
                    elif hasattr(instr, 'block'):
                        self.visit_block(instr.block)
        
        collector = ReturnTypeCollector(self)
        collector.visit_block(node.block)
        
        # Si no hay returns, asumimos que la función no retorna nada
        if not collector.return_types:
            return 'VOID'
        
        # Verificar consistencia de tipos de retorno
        first_type = collector.return_types[0]
        for rt in collector.return_types[1:]:
            if rt != first_type and not (first_type == 'DECIMAL' and rt == 'ENTERO'):
                # Permitir ENTERO -> DECIMAL pero no al revés
                if not (first_type == 'ENTERO' and rt == 'DECIMAL'):
                    raise Exception(f"Tipos de retorno inconsistentes en función: {first_type} y {rt}")
        
        # El tipo de retorno es el más general
        if 'DECIMAL' in collector.return_types and 'ENTERO' in collector.return_types:
            return 'DECIMAL'
        
        return first_type if collector.return_types else 'VOID'

    def visit_ReturnNode(self, node):
        expr_type = self.visit(node.expression)
        
        # Verificar que el tipo de retorno coincida con lo esperado
        if self.current_function_return_type and self.current_function_return_type != 'VOID':
            if expr_type == 'ENTERO' and self.current_function_return_type == 'DECIMAL':
                # Permitir ENTERO donde se espera DECIMAL (conversión implícita)
                pass
            elif expr_type != self.current_function_return_type:
                raise Exception(f"Incompatibilidad de tipos de retorno: se esperaba {self.current_function_return_type} pero se obtuvo {expr_type}")

    def visit_CallNode(self, node):
        # Verificar que la función exista
        func_info = self.global_env.lookup(node.name)
        if not func_info:
            raise Exception(f"Función '{node.name}' no declarada.")
        
        # Verificar que sea una función
        if func_info['type'] != 'FUNCION':
            raise Exception(f"'{node.name}' no es una función.")
        
        # Analizar los argumentos
        for arg in node.args:
            self.visit(arg)
        
        # Retornar el tipo de retorno de la función
        return func_info.get('return_type', 'ANY')

    def visit_BinaryOpNode(self, node):
        left_type = self.visit(node.left)
        right_type = self.visit(node.right)
        
        # Operadores de comparación retornan BOOLEAN
        if node.op in ['>', '<', '>=', '<=', '==', '!=']:
            return 'BOOLEAN'
        
        # Operaciones con TEXTO
        if left_type == 'TEXTO' or right_type == 'TEXTO':
            if node.op == '+':
                return 'TEXTO'
            raise Exception(f"Operación '{node.op}' no válida para TEXTO")
        
        # Operaciones aritméticas
        if left_type == 'DECIMAL' or right_type == 'DECIMAL':
            return 'DECIMAL'
        
        return 'ENTERO'

    def visit_LiteralNode(self, node):
        return node.val_type

    def visit_IdNode(self, node):
        var_info = self.current_env.lookup(node.name)
        if not var_info:
            raise Exception(f"Variable '{node.name}' no declarada.")
        return var_info['type']
class ProgramNode:
    def __init__(self, instructions):
        self.instructions = instructions

class DeclarationNode:
    def __init__(self, var_type, id_name, expression):
        self.var_type = var_type
        self.id_name = id_name
        self.expression = expression

class AssignmentNode:
    def __init__(self, id_name, expression):
        self.id_name = id_name
        self.expression = expression

class PrintNode:
    def __init__(self, expression):
        self.expression = expression

class ReadNode:
    def __init__(self, id_name):
        self.id_name = id_name

class IfNode:
    def __init__(self, condition, true_block, false_block=None):
        self.condition = condition
        self.true_block = true_block
        self.false_block = false_block

class WhileNode:
    def __init__(self, condition, block):
        self.condition = condition
        self.block = block

class ForNode:
    def __init__(self, id_name, start_expr, end_expr, step_expr, block):
        self.id_name = id_name
        self.start_expr = start_expr
        self.end_expr = end_expr
        self.step_expr = step_expr
        self.block = block

class FunctionNode:
    def __init__(self, name, params, block):
        self.name = name
        self.params = params
        self.block = block

class ReturnNode:
    def __init__(self, expression):
        self.expression = expression

class CallNode:
    def __init__(self, name, args):
        self.name = name
        self.args = args

class BinaryOpNode:
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right

class LiteralNode:
    def __init__(self, value, val_type):
        self.value = value
        self.val_type = val_type

class IdNode:
    def __init__(self, name):
        self.name = name
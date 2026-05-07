import ply.yacc as yacc
from lexer.lexer import tokens
from parser.ast_nodes import *

precedence = (
    ('left', 'MAYOR', 'MENOR', 'MAYOR_IGUAL', 'MENOR_IGUAL', 'IGUAL_IGUAL', 'DISTINTO'),
    ('left', 'MAS', 'MENOS'),
    ('left', 'POR', 'DIV', 'MODULO'),
)

def p_program(p):
    '''program : INICIO instructions FIN'''
    p[0] = ProgramNode(p[2])

def p_instructions(p):
    '''instructions : instruction
                    | instructions instruction'''
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[0] = p[1] + [p[2]]

def p_instruction(p):
    '''instruction : declaration
                   | assignment
                   | print_stmt
                   | read_stmt
                   | if_stmt
                   | while_stmt
                   | for_stmt
                   | function_stmt
                   | return_stmt
                   | call_stmt'''
    p[0] = p[1]

def p_declaration(p):
    '''declaration : type ID IGUAL expression'''
    p[0] = DeclarationNode(p[1], p[2], p[4])

def p_type(p):
    '''type : TIPO_ENTERO
            | TIPO_DECIMAL
            | TIPO_TEXTO'''
    p[0] = p[1]

def p_assignment(p):
    '''assignment : ID IGUAL expression'''
    p[0] = AssignmentNode(p[1], p[3])

def p_print_stmt(p):
    '''print_stmt : MOSTRAR expression'''
    p[0] = PrintNode(p[2])

def p_read_stmt(p):
    '''read_stmt : LEER ID'''
    p[0] = ReadNode(p[2])

def p_if_stmt(p):
    '''if_stmt : SI expression ENTONCES instructions FIN
               | SI expression ENTONCES instructions SINO instructions FIN'''
    if len(p) == 6:
        p[0] = IfNode(p[2], p[4])
    else:
        p[0] = IfNode(p[2], p[4], p[6])

def p_while_stmt(p):
    '''while_stmt : MIENTRAS expression HACER instructions FIN'''
    p[0] = WhileNode(p[2], p[4])

def p_for_stmt(p):
    '''for_stmt : PARA ID IGUAL expression HASTA expression PASO expression HACER instructions FIN'''
    p[0] = ForNode(p[2], p[4], p[6], p[8], p[10])

def p_function_stmt(p):
    '''function_stmt : FUNCION ID PAREN_IZQ params PAREN_DER instructions FIN'''
    p[0] = FunctionNode(p[2], p[4], p[6])

def p_params(p):
    '''params : ID
              | params COMA ID
              | empty'''
    if len(p) == 2:
        if p[1] is None:
            p[0] = []
        else:
            p[0] = [p[1]]
    else:
        p[0] = p[1] + [p[3]]

def p_return_stmt(p):
    '''return_stmt : RETORNAR expression'''
    p[0] = ReturnNode(p[2])

def p_call_stmt(p):
    '''call_stmt : LLAMAR ID PAREN_IZQ args PAREN_DER'''
    p[0] = CallNode(p[2], p[4])

def p_args(p):
    '''args : expression
            | args COMA expression
            | empty'''
    if len(p) == 2:
        if p[1] is None:
            p[0] = []
        else:
            p[0] = [p[1]]
    else:
        p[0] = p[1] + [p[3]]

def p_expression_binop(p):
    '''expression : expression MAS expression
                  | expression MENOS expression
                  | expression POR expression
                  | expression DIV expression
                  | expression MAYOR expression
                  | expression MENOR expression
                  | expression MAYOR_IGUAL expression
                  | expression MENOR_IGUAL expression
                  | expression IGUAL_IGUAL expression
                  | expression DISTINTO expression'''
    p[0] = BinaryOpNode(p[1], p[2], p[3])

def p_expression_group(p):
    '''expression : PAREN_IZQ expression PAREN_DER'''
    p[0] = p[2]

def p_expression_literal(p):
    '''expression : NUM_ENTERO
                  | NUM_DECIMAL
                  | CADENA'''
    if isinstance(p[1], int):
        p[0] = LiteralNode(p[1], 'ENTERO')
    elif isinstance(p[1], float):
        p[0] = LiteralNode(p[1], 'DECIMAL')
    else:
        p[0] = LiteralNode(p[1], 'TEXTO')

def p_expression_id(p):
    '''expression : ID'''
    p[0] = IdNode(p[1])

def p_expression_call(p):
    '''expression : call_stmt'''
    p[0] = p[1]

def p_empty(p):
    '''empty :'''
    pass

def p_error(p):
    if p:
        raise Exception(f"Error de sintaxis en '{p.value}', línea {p.lineno}")
    else:
        raise Exception("Error de sintaxis en EOF")
    
def p_expression_modulo(p):
    '''expression : expression MODULO expression'''
    p[0] = BinaryOpNode(p[1], '%', p[3])


parser = yacc.yacc()

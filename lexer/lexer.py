import ply.lex as lex

# Palabras reservadas
reserved = {
    'INICIO': 'INICIO',
    'FIN': 'FIN',
    'ENTERO': 'TIPO_ENTERO',
    'DECIMAL': 'TIPO_DECIMAL',
    'TEXTO': 'TIPO_TEXTO',
    'MOSTRAR': 'MOSTRAR',
    'LEER': 'LEER',
    'SI': 'SI',
    'ENTONCES': 'ENTONCES',
    'SINO': 'SINO',
    'MIENTRAS': 'MIENTRAS',
    'HACER': 'HACER',
    'PARA': 'PARA',
    'HASTA': 'HASTA',
    'PASO': 'PASO',
    'ROMPER': 'ROMPER',
    'CONTINUAR': 'CONTINUAR',
    'FUNCION': 'FUNCION',
    'RETORNAR': 'RETORNAR',
    'LLAMAR': 'LLAMAR'
}

tokens = [
    'ID', 'NUM_ENTERO', 'NUM_DECIMAL', 'CADENA',
    'MAS', 'MENOS', 'POR', 'DIV',
    'MAYOR', 'MENOR', 'MAYOR_IGUAL', 'MENOR_IGUAL', 'IGUAL_IGUAL', 'DISTINTO',
    'IGUAL', 'PAREN_IZQ', 'PAREN_DER', 'COMA'
] + list(reserved.values())

# Expresiones regulares para tokens simples
t_MAS = r'\+'
t_MENOS = r'-'
t_POR = r'\*'
t_DIV = r'/'
t_MAYOR_IGUAL = r'>='
t_MENOR_IGUAL = r'<='
t_IGUAL_IGUAL = r'=='
t_DISTINTO = r'!='
t_MAYOR = r'>'
t_MENOR = r'<'
t_IGUAL = r'='
t_PAREN_IZQ = r'\('
t_PAREN_DER = r'\)'
t_COMA = r','

def t_NUM_DECIMAL(t):
    r'\d+\.\d+'
    t.value = float(t.value)
    return t

def t_NUM_ENTERO(t):
    r'\d+'
    t.value = int(t.value)
    return t

def t_CADENA(t):
    r'\"([^\\\n]|(\\.))*?\"'
    t.value = t.value[1:-1]
    return t

def t_ID(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    t.type = reserved.get(t.value, 'ID')
    return t

def t_COMENTARIO(t):
    r'\#.*'
    pass # Ignorar comentarios

t_ignore = ' \t'

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

def t_error(t):
    print(f"Caracter ilegal '{t.value[0]}' en la línea {t.lexer.lineno}")
    t.lexer.skip(1)

lexer = lex.lex()

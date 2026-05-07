class SymbolTable:
    def __init__(self, parent=None):
        self.symbols = {}
        self.parent = parent
    
    def define(self, name, var_type, return_type=None):
        """Define una variable o función en la tabla"""
        if return_type is not None:
            self.symbols[name] = {'type': var_type, 'return_type': return_type}
        else:
            self.symbols[name] = {'type': var_type}
    
    def lookup(self, name):
        """Busca un símbolo en la tabla actual y en las padres"""
        if name in self.symbols:
            return self.symbols[name]
        elif self.parent:
            return self.parent.lookup(name)
        else:
            return None
    
    def is_defined(self, name):
        """Verifica si un símbolo está definido"""
        return self.lookup(name) is not None
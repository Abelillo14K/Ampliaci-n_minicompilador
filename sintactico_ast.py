class NodoAST:
    def generarCodigo(self):
        raise NotImplementedError('Metodo generarCodigo() no implementado en este Nodo')

class NodoPrograma(NodoAST):
    def __init__(self, instrucciones):
        self.instrucciones = instrucciones
        self.funcion = instrucciones
        self.funciones = [i for i in instrucciones if isinstance(i, NodoFuncion)]

class NodoFuncion(NodoAST):
    def __init__(self, tipo, nombre, parametros, cuerpo):
        self.tipo = tipo
        self.nombre = nombre
        self.parametros = parametros
        self.cuerpo = cuerpo

class NodoParametros(NodoAST):
    def __init__(self, tipo, nombre):
        self.tipo = tipo
        self.nombre = nombre

class NodoBloque(NodoAST):
    def __init__(self, cuerpo):
        self.cuerpo = cuerpo

class NodoDeclaracion(NodoAST):
    def __init__(self, tipo, nombre, expresion=None):
        self.tipo = tipo
        self.nombre = nombre
        self.expresion = expresion

class NodoAsignacion(NodoAST):
    def __init__(self, nombre, expresion):
        self.nombre = nombre
        self.expresion = expresion

class NodoOperacion(NodoAST):
    def __init__(self, izquierda, operador, derecha):
        self.izquierda = izquierda
        self.operador = operador
        self.derecha = derecha

class NodoIdentificador(NodoAST):
    def __init__(self, nombre):
        self.nombre = nombre

class NodoNumero(NodoAST):
    def __init__(self, valor):
        self.valor = valor

class NodoString(NodoAST):
    def __init__(self, valor):
        self.valor = valor

class NodoPrint(NodoAST):
    def __init__(self, expresiones):
        self.expresiones = expresiones

class NodoRetorno(NodoAST):
    def __init__(self, expresion):
        self.expresion = expresion

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def obtener_token_actual(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def coincidir(self, tipo_esperado, valor_esperado=None):
        token = self.obtener_token_actual()
        if token and token[0] == tipo_esperado:
            if valor_esperado is None or token[1] == valor_esperado:
                self.pos += 1
                return token
        raise SyntaxError(f"Error sintactico: se esperaba {tipo_esperado} {valor_esperado}, pero se encontro {token}")

    def saltar_punto_coma(self):
        if self.obtener_token_actual() and self.obtener_token_actual()[1] == ';':
            self.coincidir('DELIMITER', ';')

    def parsear(self):
        instrucciones = []
        while self.obtener_token_actual() is not None:
            instrucciones.append(self.sentencia())
        return NodoPrograma(instrucciones)

    def sentencia(self):
        token = self.obtener_token_actual()

        if token[0] == 'KEYWORD' and token[1] in ['int', 'float', 'void']:
            if self.pos + 2 < len(self.tokens) and self.tokens[self.pos + 2][1] == '(':
                return self.funcion()
            return self.declaracion()

        if token[0] == 'KEYWORD' and token[1] == 'inicio':
            return self.funcion_inicio()

        if token[0] == 'KEYWORD' and token[1] == 'escribir':
            return self.sentencia_imprimir()

        if token[0] == 'KEYWORD' and token[1] == 'return':
            return self.retorno()

        if token[1] == '{':
            return self.bloque()

        if token[0] == 'IDENTIFIER':
            return self.asignacion()

        raise SyntaxError(f"Sentencia no reconocida: {token}")

    def funcion_inicio(self):
        self.coincidir('KEYWORD', 'inicio')
        cuerpo = []
        while self.obtener_token_actual() and self.obtener_token_actual()[1] != 'fin':
            cuerpo.append(self.sentencia())
        self.coincidir('KEYWORD', 'fin')
        return NodoFuncion(('KEYWORD', 'void'), ('IDENTIFIER', 'inicio'), [], cuerpo)

    def funcion(self):
        tipo = self.coincidir('KEYWORD')
        nombre = self.coincidir('IDENTIFIER')
        self.coincidir('DELIMITER', '(')
        parametros = self.parametros()
        self.coincidir('DELIMITER', ')')
        self.coincidir('DELIMITER', '{')
        cuerpo = []
        while self.obtener_token_actual() and self.obtener_token_actual()[1] != '}':
            cuerpo.append(self.sentencia())
        self.coincidir('DELIMITER', '}')
        return NodoFuncion(tipo, nombre, parametros, cuerpo)

    def parametros(self):
        lista = []
        if self.obtener_token_actual() and self.obtener_token_actual()[1] == ')':
            return lista
        tipo = self.coincidir('KEYWORD')
        nombre = self.coincidir('IDENTIFIER')
        lista.append(NodoParametros(tipo, nombre))
        while self.obtener_token_actual() and self.obtener_token_actual()[1] == ',':
            self.coincidir('DELIMITER', ',')
            tipo = self.coincidir('KEYWORD')
            nombre = self.coincidir('IDENTIFIER')
            lista.append(NodoParametros(tipo, nombre))
        return lista

    def bloque(self):
        self.coincidir('DELIMITER', '{')
        cuerpo = []
        while self.obtener_token_actual() and self.obtener_token_actual()[1] != '}':
            cuerpo.append(self.sentencia())
        self.coincidir('DELIMITER', '}')
        return NodoBloque(cuerpo)

    def declaracion(self):
        tipo = self.coincidir('KEYWORD')
        nombre = self.coincidir('IDENTIFIER')
        expresion = None
        if self.obtener_token_actual() and self.obtener_token_actual()[1] == '=':
            self.coincidir('OPERATOR', '=')
            expresion = self.expresion()
        self.saltar_punto_coma()
        return NodoDeclaracion(tipo, nombre, expresion)

    def asignacion(self):
        nombre = self.coincidir('IDENTIFIER')
        self.coincidir('OPERATOR', '=')
        expresion = self.expresion()
        self.saltar_punto_coma()
        return NodoAsignacion(nombre, expresion)

    def sentencia_imprimir(self):
        self.coincidir('KEYWORD', 'escribir')
        self.coincidir('DELIMITER', '(')
        expresiones = self.lista_argumentos()
        self.coincidir('DELIMITER', ')')
        self.saltar_punto_coma()
        return NodoPrint(expresiones)

    def retorno(self):
        self.coincidir('KEYWORD', 'return')
        expresion = self.expresion()
        self.saltar_punto_coma()
        return NodoRetorno(expresion)

    def lista_argumentos(self):
        argumentos = []
        if self.obtener_token_actual() and self.obtener_token_actual()[1] != ')':
            argumentos.append(self.expresion())
            while self.obtener_token_actual() and self.obtener_token_actual()[1] == ',':
                self.coincidir('DELIMITER', ',')
                argumentos.append(self.expresion())
        return argumentos

    def expresion(self):
        return self.comparacion()

    def comparacion(self):
        izquierda = self.suma_resta()
        while self.obtener_token_actual() and self.obtener_token_actual()[1] in ['>', '<', '>=', '<=', '==', '!=']:
            operador = self.coincidir('OPERATOR')
            derecha = self.suma_resta()
            izquierda = NodoOperacion(izquierda, operador, derecha)
        return izquierda

    def suma_resta(self):
        izquierda = self.multiplicacion_division()
        while self.obtener_token_actual() and self.obtener_token_actual()[1] in ['+', '-']:
            operador = self.coincidir('OPERATOR')
            derecha = self.multiplicacion_division()
            izquierda = NodoOperacion(izquierda, operador, derecha)
        return izquierda

    def multiplicacion_division(self):
        izquierda = self.termino()
        while self.obtener_token_actual() and self.obtener_token_actual()[1] in ['*', '/']:
            operador = self.coincidir('OPERATOR')
            derecha = self.termino()
            izquierda = NodoOperacion(izquierda, operador, derecha)
        return izquierda

    def termino(self):
        token = self.obtener_token_actual()
        if token[0] == 'NUMBER':
            return NodoNumero(self.coincidir('NUMBER'))
        if token[0] == 'STRING':
            return NodoString(self.coincidir('STRING'))
        if token[0] == 'IDENTIFIER':
            return NodoIdentificador(self.coincidir('IDENTIFIER'))
        if token[1] == '(':
            self.coincidir('DELIMITER', '(')
            expresion = self.expresion()
            self.coincidir('DELIMITER', ')')
            return expresion
        raise SyntaxError(f"Token inesperado: {token}")

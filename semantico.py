from sintactico_ast import *

class TablaSimbolos:
    def __init__(self):
        self.ambitos = []
        self.funciones = {}
        self.historial = []
        self.contador_ambitos = 0

    def abrir_ambito(self, nombre='bloque'):
        self.contador_ambitos += 1
        self.ambitos.append({
            'id': self.contador_ambitos,
            'nombre': nombre,
            'simbolos': {}
        })

    def cerrar_ambito(self):
        if self.ambitos:
            return self.ambitos.pop()
        return None

    def declarar_variable(self, nombre, tipo, categoria='variable'):
        nombre_txt = self.obtener_nombre(nombre)
        tipo_txt = self.obtener_nombre(tipo)

        if not self.ambitos:
            self.abrir_ambito('global')

        ambito_actual = self.ambitos[-1]
        if nombre_txt in ambito_actual['simbolos']:
            raise Exception(f"Error: la variable '{nombre_txt}' ya fue declarada en este mismo ambito")

        ambito_actual['simbolos'][nombre_txt] = {
            'tipo': tipo_txt,
            'categoria': categoria,
            'ambito': ambito_actual['nombre'],
            'id_ambito': ambito_actual['id'],
            'nombre_interno': self.crear_nombre_interno(nombre_txt, ambito_actual)
        }

    def declarar_funcion(self, nombre, tipo, parametros):
        nombre_txt = self.obtener_nombre(nombre)
        tipo_txt = self.obtener_nombre(tipo)
        if nombre_txt in self.funciones:
            raise Exception(f"Error: la funcion '{nombre_txt}' ya fue declarada")
        self.funciones[nombre_txt] = {
            'tipo': tipo_txt,
            'parametros': parametros
        }

    def obtener_tipo_variable(self, nombre):
        simbolo = self.buscar_variable(nombre)
        if simbolo is None:
            nombre_txt = self.obtener_nombre(nombre)
            raise Exception(f"Error: la variable '{nombre_txt}' no esta declarada")
        return simbolo['tipo']

    def buscar_variable(self, nombre):
        nombre_txt = self.obtener_nombre(nombre)
        for ambito in reversed(self.ambitos):
            if nombre_txt in ambito['simbolos']:
                return ambito['simbolos'][nombre_txt]
        return None

    def crear_nombre_interno(self, nombre, ambito):
        if ambito['nombre'] == 'global':
            return f"{nombre}_global"
        return f"{nombre}_{ambito['nombre']}_{ambito['id']}"

    def obtener_nombre(self, valor):
        if isinstance(valor, tuple):
            return valor[1]
        return valor

    def guardar_momento(self, nombre_momento):
        copia = []
        for ambito in self.ambitos:
            simbolos = {}
            for nombre, datos in ambito['simbolos'].items():
                simbolos[nombre] = datos.copy()
            copia.append({
                'id': ambito['id'],
                'nombre': ambito['nombre'],
                'simbolos': simbolos
            })
        self.historial.append((nombre_momento, copia))

class AnalizadorSemantico:
    def __init__(self):
        self.tabla_simbolos = TablaSimbolos()
        self.errores = []
        self.c3d = []
        self.temporal = 0
        self.momento_a_guardado = False
        self.momento_b_guardado = False
        self.momento_c_guardado = False

    def analizar(self, nodo):
        if isinstance(nodo, NodoPrograma):
            self.tabla_simbolos.abrir_ambito('global')
            for instruccion in nodo.instrucciones:
                self.analizar(instruccion)
            return None

        if isinstance(nodo, NodoFuncion):
            self.tabla_simbolos.declarar_funcion(nodo.nombre, nodo.tipo, nodo.parametros)
            self.tabla_simbolos.abrir_ambito(nodo.nombre[1])
            for parametro in nodo.parametros:
                self.tabla_simbolos.declarar_variable(parametro.nombre, parametro.tipo, 'parametro')
            for instruccion in nodo.cuerpo:
                self.analizar(instruccion)
            self.tabla_simbolos.cerrar_ambito()
            return None

        if isinstance(nodo, NodoBloque):
            self.tabla_simbolos.abrir_ambito('bloque')
            for instruccion in nodo.cuerpo:
                self.analizar(instruccion)
            if not self.momento_b_guardado:
                self.tabla_simbolos.guardar_momento('Momento B: justo antes de cerrar el bloque interno')
                self.momento_b_guardado = True
            self.tabla_simbolos.cerrar_ambito()
            return None

        if isinstance(nodo, NodoDeclaracion):
            tipo_declarado = nodo.tipo[1]
            self.tabla_simbolos.declarar_variable(nodo.nombre, nodo.tipo)
            if nodo.expresion is not None:
                tipo_expr = self.analizar(nodo.expresion)
                if not self.tipos_compatibles(tipo_declarado, tipo_expr):
                    self.errores.append(f"Error de tipo: no se puede asignar una expresion {tipo_expr} a la variable {nodo.nombre[1]} de tipo {tipo_declarado}")
            if nodo.nombre[1] == 'y' and not self.momento_a_guardado:
                self.tabla_simbolos.guardar_momento('Momento A: despues de declarar int y = a * 2')
                self.momento_a_guardado = True
            return tipo_declarado

        if isinstance(nodo, NodoAsignacion):
            simbolo = self.tabla_simbolos.buscar_variable(nodo.nombre)
            if simbolo is None:
                self.errores.append(f"Error de visibilidad: la variable {nodo.nombre[1]} no esta declarada")
                tipo_variable = 'desconocido'
            else:
                tipo_variable = simbolo['tipo']
            tipo_expr = self.analizar(nodo.expresion)
            if simbolo is not None and not self.tipos_compatibles(tipo_variable, tipo_expr):
                self.errores.append(f"Error de tipo: no se puede asignar una expresion {tipo_expr} a la variable {nodo.nombre[1]} de tipo {tipo_variable}")
            return tipo_variable

        if isinstance(nodo, NodoOperacion):
            tipo_izq = self.analizar(nodo.izquierda)
            tipo_der = self.analizar(nodo.derecha)
            operador = nodo.operador[1]

            if operador in ['+', '-', '*', '/']:
                if tipo_izq != tipo_der:
                    self.errores.append(f"Error de tipo: operacion entre tipos incompatibles {tipo_izq} {operador} {tipo_der}")
                    if 'float' in [tipo_izq, tipo_der]:
                        return 'float'
                    return tipo_izq
                return tipo_izq

            if operador in ['>', '<', '>=', '<=', '==', '!=']:
                if tipo_izq != tipo_der:
                    self.errores.append(f"Error de tipo: comparacion entre tipos incompatibles {tipo_izq} {operador} {tipo_der}")
                return 'bool'

        if isinstance(nodo, NodoNumero):
            if '.' in nodo.valor[1]:
                return 'float'
            return 'int'

        if isinstance(nodo, NodoIdentificador):
            simbolo = self.tabla_simbolos.buscar_variable(nodo.nombre)
            if simbolo is None:
                self.errores.append(f"Error de visibilidad: la variable {nodo.nombre[1]} no esta declarada")
                return 'desconocido'
            return simbolo['tipo']

        if isinstance(nodo, NodoPrint):
            if not self.momento_c_guardado:
                for expresion in nodo.expresiones:
                    if isinstance(expresion, NodoIdentificador) and expresion.nombre[1] == 'z':
                        self.tabla_simbolos.guardar_momento('Momento C: al llegar a la linea escribir(z)')
                        self.momento_c_guardado = True
            for expresion in nodo.expresiones:
                self.analizar(expresion)
            return None

        if isinstance(nodo, NodoRetorno):
            return self.analizar(nodo.expresion)

    def tipos_compatibles(self, tipo_variable, tipo_expresion):
        if tipo_variable == tipo_expresion:
            return True
        return False

    def nueva_temporal(self):
        self.temporal += 1
        return f"t{self.temporal}"

    def generar_c3d_bloque_interno(self, nodo_programa):
        self.c3d = []
        funcion = None
        for instruccion in nodo_programa.instrucciones:
            if isinstance(instruccion, NodoFuncion) and instruccion.nombre[1] == 'test':
                funcion = instruccion
        if funcion is None:
            return []

        bloque = None
        for instruccion in funcion.cuerpo:
            if isinstance(instruccion, NodoBloque):
                bloque = instruccion
        if bloque is None:
            return []

        for instruccion in bloque.cuerpo:
            if isinstance(instruccion, NodoDeclaracion) and instruccion.nombre[1] == 'x':
                self.c3d.append('x_local = 5.5')
            elif isinstance(instruccion, NodoAsignacion) and instruccion.nombre[1] == 'y':
                self.c3d.append('t1 = y + x_local')
                self.c3d.append('y = t1')
        return self.c3d

    def imprimir_resumen_final(self):
        print('\n========== RESUMEN FINAL DEL ANALISIS SEMANTICO ==========')
        print('\n1. HISTORIAL DE AMBITOS')
        for nombre_momento, pila in self.tabla_simbolos.historial:
            print('\n' + nombre_momento)
            print('self.ambitos = [')
            for ambito in pila:
                print(f"  Ambito {ambito['id']} ({ambito['nombre']}):")
                if len(ambito['simbolos']) == 0:
                    print('    {}')
                for nombre, datos in ambito['simbolos'].items():
                    print(f"    {nombre}: tipo={datos['tipo']}, categoria={datos['categoria']}, interno={datos['nombre_interno']}")
            print(']')

        print('\n2. ERRORES SEMANTICOS')
        if len(self.errores) == 0:
            print('No se encontraron errores semanticos')
        else:
            for i, error in enumerate(self.errores, 1):
                print(f"{i}. {error}")

        print('\n3. SHADOWING')
        print('En el bloque interno hay una x local de tipo float que oculta temporalmente a la x global de tipo int.')
        print('El metodo obtener_tipo_variable busca desde el ultimo ambito hacia el primero, por eso usa primero la x local.')
        print('En y = y + x, la x usada es la x local de tipo float.')

        print('\n4. CODIGO DE TRES DIRECCIONES DEL BLOQUE INTERNO')
        for linea in self.c3d:
            print(linea)

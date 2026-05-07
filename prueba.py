from lexico import *
from sintactico_ast import *
from semantico import *
import json

codigo_fuente = """
int x = 10;
void test(int a) {
    int y = a * 2;
    {
        float x = 5.5;
        y = y + x;
    }
    x = y + 1;
    escribir(z);
}
"""

def imprimir_ast(nodo):
    if isinstance(nodo, NodoPrograma):
        return {
            'Tipo': 'Programa',
            'Instrucciones': [imprimir_ast(i) for i in nodo.instrucciones]
        }
    if isinstance(nodo, NodoFuncion):
        return {
            'Tipo': 'Funcion',
            'Nombre': nodo.nombre[1],
            'Retorno': nodo.tipo[1],
            'Parametros': [imprimir_ast(p) for p in nodo.parametros],
            'Cuerpo': [imprimir_ast(c) for c in nodo.cuerpo]
        }
    if isinstance(nodo, NodoParametros):
        return {'Tipo': 'Parametro', 'Dato': nodo.tipo[1], 'Nombre': nodo.nombre[1]}
    if isinstance(nodo, NodoBloque):
        return {'Tipo': 'Bloque', 'Cuerpo': [imprimir_ast(c) for c in nodo.cuerpo]}
    if isinstance(nodo, NodoDeclaracion):
        return {
            'Tipo': 'Declaracion',
            'Dato': nodo.tipo[1],
            'Nombre': nodo.nombre[1],
            'Expresion': imprimir_ast(nodo.expresion) if nodo.expresion else None
        }
    if isinstance(nodo, NodoAsignacion):
        return {'Tipo': 'Asignacion', 'Nombre': nodo.nombre[1], 'Expresion': imprimir_ast(nodo.expresion)}
    if isinstance(nodo, NodoOperacion):
        return {
            'Tipo': 'Operacion',
            'Operador': nodo.operador[1],
            'Izquierda': imprimir_ast(nodo.izquierda),
            'Derecha': imprimir_ast(nodo.derecha)
        }
    if isinstance(nodo, NodoNumero):
        return {'Tipo': 'Numero', 'Valor': nodo.valor[1]}
    if isinstance(nodo, NodoIdentificador):
        return {'Tipo': 'Identificador', 'Nombre': nodo.nombre[1]}
    if isinstance(nodo, NodoPrint):
        return {'Tipo': 'Escribir', 'Expresiones': [imprimir_ast(e) for e in nodo.expresiones]}
    if isinstance(nodo, NodoString):
        return {'Tipo': 'String', 'Valor': nodo.valor[1]}
    return str(nodo)

print('-------- 1. CODIGO FUENTE -----')
print(codigo_fuente)

print('\n----------- 2. TOKENS GENERADOS -------')
tokens = identificar_tokens(codigo_fuente)
for token in tokens:
    print(token)

print('\n------------- 3. AST GENERADO -----------')
parser = Parser(tokens)
arbol = parser.parsear()
print(json.dumps(imprimir_ast(arbol), indent=2))

print('\n----------- 4. ANALISIS SEMANTICO -------------')
analizador = AnalizadorSemantico()
analizador.analizar(arbol)
analizador.generar_c3d_bloque_interno(arbol)
analizador.imprimir_resumen_final()

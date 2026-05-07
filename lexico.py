import re

# === Analisis Lexico ===
token_patron = {
    "KEYWORD": r'\b(int|float|void|return|inicio|fin|si|entonces|finsi|escribir)\b',
    "IDENTIFIER": r'\b[a-zA-Z_][a-zA-Z0-9_]*\b',
    "NUMBER": r'\b\d+(\.\d+)?\b',
    "STRING": r'"[^"]*"',
    "OPERATOR": r'(==|!=|>=|<=|[+\-*/=<>])',
    "DELIMITER": r'[(){};,]',
    "WHITESPACE": r'\s+',
}

def identificar_tokens(texto):
    patron_general = "|".join(f"(?P<{token}>{patron})" for token, patron in token_patron.items())
    patron_regex = re.compile(patron_general)

    tokens_encontrados = []
    posicion = 0

    for match in patron_regex.finditer(texto):
        if match.start() != posicion:
            caracter = texto[posicion:match.start()]
            if caracter.strip() != "":
                tokens_encontrados.append(("ERROR", caracter))

        for token, valor in match.groupdict().items():
            if valor is not None and token != "WHITESPACE":
                tokens_encontrados.append((token, valor))
        posicion = match.end()

    if posicion < len(texto):
        resto = texto[posicion:]
        if resto.strip() != "":
            tokens_encontrados.append(("ERROR", resto))

    return tokens_encontrados

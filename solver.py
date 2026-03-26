import urllib.request
from collections import Counter

def cargar_palabras():
    """Descarga un diccionario de palabras de 5 letras en inglés."""
    print("Descargando diccionario de palabras...")
    # Usamos una lista de palabras común para Wordle (sgb-words)
    url = "https://raw.githubusercontent.com/charlesreid1/five-letter-words/master/sgb-words.txt"
    try:
        respuesta = urllib.request.urlopen(url)
        palabras = respuesta.read().decode('utf-8').splitlines()
        # Filtramos por si acaso hay espacios o largos incorrectos
        return [p.lower() for p in palabras if len(p) == 5]
    except Exception as e:
        print(f"Error al descargar las palabras: {e}")
        return []

def calcular_pesos(palabras, factor_penalizacion=0.2):
    """
    Calcula la frecuencia de cada letra en la lista actual.
    Asigna un peso a cada palabra. Letras repetidas en la misma palabra
    se multiplican por el factor de penalización.
    """
    # 1. Contar frecuencias de todas las letras en el set actual
    conteo_letras = Counter()
    for palabra in palabras:
        conteo_letras.update(palabra)
        
    pesos_palabras = {}
    
    # 2. Asignar peso a cada palabra
    for palabra in palabras:
        peso_total = 0
        letras_vistas = set()
        
        for letra in palabra:
            if letra in letras_vistas:
                peso_total += conteo_letras[letra] * factor_penalizacion
            else:
                peso_total += conteo_letras[letra]
                letras_vistas.add(letra)
                
        pesos_palabras[palabra] = peso_total
        
    return pesos_palabras

def filtrar_palabras(palabras, intento, feedback):
    """
    Filtra la lista de palabras basándose en el intento y el feedback (G, Y, B).
    Maneja rigurosamente la lógica de las letras repetidas.
    """
    palabras_filtradas = []
    
    # Primero, contamos cuántas veces aparece OBLIGATORIAMENTE cada letra 
    # basándonos en los verdes (G) y amarillos (Y).
    conteos_requeridos = Counter()
    for i, (letra, estado) in enumerate(zip(intento, feedback)):
        if estado in ('G', 'Y'):
            conteos_requeridos[letra] += 1

    for candidato in palabras:
        es_valido = True
        conteo_candidato = Counter(candidato)

        for i, (letra_intento, estado) in enumerate(zip(intento, feedback)):
            # G: Verde - La letra tiene que estar en esta posición exacta
            if estado == 'G':
                if candidato[i] != letra_intento:
                    es_valido = False
                    break
            
            # Y: Amarillo - La letra está en la palabra, pero NO en esta posición
            elif estado == 'Y':
                if candidato[i] == letra_intento or letra_intento not in candidato:
                    es_valido = False
                    break
            
            # B: Negro/Gris - La lógica más compleja
            elif estado == 'B':
                if conteos_requeridos[letra_intento] > 0:
                    # Si la letra ya apareció como G o Y en otra parte del intento,
                    # significa que el candidato debe tener EXACTAMENTE esa cantidad de ocurrencias.
                    # Además, no puede tenerla en la posición actual.
                    if conteo_candidato[letra_intento] != conteos_requeridos[letra_intento] or candidato[i] == letra_intento:
                        es_valido = False
                        break
                else:
                    # Si no hay G o Y para esta letra, entonces no debe estar en absoluto en el candidato.
                    if letra_intento in candidato:
                        es_valido = False
                        break
                        
        if es_valido:
            palabras_filtradas.append(candidato)
            
    return palabras_filtradas

def jugar_wordle():
    palabras = cargar_palabras()
    if not palabras:
        return

    print("\n--- SOLVER DE WORDLE ---")
    print("Instrucciones de Feedback:")
    print("G = Verde (Letra correcta, posición correcta)")
    print("Y = Amarillo (Letra en la palabra, posición incorrecta)")
    print("B = Negro/Gris (Letra no está en la palabra)")
    print("Ejemplo de input: GYBBG\n")

    intento_num = 1
    # Factor de penalización empírico. 0.0 significa que la letra repetida no suma nada.
    factor_penalizacion = 0.0 

    while True:
        if not palabras:
            print("Me quedé sin palabras posibles. Revisá si el feedback ingresado fue correcto.")
            break
            
        pesos = calcular_pesos(palabras, factor_penalizacion)
        
        # Ordenamos las palabras por peso de mayor a menor
        palabras_ordenadas = sorted(pesos.keys(), key=lambda k: pesos[k], reverse=True)
        mejor_palabra = palabras_ordenadas[0]
        
        print(f"\n--- Intento {intento_num} ---")
        print(f"Palabras posibles restantes: {len(palabras)}")
        if len(palabras) <= 10:
            print(f"Opciones: {palabras_ordenadas}")
            
        print(f"Te recomiendo probar la palabra: >>> {mejor_palabra.upper()} <<<")
        
        feedback = input("Ingresá el feedback de Wordle (o 'salir' para terminar): ").strip().upper()
        
        if feedback == 'SALIR':
            break
        elif feedback == 'GGGGG':
            print(f"¡Excelente! Encontramos la palabra '{mejor_palabra.upper()}' en {intento_num} intentos.")
            break
        elif len(feedback) != 5 or any(c not in 'GYB' for c in feedback):
            print("Feedback inválido. Asegurate de ingresar exactamente 5 letras (G, Y o B).")
            continue
            
        palabras = filtrar_palabras(palabras, mejor_palabra, feedback)
        intento_num += 1

if __name__ == "__main__":
    jugar_wordle()
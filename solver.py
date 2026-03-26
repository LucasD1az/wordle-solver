import urllib.request
from collections import Counter
import math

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

def calcular_pesos_frecuencia(palabras, factor_penalizacion=0.2):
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

def calcular_pesos_entropia_letras(palabras, factor_penalizacion=0.0):
    """
    MÉTODO 2 (Tu propuesta): Basado en la entropía posicional de las letras.
    Calcula cuánta información nos da una letra en una posición específica.
    """
    total_palabras = len(palabras)
    if total_palabras <= 1: # Evitar división por cero si queda una palabra
        return {p: 1.0 for p in palabras}

    # 1. Contar frecuencias posicionales (letra L en posición i)
    # Ejemplo: conteos_posicionales[0]['a'] = 50 palabras empiezan con 'a'
    conteos_posicionales = [Counter() for _ in range(5)]
    for palabra in palabras:
        for i, letra in enumerate(palabra):
            conteos_posicionales[i][letra] += 1
            
    # 2. Precalcular entropía para cada letra en cada posición
    # Usamos un diccionario de diccionarios: entropias[pos][letra]
    entropias_posicionales = [{} for _ in range(5)]
    
    for i in range(5):
        for letra, conteo in conteos_posicionales[i].items():
            # Probabilidad de que la letra esté en esa posición (Verde)
            p_verde = conteo / total_palabras
            # Probabilidad de que NO esté en esa posición (Gris/Amarillo)
            p_no_verde = 1 - p_verde
            
            # Entropía de Shannon (información esperada en bits)
            # Manejamos los casos límite de probabilidad 0 o 1
            ent_v = p_verde * math.log2(1/p_verde) if p_verde > 0 else 0
            ent_nv = p_no_verde * math.log2(1/p_no_verde) if p_no_verde > 0 else 0
            
            entropias_posicionales[i][letra] = ent_v + ent_nv

    # 3. Asignar peso a cada palabra sumando entropías posicionales
    pesos_palabras = {}
    for palabra in palabras:
        peso_total = 0
        letras_vistas = set()
        
        for i, letra in enumerate(palabra):
            if letra in letras_vistas:
                # Penalización por letra repetida
                peso_total += entropias_posicionales[i][letra] * factor_penalizacion
            else:
                peso_total += entropias_posicionales[i][letra]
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
    palabras_originales = cargar_palabras()
    if not palabras_originales:
        return
    palabras = palabras_originales[:]

    print("\n--- SOLVER DE WORDLE MEJORADO ---")
    print("Elegí el método de cálculo de pesos:")
    print("1. Frecuencia Simple (Tu original)")
    print("2. Entropía de Letras Posicional (Tu propuesta)")
    
    while True:
        opcion = input("Ingresá 1 o 2: ").strip()
        if opcion in ('1', '2'):
            break
        print("Opción inválida.")

    print("\nInstrucciones de Feedback (Ej: GYBBG):")
    print("G=Verde, Y=Amarillo, B=Gris\n")

    intento_num = 1
    # Usamos penalización 0.0 por defecto para maximizar información nueva
    factor_penalizacion = 0.0 

    while True:
        if not palabras:
            print("Me quedé sin palabras posibles.")
            break
            
        # Elegimos la función de pesado según la opción
        if opcion == '1':
            pesos = calcular_pesos_frecuencia(palabras, factor_penalizacion)
        else:
            pesos = calcular_pesos_entropia_letras(palabras, factor_penalizacion)
        
        # Ordenamos y sugerimos
        palabras_ordenadas = sorted(pesos.keys(), key=lambda k: pesos[k], reverse=True)
        mejor_palabra = palabras_ordenadas[0]
        
        print(f"\n--- Intento {intento_num} ---")
        print(f"Palabras posibles restantes: {len(palabras)}")
        if len(palabras) <= 10:
            print(f"Opciones: {palabras_ordenadas}")
            
        print(f"Te recomiendo probar: >>> {mejor_palabra.upper()} <<<")
        if opcion == '2' and len(palabras) > 1:
             print(f"(Entropía esperada: {pesos[mejor_palabra]:.4f} bits)")
        
        feedback = input("Ingresá el feedback (o 'salir'): ").strip().upper()
        
        if feedback == 'SALIR': break
        elif feedback == 'GGGGG':
            print(f"¡Excelente! Encontramos '{mejor_palabra.upper()}' en {intento_num} intentos.")
            break
        elif len(feedback) != 5 or any(c not in 'GYB' for c in feedback):
            print("Feedback inválido.")
            continue
            
        palabras = filtrar_palabras(palabras, mejor_palabra, feedback)
        intento_num += 1

if __name__ == "__main__":
    jugar_wordle()
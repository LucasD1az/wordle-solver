import time
from collections import Counter

# Importamos las funciones de tu archivo solver.py
from solver import cargar_palabras, calcular_pesos, filtrar_palabras

def generar_feedback(intento, secreta):
    """
    Compara el intento con la palabra secreta y devuelve el string de feedback (G, Y, B).
    """
    feedback = ['B'] * 5
    letras_secreta = list(secreta)
    
    # Primera pasada: Buscar las coincidencias exactas (Verdes / G)
    for i in range(5):
        if intento[i] == secreta[i]:
            feedback[i] = 'G'
            letras_secreta[i] = None # Anulamos la letra para no contarla de nuevo
            
    # Segunda pasada: Buscar coincidencias de letra pero no de posición (Amarillos / Y)
    for i in range(5):
        if feedback[i] == 'B' and intento[i] in letras_secreta:
            feedback[i] = 'Y'
            # Removemos la primera ocurrencia disponible de esa letra
            letras_secreta[letras_secreta.index(intento[i])] = None 
            
    return "".join(feedback)

def simular_juego(palabra_secreta, lista_palabras, factor_penalizacion=0.0):
    """
    Juega una partida de Wordle automáticamente de principio a fin.
    Devuelve la cantidad de intentos que le tomó adivinar la palabra secreta.
    """
    # Trabajamos sobre una copia de la lista para no modificar la original
    palabras_posibles = lista_palabras[:] 
    intentos = 0
    
    while True:
        intentos += 1
        pesos = calcular_pesos(palabras_posibles, factor_penalizacion)
        
        # Obtenemos la palabra con el mayor peso (es más rápido que ordenar toda la lista)
        mejor_palabra = max(pesos, key=pesos.get) 
        
        if mejor_palabra == palabra_secreta:
            return intentos
            
        feedback = generar_feedback(mejor_palabra, palabra_secreta)
        palabras_posibles = filtrar_palabras(palabras_posibles, mejor_palabra, feedback)

def ejecutar_benchmark():
    palabras = cargar_palabras()
    if not palabras:
        print("No se pudieron cargar las palabras para el test.")
        return

    total_palabras = len(palabras)
    print(f"\nIniciando testeo con las {total_palabras} palabras del dataset...")
    print("Esto requiere bastante procesamiento, armate de paciencia...\n")
    
    distribucion = Counter()
    tiempo_inicio = time.time()
    
    # Iteramos sobre cada palabra como si fuera la solución final
    for i, secreta in enumerate(palabras, 1):
        intentos = simular_juego(secreta, palabras)
        distribucion[intentos] += 1
        
        # Un pequeño log para ver que el script no se colgó
        if i % 500 == 0:
            print(f"Progreso: {i} / {total_palabras} palabras procesadas...")
            
    tiempo_fin = time.time()
    
    # --- RESULTADOS ---
    print("\n" + "="*30)
    print("   RESULTADOS DEL BENCHMARK   ")
    print("="*30)
    print(f"Tiempo total de ejecución: {tiempo_fin - tiempo_inicio:.2f} segundos\n")
    
    print("Distribución de intentos:")
    total_ganadas_en_6 = 0
    
    # Imprimimos de forma ordenada desde 1 intento en adelante
    for intentos in sorted(distribucion.keys()):
        cantidad = distribucion[intentos]
        porcentaje = (cantidad / total_palabras) * 100
        print(f"  {intentos} intentos: {cantidad} palabras ({porcentaje:.2f}%)")
        
        if intentos <= 6:
            total_ganadas_en_6 += cantidad
            
    win_rate = (total_ganadas_en_6 / total_palabras) * 100
    palabras_falladas = total_palabras - total_ganadas_en_6
    
    print("-" * 30)
    print(f"Tasa de victoria (<= 6 intentos): {win_rate:.2f}%")
    print(f"Palabras falladas (> 6 intentos): {palabras_falladas}")
    print("=" * 30)
    
if __name__ == "__main__":
    ejecutar_benchmark()
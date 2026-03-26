import time
from collections import Counter

# Importamos las funciones actualizadas de tu archivo solver.py
from solver import (
    cargar_palabras, 
    calcular_pesos_frecuencia, 
    calcular_pesos_entropia_letras, 
    filtrar_palabras
)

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
            letras_secreta[i] = None 
            
    # Segunda pasada: Buscar coincidencias de letra pero no de posición (Amarillos / Y)
    for i in range(5):
        if feedback[i] == 'B' and intento[i] in letras_secreta:
            feedback[i] = 'Y'
            letras_secreta[letras_secreta.index(intento[i])] = None 
            
    return "".join(feedback)

def simular_juego(palabra_secreta, lista_palabras, metodo, factor_penalizacion=0.0):
    """
    Juega una partida automáticamente. Usa el método 1 o 2 para calcular los pesos.
    """
    palabras_posibles = lista_palabras[:] 
    intentos = 0
    
    while True:
        intentos += 1
        
        # Calculamos pesos según el método elegido
        if metodo == '1':
            pesos = calcular_pesos_frecuencia(palabras_posibles, factor_penalizacion)
        else:
            pesos = calcular_pesos_entropia_letras(palabras_posibles, factor_penalizacion)
        
        # Obtenemos la palabra con el mayor peso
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

    print("\n--- BENCHMARK DE WORDLE ---")
    print("Elegí el método a testear:")
    print("1. Frecuencia Simple")
    print("2. Entropía de Letras Posicional")
    
    while True:
        opcion = input("Ingresá 1 o 2: ").strip()
        if opcion in ('1', '2'):
            break
        print("Opción inválida.")

    total_palabras = len(palabras)
    nombre_metodo = "Frecuencia Simple" if opcion == '1' else "Entropía Posicional"
    
    print(f"\nIniciando testeo con el método: {nombre_metodo}")
    print(f"Procesando {total_palabras} palabras. Armate de paciencia...\n")
    
    distribucion = Counter()
    tiempo_inicio = time.time()
    
    # Iteramos sobre cada palabra como si fuera la solución final
    for i, secreta in enumerate(palabras, 1):
        intentos = simular_juego(secreta, palabras, metodo=opcion)
        distribucion[intentos] += 1
        
        # Un pequeño log para ver que el script no se colgó
        if i % 500 == 0:
            print(f"Progreso: {i} / {total_palabras} palabras procesadas...")
            
    tiempo_fin = time.time()
    
    # --- RESULTADOS ---
    print("\n" + "="*35)
    print(f" RESULTADOS: {nombre_metodo.upper()} ")
    print("="*35)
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
    promedio_intentos = sum(k * v for k, v in distribucion.items()) / total_palabras
    
    print("-" * 35)
    print(f"Promedio de intentos: {promedio_intentos:.3f}")
    print(f"Tasa de victoria (<= 6): {win_rate:.2f}%")
    print(f"Palabras falladas (> 6): {palabras_falladas}")
    print("=" * 35)
    
if __name__ == "__main__":
    ejecutar_benchmark()
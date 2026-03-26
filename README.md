# Wordle Solver & Benchmark

Wordle no es solo un juego de palabras; en el fondo, es un problema fascinante de teoría de la información. Este proyecto busca resolverlo de la forma más eficiente posible, navegando esa transición entre el desorden total (un diccionario de miles de palabras posibles) y el orden absoluto (la palabra correcta) mediante heurísticas de frecuencia, penalización y filtrado iterativo.

Este repositorio contiene un algoritmo capaz de jugar a Wordle sugiriendo la mejor palabra en cada paso, además de un entorno de simulación para poner a prueba su rendimiento contra el diccionario entero.

## ¿Qué hay en este repo?

El proyecto se divide en dos scripts principales, escritos íntegramente con librerías estándar de Python (cero dependencias externas):

1. **`solver.py`**: El asistente interactivo. Calcula la distribución de frecuencias de las letras en el conjunto de palabras restantes y asigna un "peso" a cada candidato. Penaliza las letras repetidas para maximizar la cantidad de información nueva (entropía) que descubrimos en los primeros intentos.
2. **`tester.py`**: El simulador de estrés. Ejecuta el solver de manera automática contra todas las palabras del diccionario (funciona como el "juez" de Wordle, generando el feedback verde/amarillo/gris) y nos devuelve la distribución estadística de cuántos intentos le toma al algoritmo ganar.

## ¿Cómo funciona la heurística?

A diferencia de un abordaje de fuerza bruta, el solver toma decisiones basándose en la información disponible en cada turno:
* **Conteo Dinámico**: Las frecuencias de las letras no son estáticas; se recalculan en cada intento utilizando *únicamente* el universo de palabras que sobrevivieron al filtro anterior.
* **Manejo Estricto del Feedback**: Implementa una lógica rigurosa para procesar las letras grises ('B') cuando hay letras repetidas involucradas, un caso límite donde muchos algoritmos simples fallan.
* **Maximización de Información**: A través de un factor de penalización ajustable, el algoritmo prefiere probar palabras con letras únicas para reducir el espacio de búsqueda lo más rápido posible.

## Uso

Para usar el asistente interactivo en tus partidas diarias de Wordle:

```bash
python solver.py
```

El script te sugerirá la mejor palabra. Luego, simplemente ingresás el feedback que te dio el juego usando `G` (Verde), `Y` (Amarillo) y `B` (Gris/Negro). Ejemplo: `GYBBG`.

Para correr el benchmark y ver la distribución estadística de aciertos del algoritmo:

```bash
python tester.py
```

(Nota: El benchmark evalúa miles de partidas completas, por lo que puede tomar unos minutos dependiendo de tu procesador).

Un resultado obtenido del benchmark fue:

```bash
==============================
   RESULTADOS DEL BENCHMARK
==============================
Tiempo total de ejecución: 99.12 segundos

Distribución de intentos:
  1 intentos: 1 palabras (0.02%)
  2 intentos: 143 palabras (2.48%)
  3 intentos: 1409 palabras (24.47%)
  4 intentos: 2226 palabras (38.67%)
  5 intentos: 1122 palabras (19.49%)
  6 intentos: 469 palabras (8.15%)
  7 intentos: 208 palabras (3.61%)
  8 intentos: 102 palabras (1.77%)
  9 intentos: 47 palabras (0.82%)
  10 intentos: 22 palabras (0.38%)
  11 intentos: 6 palabras (0.10%)
  12 intentos: 2 palabras (0.03%)
------------------------------
Tasa de victoria (<= 6 intentos): 93.28%
Palabras falladas (> 6 intentos): 387
==============================
```


# Wordle Solver & Benchmark

Wordle no es solo un juego de palabras; en el fondo, es un problema fascinante de teoría de la información. Este proyecto busca resolverlo de la forma más eficiente posible, navegando esa transición entre el desorden total (un diccionario de miles de palabras posibles) y el orden absoluto (la palabra correcta). 

Este repositorio contiene un algoritmo capaz de jugar a Wordle sugiriendo la mejor palabra en cada paso, además de un entorno de simulación para poner a prueba su rendimiento estadístico contra el diccionario entero.

## ¿Qué hay en este repo?

El proyecto se divide en dos scripts principales, escritos íntegramente con librerías estándar de Python (cero dependencias externas):

1. **`solver.py`**: El asistente interactivo. Implementa dos motores de resolución distintos (Frecuencia y Entropía) para calcular el "peso" de cada candidato y sugerir la jugada óptima. 
2. **`tester.py`**: El simulador de estrés. Ejecuta el solver de manera automática contra todas las palabras del diccionario (funciona como el "juez" de Wordle, generando el feedback verde/amarillo/gris) y nos devuelve la distribución de cuántos intentos le toma al algoritmo ganar según el método elegido.

## ¿Cómo funcionan las heurísticas?

A diferencia de un abordaje de fuerza bruta, el solver toma decisiones basándose en la información disponible en cada turno, recalculando todo dinámicamente utilizando *únicamente* el universo de palabras que sobrevivieron al filtro anterior. El código maneja de forma estricta las letras grises ('B') cuando hay letras repetidas involucradas, un caso límite donde muchos algoritmos simples fallan.

Al ejecutar el programa, podés elegir entre dos métodos de evaluación:

### Método 1: Frecuencia Simple
Calcula la distribución de frecuencias de las letras en el conjunto de palabras restantes. Asigna un mayor peso a las palabras que contienen las letras más comunes en ese subconjunto, penalizando las letras repetidas para explorar más el abecedario.

### Método 2: Entropía Posicional de Letras (Teoría de la Información)
En lugar de buscar la letra más común, busca la letra que nos dé la mayor cantidad de *información esperada* (medida en bits). El objetivo es encontrar palabras que dividan el espacio de búsqueda lo más cerca posible de la mitad.

Para cada letra en cada posición, calculamos la entropía de Shannon ($E$) asumiendo un escenario binario (la letra está en esa posición, o no lo está):

$$E = p \log_2\left(\frac{1}{p}\right) + (1-p) \log_2\left(\frac{1}{1-p}\right)$$

Donde $p$ es la probabilidad de que la letra sea Verde (es decir, la cantidad de palabras restantes que tienen esa letra en esa posición exacta dividida por el total de palabras restantes). 

* Si $p=1$ (la letra está en todas las palabras), la entropía es 0 bits: no aprendemos nada nuevo al probarla.
* Si $p=0.5$ (la letra está exactamente en la mitad de las palabras), la entropía es máxima: al probarla, sin importar el color que devuelva, eliminamos la mitad del diccionario de un plumazo.

El peso final de la palabra es la suma de las entropías posicionales de sus 5 letras.

## Uso

Para usar el asistente interactivo en tus partidas diarias de Wordle:

```bash
python solver.py
```

El script te preguntará qué método usar y luego te sugerirá la mejor palabra. Luego, simplemente ingresás el feedback que te dio el juego usando `G` (Verde), `Y` (Amarillo) y `B` (Gris/Negro). Ejemplo: `GYBBG`.

Para correr el benchmark y ver la distribución estadística de aciertos de cada algoritmo:

```bash
python tester.py
```

(Nota: El benchmark evalúa miles de partidas completas, por lo que puede tomar unos minutos dependiendo de tu procesador).

# Resultados del Benchmark

Al enfrentar al algoritmo contra todo el diccionario de palabras de 5 letras, obtuvimos los siguientes rendimientos:

## Frecuencia Simple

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

## Entropía posicional

```bash
===================================
 RESULTADOS: ENTROPÍA POSICIONAL 
===================================
Tiempo total de ejecución: 131.14 segundos

Distribución de intentos:
  1 intentos: 1 palabras (0.02%)
  2 intentos: 174 palabras (3.02%)
  3 intentos: 1392 palabras (24.18%)
  4 intentos: 2250 palabras (39.08%)
  5 intentos: 1135 palabras (19.72%)
  6 intentos: 468 palabras (8.13%)
  7 intentos: 188 palabras (3.27%)
  8 intentos: 87 palabras (1.51%)
  9 intentos: 39 palabras (0.68%)
  10 intentos: 13 palabras (0.23%)
  11 intentos: 6 palabras (0.10%)
  12 intentos: 3 palabras (0.05%)
  13 intentos: 1 palabras (0.02%)
-----------------------------------
Promedio de intentos: 4.276
Tasa de victoria (<= 6): 94.15%
Palabras falladas (> 6): 337
===================================
```

## Comparación de resultados

Con la entropía posicional, sube la tasa de victoria a 94.15% y, lo más importante, salva 50 palabras que con el algoritmo frecuentista se escapaban (bajando las fallas de 387 a 337). El costo computacional es un poco mayor (131 vs 99 segundos) porque el cálculo logarítmico es más pesado, pero la eficiencia matemática por intento es claramente superior. 

En cuanto a la distribución, la entropía logra bastantes más aciertos en el intento 2 (174 vs 143) y en el 4 (2250 vs 2226), y redujo la "cola larga" de los intentos 7, 8 y 9, además de reducir el acumulado de palabras adivinadas para todos los casos con 9 o menos intentos. Esto pasa porque el método extrae tanta información del tablero en las primeras jugadas, que para los turnos intermedios la lista de opciones ya es menor.

## Conclusión: ¿Por qué la Entropía gana?

Aunque el motor de entropía posicional tiene un mayor costo computacional (131s vs 99s), su eficiencia matemática reduce las fallas y aumenta el win-rate.

Esto se debe a que la frecuencia simple tiende a caer en la "trampa de la popularidad": prioriza letras muy comunes que, al confirmarse, no siempre ayudan a descartar opciones (llevando a cuellos de botella clásicos como tener el patrón `_ATCH` y gastar intentos adivinando a ciegas). La entropía, por el contrario, no busca la letra famosa, sino la que divida el universo de palabras restantes lo más parecido posible a un 50/50. Al elegir palabras que maximizan la incertidumbre resuelta en cada turno, el diccionario de posibles respuestas colapsa drásticamente en los primeros intentos, dejando un margen de error mínimo para el final del tablero.
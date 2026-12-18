# ProyectoFINAL-UNAL
Proyecto final clase de programacion UNAL

# Simulador de una reacción química de primer orden en un reactor agitado

Proyecto final de **Programación de Computadores**, Universidad Nacional de Colombia, 2026-II. Grupo 3.

| Integrante | Carrera | Parte del modelo |
|---|---|---|
| Gil Ballén, Tatiana Paola | Ingeniería Química | Ley de velocidad, vida media y efecto de la temperatura sobre k |
| Laiton Salamanca, Martín David | Ingeniería Mecánica | Volumen del reactor y tiempo de residencia con flujo de entrada |
| González Jaramillo, Taliana | Ingeniería Eléctrica | Calefactor controlado por termostato |

## Cómo ejecutar

El programa es el notebook `code/simulador_reactor.ipynb`. Usa solo Python estándar (`math`) y no hay que instalar nada.

- **Google Colab:** *Archivo → Subir notebook*, elegir `simulador_reactor.ipynb` y luego *Entorno de ejecución → Ejecutar todo*.
- **Jupyter local:** `jupyter notebook code/simulador_reactor.ipynb` y luego *Run → Run All Cells*.
- **Terminal:** `python3 code/simulador_reactor.py`. Es el mismo código, en formato de celdas `# %%`.

`code/simulador_reactor_con_resultados.ipynb` es una copia ya ejecutada, con las salidas de todas las pruebas y una sesión completa del menú (demo A y B, tabla, alertas, resumen y comparación). Sirve para revisar los resultados sin ejecutar nada.

Al ejecutar todo, cada celda de prueba imprime `OK` o `ERROR`, `probar()` muestra el total y la última celda abre el menú. La guía detallada, con problemas comunes, está en [`guia_de_ejecucion/guia_ejecucion.md`](guia_de_ejecucion/guia_ejecucion.md).

> El `.ipynb` se genera a partir del `.py` con `python3 construir_notebook.py`, desde la carpeta `code/`, para que los dos archivos nunca se desincronicen. Si se edita el código, se edita el `.py` y se regenera el notebook.

## Qué modela

Un reactivo se descompone dentro de un tanque agitado (mezcla perfecta). La velocidad de reacción es proporcional a la concentración, así que se trata de una **reacción de primer orden**. Esa velocidad depende de la temperatura, que mantiene un **calefactor con termostato**. El tanque puede trabajar **por lotes** (sin flujo) o con **flujo de entrada**, que trae reactivo fresco.

El programa calcula:
- la constante k a partir de dos mediciones;
- la vida media;
- el tiempo para llegar a un porcentaje objetivo.

Además, simula paso a paso la concentración y la temperatura, emite alertas, resume los resultados y compara dos escenarios.

## Ecuaciones

| Parte | Ecuación | Unidades |
|---|---|---|
| Modelo base (enunciado) | dC/dt = −k·C | C [mol/L], t [min], k [1/min] |
| Vida media | t½ = ln 2 / k | min |
| k a partir de dos mediciones | k = ln(C₁/C₂) / (t₂ − t₁) | 1/min |
| Tiempo hasta p % de C₀ | t = ln(100/p) / k | min |
| Efecto de la temperatura (Química) | k(T) = k_ref · 2^((T − T_ref)/10) | 1/min |
| Tiempo de residencia (Mecánica) | τ = V / Q | min |
| Balance con flujo (Mecánica) | dC/dt = (Q/V)·(C_ent − C) − k(T)·C | mol/(L·min) |
| Termostato (Eléctrica) | encendido = T < T_obj | — |
| Balance de energía (Eléctrica) | dT/dt = 60·(P·encendido − UA·(T − T_amb)) / (ρ·V·c_p) | °C/min |
| Método de Euler | C ← C + Δt·dC/dt,  T ← T + Δt·dT/dt | — |
| Solución exacta sin flujo | C = C₀ · e^(−Σ k·Δt) | mol/L |

### Cambios al modelo base y su justificación

1. **Término de flujo.** El enunciado pide el tiempo de residencia "cuando hay flujo de entrada". Para que el flujo afecte la concentración se usa el balance de materia de un tanque agitado con entrada y salida iguales. Con Q = 0 el término desaparece y queda exactamente el modelo base dC/dt = −kC. Se escribe Q/V en lugar de 1/τ para que el caso por lotes no divida por cero.
2. **Ecuación de la temperatura.** El termostato solo tiene sentido si la temperatura cambia. Se usa el balance de energía más simple: el calefactor aporta P, el tanque pierde UA·(T − T_amb) hacia el ambiente y la capacidad térmica es la del agua (ρ = 1 kg/L, c_p = 4186 J/(kg·°C)). El factor 60 convierte W = J/s a J/min. Sin el término de pérdida, el reactor nunca se enfriaría y el termostato no volvería a encenderse.
3. **Regla de ×2 cada 10 °C.** Es la regla que da el enunciado. Es una aproximación de la ecuación de Arrhenius, k = A·e^(−Ea/RT), válida en rangos moderados de temperatura cerca de la ambiente.

### Supuestos

- Fase líquida acuosa, por eso las temperaturas van de 0 a 100 °C.
- Mezcla perfecta: C y T son iguales en todo el tanque.
- El calor de reacción es despreciable (solución diluida).
- La alimentación entra a la temperatura del reactor.
- Con flujo, el volumen es constante (caudal de entrada = caudal de salida).

### Cómo se comprueba que los resultados son razonables

- **Solución exacta:** sin flujo, la ecuación tiene solución exacta C₀·e^(−∫k dt) incluso cuando T cambia. El programa acumula ∫k dt durante la simulación y en el resumen muestra el error del método de Euler frente a esa solución (≈ 1 % con Δt = 0.1 min).
- **Estabilidad:** el Δt se valida para que Δt·(k_max + Q/V + 60·UA/(ρVc_p)) < 1. Así Euler no produce concentraciones negativas ni temperaturas oscilantes.
- **Casos de resultado conocido:** `probar()` comprueba, por ejemplo, que con flujo la concentración se estabiliza en C_ent/(1 + kτ), el valor teórico del estado estacionario.

## Metodología (slide 04)

1. **Análisis del problema.** Conocido: la ley de velocidad, la regla de temperatura y el termostato. Desconocido: la evolución de C y T, cuándo se llega a la meta y la vida media. Condición: C no puede bajar de cero y T debe quedar por debajo del máximo seguro.
2. **Especificación.**
   - Entradas: C₀, k (o dos mediciones), T_ref, % objetivo, V, Q, C_ent, temperaturas, P, UA, Δt y el límite de pasos, cada una con sus unidades y rango.
   - Salidas: tabla, alertas, resumen y comparación.
   - Condiciones: parada por meta o por límite de pasos.
3. **Diseño.** El problema se divide en funciones pequeñas de una sola tarea, agrupadas por carrera (ver la matriz de abajo). `calcular_paso` las une.
4. **Prueba del algoritmo.** Tablas de traza a mano, en las guías de estudio, y casos de resultado conocido.
5. **Codificación.** Notebook con una función por celda.
6. **Prueba y verificación.** Cada función tiene su prueba debajo y `probar()` ejecuta 13 casos.

## Ejemplo de salida (escenario demo B: lote de 20 L calentado de 20 a 35 °C)

```
Paso	t [min]	C [mol/L]	C/C0 [%]	T [°C]	Calefactor
0	0.0	1.0	100.0	20.0	ON
30	3.0	0.8842	88.4	24.26	ON
60	6.0	0.7498	75.0	28.42	ON
90	9.0	0.6019	60.2	32.5	ON
120	12.0	0.4524	45.2	35.06	OFF
150	15.0	0.3342	33.4	35.02	OFF
180	18.0	0.2469	24.7	35.13	ON
210	21.0	0.1824	18.2	35.09	OFF
240	24.0	0.1347	13.5	35.05	OFF
270	27.0	0.0995	10.0	35.02	OFF

Paso 0 (t = 0.0 min, T = 20.0 °C): AVISO: reactor frío, la reacción va lenta
Paso 72 (t = 7.2 min, T = 30.06 °C): NORMAL
Paso 270 (t = 27.0 min, T = 35.02 °C): META: se alcanzó la concentración objetivo
Pasos en peligro por temperatura: 0

=========== RESUMEN ===========
Motivo de parada: Se alcanzó la concentración objetivo
Paso de parada: 270  (t = 27.0 min)
Concentración [mol/L]: inicial 1.0, final 0.0995, máxima 1.0, mínima 0.0995
Temperatura [°C]: final 35.02, máxima 35.13, mínima 20.0
--- Química ---
k a 25.0 °C: 0.05 1/min; k a 35.0 °C: 0.1 1/min
Vida media a 35.0 °C: 6.93 min
Tiempo teórico hasta 10.0 % a 35.0 °C constantes: 23.03 min
Verificación: C exacta 0.1006 mol/L; error del método de Euler 1.044 %
--- Mecánica ---
Volumen 20.0 L, sin flujo: reactor por lotes (no hay tiempo de residencia).
--- Eléctrica ---
Calefactor encendido 122 de 271 pasos (45.0 % del tiempo)
===============================
```

La meta se alcanza en 27.0 min y no en los 23.03 min teóricos porque durante los primeros ~11 min el reactor todavía se está calentando y k es menor que a 35 °C.

Comparación de los demos A (25 °C) y B (35 °C):

```
Indicador		Escenario A		Escenario B
T objetivo [°C]		25.0		35.0
k a T obj [1/min]		0.05		0.1
Vida media [min]		13.86		6.93
Pasos simulados		463		270
Tiempo final [min]		46.3		27.0
Conclusión: el escenario B llega primero a la meta.
```

## Matriz de requisitos

| Requisito del enunciado | Dónde se cumple |
|---|---|
| Menú 1. Definir el sistema (parámetros, unidades, validación) | `definir_sistema`, `pedir_numero` |
| Menú 2. Simular hasta la condición de parada o el límite de pasos | `simular`, `calcular_paso` |
| Menú 3. Tabla cada cierto número de pasos | `mostrar_tabla` |
| Menú 4. Alertas por umbrales | `evaluar_alerta`, `mostrar_alertas` |
| Menú 5. Resumen (máximo, mínimo, paso de parada y valor final) | `mostrar_resumen`, `calcular_maximo`, `calcular_minimo` |
| Menú 6. Guardar dos escenarios y compararlos | `gestionar_escenarios`, `comparar_escenarios` |
| Menú 7. Salir | `main` |
| RT1. ≥ 5 funciones con un comentario de entrada y salida | 33 funciones, todas con firma y descripción de parámetros |
| RT2. `texto.replace('.', '', 1).isdigit()` y rango | `es_numero_valido`, `pedir_numero` |
| RT3. `while` con condición de parada y límite de pasos | `simular`: `while estado["c"] > c_meta and paso < parametros["max_pasos"]` |
| RT4. `for` con `range` para la tabla, y máximo, mínimo y valor final | `mostrar_tabla`, `calcular_maximo`, `calcular_minimo`, `mostrar_resumen` |
| RT5. `if/elif/else` y operador ternario | `evaluar_alerta`; ternarios en `valor_absoluto`, `calcular_cambio_temperatura`, `mostrar_tabla`, `simular`, `comparar_escenarios` |
| RT6. Listas o diccionarios para los escenarios | `resultado` (diccionario de listas) y `escenarios = {"A": ..., "B": ...}` |
| RT7. Menú robusto ante opciones inválidas | `main` (rama `else`) y `pedir_numero` |
| RT8. `probar()` con ≥ 5 casos OK/ERROR | `probar` (13 casos) más 46 pruebas debajo de las funciones |
| RT9. README | este archivo |
| RT10. Commits de los tres integrantes | según el reparto de abajo |

## Construcciones de Python usadas

Solo lo visto en los slides 04 a 10, más lo que el enunciado exige:
- `def` y `return`;
- `if/elif/else`, el ternario y `and/or/not`;
- `while`, que se detiene por su condición, sin `break`;
- `for` con `range` o sobre listas, con contadores y acumuladores;
- `print` con `sep`;
- `input`, `float`, `int`, `round`, `len` y `str`;
- `import math`.

Las listas (`append`, índices) y los diccionarios (acceso por clave) se usan porque los pide el RT6. El máximo, el mínimo y el valor absoluto se programan a mano con `for` y con el ternario, en lugar de usar `max`, `min` y `abs`.

## Uso de herramientas de IA

Usamos un asistente de IA para escribir y revisar el código, proponer casos de prueba y redactar este README. El grupo ejecutó y probó el programa, y cada integrante estudió el código de su parte y del programa común para poder explicar cada línea.

## Reparto del trabajo por integrante

**Entrega 1 (funciones y pruebas):**
- Tatiana: funciones de Química y sus pruebas.
- Martín: funciones de Mecánica y utilidades de prueba.
- Taliana: funciones de Eléctrica y validación (`es_numero_valido`).

**Entrega 2 (programa completo, roles rotados):**

| Integrante | Rol | Funciones |
|---|---|---|
| Tatiana | Ciclos | `simular`, `mostrar_tabla`, `calcular_paso` |
| Martín | Entrada, menú, alarmas, resumen y pruebas | `pedir_numero`, `definir_sistema`, `main`, `evaluar_alerta`, `mostrar_resumen`, `probar` |
| Taliana | Cálculo | `calcular_paso_maximo`, `comparar_escenarios`, `gestionar_escenarios`, `calcular_maximo`/`minimo`, README |

# %% [markdown]
# # Simulador de una reacción química de primer orden en un reactor agitado
#
# **Programación de Computadores — Proyecto final, Grupo 3 (2026-II)**
#
# | Integrante | Carrera | Parte del modelo |
# |---|---|---|
# | Gil Ballén, Tatiana Paola | Ingeniería Química | Ley de velocidad, vida media y efecto de la temperatura sobre k |
# | Laiton Salamanca, Martín David | Ingeniería Mecánica | Volumen del reactor y tiempo de residencia con flujo de entrada |
# | González Jaramillo, Taliana | Ingeniería Eléctrica | Calefactor controlado por termostato |
#
# Cada función está en su propia celda y su prueba va justo debajo.
# Ejecute todas las celdas en orden; la última abre el menú.

# %% [markdown]
# ## Metodología
#
# **1. Análisis del problema.** Un reactivo se descompone dentro de un tanque
# agitado. Su concentración baja más rápido cuanto más reactivo queda
# (reacción de primer orden) y cuanto más caliente está el tanque. Un
# calefactor con termostato mantiene la temperatura y, si hay flujo de
# entrada, llega reactivo fresco al tanque.
#
# **2. Especificación.**
#
# - *Entradas:* concentración inicial C0 [mol/L], constante k [1/min] a una
#   temperatura de referencia [°C] (o dos mediciones para calcularla),
#   porcentaje objetivo [%], volumen V [L], caudal Q [L/min], concentración
#   de entrada [mol/L], temperaturas inicial, objetivo, ambiente y máxima [°C],
#   potencia del calefactor [W], coeficiente de pérdidas UA [W/°C],
#   paso de tiempo Δt [min] y límite de pasos.
# - *Salidas:* tabla de la concentración y la temperatura en el tiempo,
#   alertas, resumen (máximo, mínimo, paso de parada y valor final), vida
#   media, tiempo para llegar al objetivo y comparación de dos escenarios.
# - *Condiciones:* la simulación se detiene cuando C llega al porcentaje
#   objetivo o cuando se alcanza el límite de pasos.
#
# **3. Modelo.** En cada paso de tiempo Δt:
#
# - k(T) = k_ref · 2^((T − T_ref)/10)  (k se duplica cada 10 °C)
# - dC/dt = (Q/V)·(C_ent − C) − k·C   (con Q = 0 queda dC/dt = −k·C)
# - dT/dt = 60·(P·encendido − UA·(T − T_amb)) / (ρ·V·c_p)
# - C ← C + Δt·dC/dt  y  T ← T + Δt·dT/dt  (método de Euler)
#
# **4. Prueba.** Cada función se prueba con resultados conocidos y, al
# final, `probar()` ejecuta todas las pruebas.

# %%
import math

# Constantes físicas del modelo (globales: solo se leen, nunca se cambian)
CALOR_ESPECIFICO_AGUA = 4186.0   # J/(kg·°C)
DENSIDAD_AGUA = 1.0              # kg/L
SEGUNDOS_POR_MINUTO = 60.0       # s/min
MARGEN_TEMPERATURA = 5.0         # °C por debajo del objetivo para avisar "reactor frío"

# Mensajes de alerta y motivos de parada (se escriben una sola vez para compararlos sin errores)
ALERTA_PELIGRO = "PELIGRO: temperatura por encima del máximo seguro"
ALERTA_META = "META: se alcanzó la concentración objetivo"
ALERTA_FRIO = "AVISO: reactor frío, la reacción va lenta"
ALERTA_NORMAL = "NORMAL"
MOTIVO_META = "Se alcanzó la concentración objetivo"
MOTIVO_LIMITE = "Se alcanzó el límite de pasos"

# %% [markdown]
# ## Utilidades para las pruebas

# %%
# valor_absoluto : R -> R,  x ↦ |x|
#   x := número real
#   Devuelve: x si x >= 0; -x si x < 0
def valor_absoluto(x):
    return x if x >= 0 else -x

# %%
print(valor_absoluto(-3.5), valor_absoluto(2.0), valor_absoluto(0))   # esperado: 3.5 2.0 0

# %%
# verificar : texto x R x R x R -> bool
#   nombre     := descripción de la prueba
#   obtenido   := valor que calculó la función
#   esperado   := valor correcto conocido
#   tolerancia := diferencia máxima aceptada
#   Devuelve: True si |obtenido - esperado| < tolerancia (imprime OK); si no, False (imprime ERROR)
def verificar(nombre, obtenido, esperado, tolerancia):
    correcto = valor_absoluto(obtenido - esperado) < tolerancia
    if correcto:
        print("OK     " + nombre)
    else:
        print("ERROR  " + nombre + ": se obtuvo " + str(obtenido) + " y se esperaba " + str(esperado))
    return correcto

# %%
verificar("verificar acepta valores cercanos", 1.0001, 1.0, 0.001)

# %%
# verificar_logico : texto x bool x bool -> bool
#   nombre   := descripción de la prueba
#   obtenido := valor lógico que calculó la función
#   esperado := valor lógico correcto
#   Devuelve: True si son iguales (imprime OK); si no, False (imprime ERROR)
def verificar_logico(nombre, obtenido, esperado):
    correcto = obtenido == esperado
    if correcto:
        print("OK     " + nombre)
    else:
        print("ERROR  " + nombre + ": se obtuvo " + str(obtenido) + " y se esperaba " + str(esperado))
    return correcto

# %%
verificar_logico("verificar_logico compara True con True", True, True)

# %% [markdown]
# ## Química: ley de velocidad, vida media y efecto de la temperatura
# *Responsable: Tatiana Paola Gil Ballén*

# %%
# calcular_k_temperatura : R+ x R x R -> R+,  (k_ref, T_ref, T) ↦ k_ref · 2^((T - T_ref)/10)
#   k_ref       := constante de velocidad medida a la temperatura de referencia [1/min]
#   t_ref       := temperatura de referencia [°C]
#   temperatura := temperatura actual del reactor [°C]
#   Devuelve: constante de velocidad a la temperatura actual [1/min]
#   Regla simple: k se duplica por cada 10 °C de aumento.
def calcular_k_temperatura(k_ref, t_ref, temperatura):
    return k_ref * 2 ** ((temperatura - t_ref) / 10)

# %%
verificar("k a la misma temperatura no cambia", calcular_k_temperatura(0.05, 25.0, 25.0), 0.05, 1e-9)
verificar("k se duplica con +10 °C", calcular_k_temperatura(0.05, 25.0, 35.0), 0.10, 1e-9)
verificar("k se reduce a la mitad con -10 °C", calcular_k_temperatura(0.05, 25.0, 15.0), 0.025, 1e-9)

# %%
# calcular_velocidad_reaccion : R+ x R+ -> R+,  (k, C) ↦ k · C
#   k := constante de velocidad [1/min]
#   c := concentración actual del reactivo [mol/L]
#   Devuelve: velocidad de reacción de primer orden [mol/(L·min)]
def calcular_velocidad_reaccion(k, c):
    return k * c

# %%
verificar("velocidad con k = 0.1 y C = 2", calcular_velocidad_reaccion(0.1, 2.0), 0.2, 1e-9)
verificar("velocidad con C = 0 es cero", calcular_velocidad_reaccion(0.1, 0.0), 0.0, 1e-9)

# %%
# calcular_k_dos_mediciones : R+ x R x R+ x R -> R+,  (C1, t1, C2, t2) ↦ ln(C1/C2) / (t2 - t1)
#   c1 := concentración en la primera medición [mol/L]
#   t1 := tiempo de la primera medición [min]
#   c2 := concentración en la segunda medición [mol/L], con 0 < c2 < c1
#   t2 := tiempo de la segunda medición [min], con t2 > t1
#   Devuelve: constante de velocidad k [1/min]
#   Sale de C2 = C1 · e^(-k·(t2 - t1)): se despeja k tomando logaritmo natural.
def calcular_k_dos_mediciones(c1, t1, c2, t2):
    return math.log(c1 / c2) / (t2 - t1)

# %%
verificar("k con C cayendo a la mitad en 10 min", calcular_k_dos_mediciones(1.0, 0.0, 0.5, 10.0), 0.0693147, 1e-6)
verificar("k no depende del instante inicial", calcular_k_dos_mediciones(0.8, 5.0, 0.4, 15.0), 0.0693147, 1e-6)

# %%
# calcular_vida_media : R+ -> R+,  k ↦ ln(2) / k
#   k := constante de velocidad [1/min]
#   Devuelve: vida media, tiempo en que la concentración cae a la mitad [min]
def calcular_vida_media(k):
    return math.log(2) / k

# %%
verificar("vida media con k = 0.1", calcular_vida_media(0.1), 6.931472, 1e-6)
verificar("al duplicar k la vida media se reduce a la mitad", calcular_vida_media(0.2), 3.465736, 1e-6)

# %%
# calcular_tiempo_objetivo : R+ x (0, 100) -> R+,  (k, p) ↦ ln(100/p) / k
#   k          := constante de velocidad [1/min]
#   porcentaje := porcentaje de reactivo que debe quedar [%], con 0 < p < 100
#   Devuelve: tiempo para que la concentración llegue a ese porcentaje de C0 [min]
#   Sale de p/100 = e^(-k·t).
def calcular_tiempo_objetivo(k, porcentaje):
    return math.log(100 / porcentaje) / k

# %%
verificar("tiempo hasta 50 % es la vida media", calcular_tiempo_objetivo(0.1, 50.0), calcular_vida_media(0.1), 1e-9)
verificar("tiempo hasta 25 % son dos vidas medias", calcular_tiempo_objetivo(0.1, 25.0), 2 * calcular_vida_media(0.1), 1e-9)

# %%
# calcular_concentracion_exacta : R+ x R+ -> R+,  (C0, integral_k) ↦ C0 · e^(-integral_k)
#   c0         := concentración inicial [mol/L]
#   integral_k := suma de k·Δt desde el inicio (si k es constante, vale k·t) [adimensional]
#   Devuelve: concentración exacta de la solución analítica sin flujo [mol/L]
def calcular_concentracion_exacta(c0, integral_k):
    return c0 * math.exp(-integral_k)

# %%
verificar("exacta tras una vida media es C0/2", calcular_concentracion_exacta(1.0, 0.1 * calcular_vida_media(0.1)), 0.5, 1e-9)
verificar("exacta en t = 0 es C0", calcular_concentracion_exacta(2.0, 0.0), 2.0, 1e-9)

# %%
# calcular_error_porcentual : R x R+ -> R+,  (aproximado, exacto) ↦ 100 · |aproximado - exacto| / exacto
#   aproximado := valor calculado paso a paso (Euler)
#   exacto     := valor de la solución analítica, distinto de cero
#   Devuelve: error relativo en porcentaje [%]
def calcular_error_porcentual(aproximado, exacto):
    return 100 * valor_absoluto(aproximado - exacto) / exacto

# %%
verificar("error de 0.99 frente a 1.0 es 1 %", calcular_error_porcentual(0.99, 1.0), 1.0, 1e-9)

# %% [markdown]
# ## Mecánica: volumen del reactor y tiempo de residencia
# *Responsable: Martín David Laiton Salamanca*

# %%
# calcular_tiempo_residencia : R+ x R+ -> R+,  (V, Q) ↦ V / Q
#   volumen := volumen del reactor [L]
#   caudal  := caudal de entrada [L/min], mayor que cero
#   Devuelve: tiempo de residencia, tiempo medio que el líquido pasa en el reactor [min]
def calcular_tiempo_residencia(volumen, caudal):
    return volumen / caudal

# %%
verificar("tiempo de residencia con V = 100 L y Q = 10 L/min", calcular_tiempo_residencia(100.0, 10.0), 10.0, 1e-9)

# %%
# calcular_cambio_por_flujo : R+ x R+ x R+ x R+ -> R,  (C, Q, V, C_ent) ↦ (Q/V) · (C_ent - C)
#   c         := concentración actual en el reactor [mol/L]
#   caudal    := caudal de entrada, igual al de salida [L/min]
#   volumen   := volumen del reactor [L]
#   c_entrada := concentración del reactivo en la alimentación [mol/L]
#   Devuelve: cambio de concentración por minuto debido al flujo [mol/(L·min)]
#   Con caudal = 0 devuelve 0 (reactor por lotes) y nunca divide por cero.
def calcular_cambio_por_flujo(c, caudal, volumen, c_entrada):
    return caudal / volumen * (c_entrada - c)

# %%
verificar("sin caudal el flujo no cambia C", calcular_cambio_por_flujo(0.5, 0.0, 20.0, 1.0), 0.0, 1e-9)
verificar("con flujo entra reactivo si C < C_ent", calcular_cambio_por_flujo(0.5, 2.0, 20.0, 1.0), 0.05, 1e-9)

# %% [markdown]
# ## Eléctrica: calefactor con termostato
# *Responsable: Taliana González Jaramillo*

# %%
# decidir_calefactor : R x R -> bool,  (T, T_obj) ↦ T < T_obj
#   temperatura := temperatura actual del reactor [°C]
#   t_objetivo  := temperatura que fija el termostato [°C]
#   Devuelve: True (encendido) si la temperatura está por debajo del objetivo; si no, False
def decidir_calefactor(temperatura, t_objetivo):
    return temperatura < t_objetivo

# %%
verificar_logico("calefactor enciende con T bajo el objetivo", decidir_calefactor(20.0, 35.0), True)
verificar_logico("calefactor apaga con T sobre el objetivo", decidir_calefactor(36.0, 35.0), False)
verificar_logico("calefactor apaga justo en el objetivo", decidir_calefactor(35.0, 35.0), False)

# %%
# calcular_cambio_temperatura : R x bool x R+ x R+ x R x R+ -> R
#   (T, encendido, P, UA, T_amb, V) ↦ 60 · (P·encendido - UA·(T - T_amb)) / (ρ·V·c_p)
#   temperatura := temperatura actual del reactor [°C]
#   encendido   := estado del calefactor (True o False)
#   potencia    := potencia eléctrica del calefactor [W]
#   ua          := coeficiente de pérdidas de calor hacia el ambiente [W/°C]
#   t_ambiente  := temperatura del ambiente [°C]
#   volumen     := volumen del reactor [L]
#   Devuelve: cambio de temperatura por minuto [°C/min]
#   El 60 convierte J/s (W) en J/min, porque el tiempo del modelo está en minutos.
def calcular_cambio_temperatura(temperatura, encendido, potencia, ua, t_ambiente, volumen):
    potencia_entregada = potencia if encendido else 0.0
    perdida = ua * (temperatura - t_ambiente)
    capacidad_termica = volumen * DENSIDAD_AGUA * CALOR_ESPECIFICO_AGUA
    return SEGUNDOS_POR_MINUTO * (potencia_entregada - perdida) / capacidad_termica

# %%
verificar("calentar 1 L con 4186 W sube 60 °C/min", calcular_cambio_temperatura(20.0, True, 4186.0, 0.0, 20.0, 1.0), 60.0, 1e-9)
verificar("apagado y a temperatura ambiente no cambia", calcular_cambio_temperatura(20.0, False, 2000.0, 10.0, 20.0, 20.0), 0.0, 1e-9)
verificar("apagado y caliente se enfría", calcular_cambio_temperatura(40.0, False, 2000.0, 10.0, 20.0, 1.0), -2.866699, 1e-6)

# %% [markdown]
# ## Entrada de datos y validación

# %%
# es_numero_valido : texto -> bool
#   texto := lo que escribió el usuario
#   Devuelve: True si el texto es un número sin signo, con a lo sumo un punto decimal
def es_numero_valido(texto):
    return texto.replace('.', '', 1).isdigit()

# %%
verificar_logico("acepta '3.5'", es_numero_valido("3.5"), True)
verificar_logico("acepta '20'", es_numero_valido("20"), True)
verificar_logico("rechaza 'abc'", es_numero_valido("abc"), False)
verificar_logico("rechaza '-5'", es_numero_valido("-5"), False)
verificar_logico("rechaza '1.2.3'", es_numero_valido("1.2.3"), False)
verificar_logico("rechaza texto vacío", es_numero_valido(""), False)

# %%
# pedir_numero : texto x R x R -> R
#   mensaje := pregunta que se muestra al usuario, con unidades
#   minimo  := menor valor permitido por el modelo
#   maximo  := mayor valor permitido por el modelo
#   Devuelve: número real válido dentro de [minimo, maximo]; vuelve a preguntar hasta obtenerlo
def pedir_numero(mensaje, minimo, maximo):
    numero = 0.0
    valido = False
    while not valido:
        texto = input(mensaje)
        if es_numero_valido(texto):
            numero = float(texto)
            if minimo <= numero <= maximo:
                valido = True
            else:
                print("  Fuera de rango: debe estar entre " + str(minimo) + " y " + str(maximo) + ".")
        else:
            print("  Dato inválido: escriba un número sin signo, por ejemplo 2.5")
    return numero

# %% [markdown]
# `pedir_numero` usa `input()`, así que se prueba al usar el menú:
# escriba `abc`, `-5` o un valor fuera de rango y verá que vuelve a preguntar.

# %%
# crear_escenario_demo : R -> diccionario
#   t_objetivo := temperatura que fija el termostato [°C]
#   Devuelve: diccionario con todos los parámetros de un escenario de ejemplo
#   (reactor por lotes de 20 L que parte a 20 °C y se calienta hasta t_objetivo)
def crear_escenario_demo(t_objetivo):
    parametros = {
        "c0": 1.0,                # mol/L
        "k_ref": 0.05,            # 1/min
        "t_ref": 25.0,            # °C
        "porcentaje_meta": 10.0,  # % de C0 que debe quedar
        "volumen": 20.0,          # L
        "caudal": 0.0,            # L/min (0 = reactor por lotes)
        "c_entrada": 0.0,         # mol/L
        "t_inicial": 20.0,        # °C
        "t_objetivo": t_objetivo, # °C
        "t_ambiente": 20.0,       # °C
        "t_maxima": 60.0,         # °C
        "potencia": 2000.0,       # W
        "ua": 10.0,               # W/°C
        "dt": 0.1,                # min
        "max_pasos": 5000
    }
    return parametros

# %%
demo = crear_escenario_demo(35.0)
verificar("el demo usa la temperatura objetivo pedida", demo["t_objetivo"], 35.0, 1e-9)
verificar("el demo tiene 15 parámetros", len(demo), 15, 0.5)

# %%
# calcular_paso_maximo : diccionario -> R+
#   parametros := diccionario del escenario
#   Devuelve: mayor Δt [min] que mantiene estable el método de Euler,
#   es decir, que cumple Δt · (k_max + Q/V + 60·UA/(ρ·V·c_p)) < 1
def calcular_paso_maximo(parametros):
    t_inicial = parametros["t_inicial"]
    t_objetivo = parametros["t_objetivo"]
    volumen = parametros["volumen"]
    # La temperatura más alta del recorrido da el k más grande
    t_mayor = t_inicial if t_inicial > t_objetivo else t_objetivo
    k_maxima = calcular_k_temperatura(parametros["k_ref"], parametros["t_ref"], t_mayor)
    rapidez_flujo = parametros["caudal"] / volumen
    rapidez_termica = SEGUNDOS_POR_MINUTO * parametros["ua"] / (volumen * DENSIDAD_AGUA * CALOR_ESPECIFICO_AGUA)
    return 1 / (k_maxima + rapidez_flujo + rapidez_termica)

# %%
verificar("paso máximo del demo a 35 °C", calcular_paso_maximo(crear_escenario_demo(35.0)), 9.330, 0.01)

# %%
# definir_sistema : () -> diccionario
#   No recibe datos: los pide al usuario con input().
#   Devuelve: diccionario con los parámetros del escenario (demo o ingresado a mano)
def definir_sistema():
    print()
    print("1. Escenario demo A: lote de 20 L calentado a 25 °C")
    print("2. Escenario demo B: lote de 20 L calentado a 35 °C")
    print("3. Ingresar los datos a mano")
    eleccion = int(pedir_numero("Elija 1, 2 o 3: ", 1, 3))
    if eleccion == 1:
        parametros = crear_escenario_demo(25.0)
    elif eleccion == 2:
        parametros = crear_escenario_demo(35.0)
    else:
        parametros = {}
        print("--- Química ---")
        parametros["c0"] = pedir_numero("Concentración inicial C0 [mol/L] (0.001 a 10): ", 0.001, 10.0)
        print("¿Cómo conoce k?  1. La conozco   2. La calculo con dos mediciones")
        forma_k = int(pedir_numero("Elija 1 o 2: ", 1, 2))
        if forma_k == 1:
            parametros["k_ref"] = pedir_numero("Constante k [1/min] (0.0001 a 10): ", 0.0001, 10.0)
            parametros["t_ref"] = pedir_numero("Temperatura a la que se midió k [°C] (0 a 100): ", 0.0, 100.0)
        else:
            t1 = pedir_numero("Tiempo de la medición 1 [min] (0 a 10000): ", 0.0, 10000.0)
            c1 = pedir_numero("Concentración en la medición 1 [mol/L] (0.001 a 10): ", 0.001, 10.0)
            t2 = pedir_numero("Tiempo de la medición 2 [min] (mayor que t1): ", t1 + 0.001, 10000.0)
            c2 = pedir_numero("Concentración en la medición 2 [mol/L] (menor que C1): ", 0.0001, c1 - 0.0001)
            parametros["k_ref"] = calcular_k_dos_mediciones(c1, t1, c2, t2)
            parametros["t_ref"] = pedir_numero("Temperatura de las mediciones [°C] (0 a 100): ", 0.0, 100.0)
            print("  k calculada = " + str(round(parametros["k_ref"], 6)) + " 1/min")
        parametros["porcentaje_meta"] = pedir_numero("Porcentaje de C0 que debe quedar [%] (0.1 a 99.9): ", 0.1, 99.9)
        print("--- Mecánica ---")
        parametros["volumen"] = pedir_numero("Volumen del reactor [L] (0.1 a 100000): ", 0.1, 100000.0)
        parametros["caudal"] = pedir_numero("Caudal de entrada [L/min] (0 = por lotes, hasta 10000): ", 0.0, 10000.0)
        if parametros["caudal"] > 0:
            parametros["c_entrada"] = pedir_numero("Concentración de la alimentación [mol/L] (0 a 10): ", 0.0, 10.0)
        else:
            parametros["c_entrada"] = 0.0
        print("--- Eléctrica ---")
        parametros["t_inicial"] = pedir_numero("Temperatura inicial [°C33] (0 a 100): ", 0.0, 100.0)
        parametros["t_objetivo"] = pedir_numero("Temperatura objetivo del termostato [°C] (0 a 100): ", 0.0, 100.0)
        parametros["t_ambiente"] = pedir_numero("Temperatura ambiente [°C] (0 a 100): ", 0.0, 100.0)
        parametros["t_maxima"] = pedir_numero("Temperatura máxima segura [°C] (objetivo a 100): ", parametros["t_objetivo"], 100.0)
        parametros["potencia"] = pedir_numero("Potencia del calefactor [W] (0 a 100000): ", 0.0, 100000.0)
        parametros["ua"] = pedir_numero("Coeficiente de pérdidas UA [W/°C] (0 a 10000): ", 0.0, 10000.0)
        print("--- Simulación ---")
        # Se deja un margen del 10 % bajo el límite de estabilidad de Euler
        dt_limite = round(0.9 * calcular_paso_maximo(parametros), 6)
        parametros["dt"] = pedir_numero("Paso de tiempo Δt [min] (0.000001 a " + str(dt_limite) + "): ", 0.000001, dt_limite)
        parametros["max_pasos"] = int(pedir_numero("Límite de pasos (1 a 1000000): ", 1, 1000000))
    print("Sistema definido.")
    return parametros

# %% [markdown]
# `definir_sistema` también usa `input()`; se prueba desde el menú (opción 1).

# %% [markdown]
# ## Cálculo de un paso y simulación

# %%
# calcular_paso : diccionario x diccionario -> diccionario
#   estado     := diccionario con t [min], c [mol/L], temperatura [°C], calefactor e integral_k
#   parametros := diccionario del escenario
#   Devuelve: nuevo estado después de un paso Δt (método de Euler)
#   Aquí se unen las tres carreras: la temperatura (Eléctrica) cambia k (Química)
#   y el flujo (Mecánica) se suma a la reacción en el balance de concentración.
def calcular_paso(estado, parametros):
    dt = parametros["dt"]
    c = estado["c"]
    temperatura = estado["temperatura"]
    # Química: k a la temperatura actual
    k = calcular_k_temperatura(parametros["k_ref"], parametros["t_ref"], temperatura)
    # Eléctrica: el termostato decide si el calefactor está encendido
    encendido = decidir_calefactor(temperatura, parametros["t_objetivo"])
    # Mecánica + Química: lo que entra por flujo menos lo que se consume por reacción
    entra_por_flujo = calcular_cambio_por_flujo(c, parametros["caudal"], parametros["volumen"], parametros["c_entrada"])
    cambio_c = entra_por_flujo - calcular_velocidad_reaccion(k, c)
    # Eléctrica: balance de energía del tanque
    cambio_t = calcular_cambio_temperatura(temperatura, encendido, parametros["potencia"],
                                           parametros["ua"], parametros["t_ambiente"], parametros["volumen"])
    nuevo_estado = {
        "t": estado["t"] + dt,
        "c": c + cambio_c * dt,
        "temperatura": temperatura + cambio_t * dt,
        "calefactor": encendido,
        "integral_k": estado["integral_k"] + k * dt
    }
    return nuevo_estado

# %%
prueba_estado = {"t": 0.0, "c": 1.0, "temperatura": 25.0, "calefactor": False, "integral_k": 0.0}
prueba_parametros = crear_escenario_demo(25.0)
siguiente = calcular_paso(prueba_estado, prueba_parametros)
verificar("un paso avanza el tiempo en Δt", siguiente["t"], 0.1, 1e-9)
verificar("un paso de Euler: C = 1 - 0.05·1·0.1", siguiente["c"], 0.995, 1e-9)
verificar_logico("a 25 °C con objetivo 25 °C el calefactor está apagado", siguiente["calefactor"], False)

# %%
# evaluar_alerta : R x R x R x diccionario -> texto
#   c          := concentración actual [mol/L]
#   temperatura:= temperatura actual [°C]
#   c_meta     := concentración objetivo [mol/L]
#   parametros := diccionario del escenario (usa t_maxima y t_objetivo)
#   Devuelve: mensaje de la alerta más importante en ese instante
def evaluar_alerta(c, temperatura, c_meta, parametros):
    if temperatura > parametros["t_maxima"]:
        mensaje = ALERTA_PELIGRO
    elif c <= c_meta:
        mensaje = ALERTA_META
    elif temperatura < parametros["t_objetivo"] - MARGEN_TEMPERATURA:
        mensaje = ALERTA_FRIO
    else:
        mensaje = ALERTA_NORMAL
    return mensaje

# %%
prueba_parametros = crear_escenario_demo(35.0)
verificar_logico("alerta de peligro", evaluar_alerta(0.5, 65.0, 0.1, prueba_parametros) == ALERTA_PELIGRO, True)
verificar_logico("alerta de meta", evaluar_alerta(0.09, 35.0, 0.1, prueba_parametros) == ALERTA_META, True)
verificar_logico("aviso de reactor frío", evaluar_alerta(0.5, 20.0, 0.1, prueba_parametros) == ALERTA_FRIO, True)
verificar_logico("estado normal", evaluar_alerta(0.5, 34.0, 0.1, prueba_parametros) == ALERTA_NORMAL, True)

# %%
# simular : diccionario -> diccionario
#   parametros := diccionario del escenario
#   Devuelve: diccionario con las listas de tiempos, concentraciones, temperaturas,
#   estados del calefactor y alertas de cada paso, más el paso y el motivo de parada
#   Se detiene cuando C llega a la meta o cuando se alcanza el límite de pasos.
def simular(parametros):
    c_meta = parametros["c0"] * parametros["porcentaje_meta"] / 100
    estado = {
        "t": 0.0,
        "c": parametros["c0"],
        "temperatura": parametros["t_inicial"],
        "calefactor": decidir_calefactor(parametros["t_inicial"], parametros["t_objetivo"]),
        "integral_k": 0.0
    }
    resultado = {
        "parametros": parametros,
        "tiempos": [estado["t"]],
        "concentraciones": [estado["c"]],
        "temperaturas": [estado["temperatura"]],
        "calefactor": [estado["calefactor"]],
        "alertas": [evaluar_alerta(estado["c"], estado["temperatura"], c_meta, parametros)]
    }
    paso = 0
    while estado["c"] > c_meta and paso < parametros["max_pasos"]:
        estado = calcular_paso(estado, parametros)
        paso += 1
        resultado["tiempos"].append(estado["t"])
        resultado["concentraciones"].append(estado["c"])
        resultado["temperaturas"].append(estado["temperatura"])
        resultado["calefactor"].append(estado["calefactor"])
        resultado["alertas"].append(evaluar_alerta(estado["c"], estado["temperatura"], c_meta, parametros))
    resultado["paso_parada"] = paso
    resultado["motivo"] = MOTIVO_META if estado["c"] <= c_meta else MOTIVO_LIMITE
    resultado["integral_k"] = estado["integral_k"]
    return resultado

# %%
# Prueba isotérmica: a 25 °C constantes, el tiempo hasta 10 % debe ser ln(10)/k = 46.05 min
isotermico = crear_escenario_demo(25.0)
isotermico["t_inicial"] = 25.0
isotermico["potencia"] = 0.0
isotermico["ua"] = 0.0
resultado_isotermico = simular(isotermico)
verificar("tiempo simulado hasta 10 % frente a ln(10)/k", resultado_isotermico["tiempos"][resultado_isotermico["paso_parada"]], calcular_tiempo_objetivo(0.05, 10.0), 0.2)
verificar_logico("se detuvo por la meta", resultado_isotermico["motivo"] == MOTIVO_META, True)

# %% [markdown]
# ## Tabla, alertas y resumen

# %%
# mostrar_tabla : diccionario x entero -> nada
#   resultado := diccionario que devuelve simular
#   cada      := cada cuántos pasos se imprime una fila
#   Devuelve: nada; imprime la tabla de resultados (siempre incluye la última fila)
def mostrar_tabla(resultado, cada):
    c0 = resultado["parametros"]["c0"]
    ultimo = resultado["paso_parada"]
    print("Paso", "t [min]", "C [mol/L]", "C/C0 [%]", "T [°C]", "Calefactor", sep="\t")
    for i in range(0, ultimo + 1, cada):
        estado_calefactor = "ON" if resultado["calefactor"][i] else "OFF"
        print(i, round(resultado["tiempos"][i], 2), round(resultado["concentraciones"][i], 4),
              round(100 * resultado["concentraciones"][i] / c0, 1), round(resultado["temperaturas"][i], 2),
              estado_calefactor, sep="\t")
    if ultimo % cada != 0:
        estado_calefactor = "ON" if resultado["calefactor"][ultimo] else "OFF"
        print(ultimo, round(resultado["tiempos"][ultimo], 2), round(resultado["concentraciones"][ultimo], 4),
              round(100 * resultado["concentraciones"][ultimo] / c0, 1), round(resultado["temperaturas"][ultimo], 2),
              estado_calefactor, sep="\t")

# %%
mostrar_tabla(resultado_isotermico, 100)   # esperado: filas 0, 100, 200, 300, 400 y la última (460)

# %%
# mostrar_alertas : diccionario -> nada
#   resultado := diccionario que devuelve simular
#   Devuelve: nada; imprime cada cambio de alerta con su paso y tiempo,
#   y cuántos pasos pasó el reactor en peligro
def mostrar_alertas(resultado):
    anterior = ""
    pasos_peligro = 0
    for i in range(len(resultado["alertas"])):
        alerta = resultado["alertas"][i]
        if alerta != anterior:
            print("Paso " + str(i) + " (t = " + str(round(resultado["tiempos"][i], 2)) + " min, T = "
                  + str(round(resultado["temperaturas"][i], 2)) + " °C): " + alerta)
            anterior = alerta
        if alerta == ALERTA_PELIGRO:
            pasos_peligro += 1
    print("Pasos en peligro por temperatura: " + str(pasos_peligro))

# %%
mostrar_alertas(resultado_isotermico)   # esperado: NORMAL en el paso 0 y META al final

# %%
# calcular_maximo : lista de R -> R
#   valores := lista de números con al menos un elemento
#   Devuelve: el mayor valor de la lista (recorrido con for y acumulador)
def calcular_maximo(valores):
    mayor = valores[0]
    for valor in valores:
        if valor > mayor:
            mayor = valor
    return mayor

# %%
verificar("máximo de [3, 7, 2]", calcular_maximo([3.0, 7.0, 2.0]), 7.0, 1e-9)

# %%
# calcular_minimo : lista de R -> R
#   valores := lista de números con al menos un elemento
#   Devuelve: el menor valor de la lista (recorrido con for y acumulador)
def calcular_minimo(valores):
    menor = valores[0]
    for valor in valores:
        if valor < menor:
            menor = valor
    return menor

# %%
verificar("mínimo de [3, 7, 2]", calcular_minimo([3.0, 7.0, 2.0]), 2.0, 1e-9)

# %%
# contar_encendidos : lista de bool -> entero
#   estados := lista con el estado del calefactor en cada paso
#   Devuelve: cuántos pasos estuvo encendido el calefactor (contador con for)
def contar_encendidos(estados):
    contador = 0
    for encendido in estados:
        if encendido:
            contador += 1
    return contador

# %%
verificar("contar encendidos en [True, False, True]", contar_encendidos([True, False, True]), 2, 0.5)

# %%
# mostrar_resumen : diccionario -> nada
#   resultado := diccionario que devuelve simular
#   Devuelve: nada; imprime máximo, mínimo, paso de parada y valor final,
#   más los resultados de cada carrera y la verificación contra la solución exacta
def mostrar_resumen(resultado):
    p = resultado["parametros"]
    ultimo = resultado["paso_parada"]
    c_final = resultado["concentraciones"][ultimo]
    print("=========== RESUMEN ===========")
    print("Motivo de parada: " + resultado["motivo"])
    print("Paso de parada: " + str(ultimo) + "  (t = " + str(round(resultado["tiempos"][ultimo], 2)) + " min)")
    print("Concentración [mol/L]: inicial " + str(round(p["c0"], 4)) + ", final " + str(round(c_final, 4))
          + ", máxima " + str(round(calcular_maximo(resultado["concentraciones"]), 4))
          + ", mínima " + str(round(calcular_minimo(resultado["concentraciones"]), 4)))
    print("Temperatura [°C]: final " + str(round(resultado["temperaturas"][ultimo], 2))
          + ", máxima " + str(round(calcular_maximo(resultado["temperaturas"]), 2))
          + ", mínima " + str(round(calcular_minimo(resultado["temperaturas"]), 2)))
    print("--- Química ---")
    k_objetivo = calcular_k_temperatura(p["k_ref"], p["t_ref"], p["t_objetivo"])
    print("k a " + str(p["t_ref"]) + " °C: " + str(round(p["k_ref"], 6)) + " 1/min; k a "
          + str(p["t_objetivo"]) + " °C: " + str(round(k_objetivo, 6)) + " 1/min")
    print("Vida media a " + str(p["t_objetivo"]) + " °C: " + str(round(calcular_vida_media(k_objetivo), 2)) + " min")
    print("Tiempo teórico hasta " + str(p["porcentaje_meta"]) + " % a " + str(p["t_objetivo"]) + " °C constantes: "
          + str(round(calcular_tiempo_objetivo(k_objetivo, p["porcentaje_meta"]), 2)) + " min")
    if p["caudal"] == 0:
        c_exacta = calcular_concentracion_exacta(p["c0"], resultado["integral_k"])
        print("Verificación: C exacta " + str(round(c_exacta, 4)) + " mol/L; error del método de Euler "
              + str(round(calcular_error_porcentual(c_final, c_exacta), 3)) + " %")
    else:
        print("Verificación: la solución exacta e^(-∫k dt) solo aplica sin flujo (Q = 0).")
    print("--- Mecánica ---")
    if p["caudal"] > 0:
        print("Volumen " + str(p["volumen"]) + " L, caudal " + str(p["caudal"]) + " L/min, tiempo de residencia "
              + str(round(calcular_tiempo_residencia(p["volumen"], p["caudal"]), 2)) + " min")
    else:
        print("Volumen " + str(p["volumen"]) + " L, sin flujo: reactor por lotes (no hay tiempo de residencia).")
    print("--- Eléctrica ---")
    encendidos = contar_encendidos(resultado["calefactor"])
    print("Calefactor encendido " + str(encendidos) + " de " + str(ultimo + 1) + " pasos ("
          + str(round(100 * encendidos / (ultimo + 1), 1)) + " % del tiempo)")
    print("===============================")

# %%
mostrar_resumen(resultado_isotermico)   # esperado: meta en el paso 460, error de Euler menor que 1 %

# %% [markdown]
# ## Escenarios

# %%
# comparar_escenarios : diccionario x diccionario -> nada
#   a := resultado de la simulación del escenario A
#   b := resultado de la simulación del escenario B
#   Devuelve: nada; imprime los indicadores de ambos escenarios lado a lado y una conclusión
def comparar_escenarios(a, b):
    pa = a["parametros"]
    pb = b["parametros"]
    k_a = calcular_k_temperatura(pa["k_ref"], pa["t_ref"], pa["t_objetivo"])
    k_b = calcular_k_temperatura(pb["k_ref"], pb["t_ref"], pb["t_objetivo"])
    tiempo_a = a["tiempos"][a["paso_parada"]]
    tiempo_b = b["tiempos"][b["paso_parada"]]
    print("Indicador", "Escenario A", "Escenario B", sep="\t\t")
    print("T objetivo [°C]", pa["t_objetivo"], pb["t_objetivo"], sep="\t\t")
    print("k a T obj [1/min]", round(k_a, 5), round(k_b, 5), sep="\t\t")
    print("Vida media [min]", round(calcular_vida_media(k_a), 2), round(calcular_vida_media(k_b), 2), sep="\t\t")
    print("Caudal [L/min]", pa["caudal"], pb["caudal"], sep="\t\t")
    print("Pasos simulados", a["paso_parada"], b["paso_parada"], sep="\t\t")
    print("Tiempo final [min]", round(tiempo_a, 2), round(tiempo_b, 2), sep="\t\t")
    print("C final [mol/L]", round(a["concentraciones"][a["paso_parada"]], 4),
          round(b["concentraciones"][b["paso_parada"]], 4), sep="\t\t")
    print("T máxima [°C]", round(calcular_maximo(a["temperaturas"]), 2),
          round(calcular_maximo(b["temperaturas"]), 2), sep="\t\t")
    if a["motivo"] == MOTIVO_META and b["motivo"] == MOTIVO_META:
        mas_rapido = "A" if tiempo_a < tiempo_b else "B"
        print("Conclusión: el escenario " + mas_rapido + " llega primero a la meta.")
    else:
        print("Conclusión: al menos un escenario no llegó a la meta; compare las concentraciones finales.")

# %%
resultado_a = simular(crear_escenario_demo(25.0))
resultado_b = simular(crear_escenario_demo(35.0))
comparar_escenarios(resultado_a, resultado_b)   # esperado: B (más caliente) llega primero

# %%
# gestionar_escenarios : diccionario x diccionario -> diccionario
#   escenarios := diccionario {"A": resultado, "B": resultado} (vacíos si no se han guardado)
#   resultado  := última simulación hecha (vacío si no hay)
#   Devuelve: el diccionario de escenarios actualizado
def gestionar_escenarios(escenarios, resultado):
    print("1. Guardar la última simulación como escenario A")
    print("2. Guardar la última simulación como escenario B")
    print("3. Comparar A y B")
    eleccion = int(pedir_numero("Elija 1, 2 o 3: ", 1, 3))
    if eleccion == 3:
        if len(escenarios["A"]) > 0 and len(escenarios["B"]) > 0:
            comparar_escenarios(escenarios["A"], escenarios["B"])
        else:
            print("Primero guarde los dos escenarios.")
    elif len(resultado) == 0:
        print("Primero simule (opción 2).")
    else:
        nombre = "A" if eleccion == 1 else "B"
        escenarios[nombre] = resultado
        print("Simulación guardada como escenario " + nombre + ".")
    return escenarios

# %% [markdown]
# `gestionar_escenarios` usa `input()`; se prueba desde el menú (opción 6).

# %% [markdown]
# ## Pruebas

# %%
# probar : () -> entero
#   No recibe datos.
#   Devuelve: número de pruebas aprobadas; imprime OK o ERROR en cada caso de resultado conocido
def probar():
    print("========== PRUEBAS ==========")
    resultados = []
    resultados.append(verificar("vida media con k = 0.1 es 6.93 min", calcular_vida_media(0.1), 6.931472, 1e-6))
    resultados.append(verificar("k desde (0 min, 1.0) y (10 min, 0.5)", calcular_k_dos_mediciones(1.0, 0.0, 0.5, 10.0), 0.0693147, 1e-6))
    resultados.append(verificar("k se duplica con +10 °C", calcular_k_temperatura(0.05, 25.0, 35.0), 0.10, 1e-9))
    resultados.append(verificar("tiempo hasta 25 % son dos vidas medias", calcular_tiempo_objetivo(0.1, 25.0), 2 * calcular_vida_media(0.1), 1e-9))
    resultados.append(verificar("tiempo de residencia 100 L / 10 L/min", calcular_tiempo_residencia(100.0, 10.0), 10.0, 1e-9))
    resultados.append(verificar_logico("calefactor enciende bajo el objetivo", decidir_calefactor(20.0, 35.0), True))
    resultados.append(verificar_logico("calefactor apaga sobre el objetivo", decidir_calefactor(36.0, 35.0), False))
    resultados.append(verificar_logico("validación rechaza 'abc'", es_numero_valido("abc"), False))
    resultados.append(verificar_logico("validación rechaza '-5'", es_numero_valido("-5"), False))
    resultados.append(verificar_logico("validación acepta '3.5'", es_numero_valido("3.5"), True))

    isotermico = crear_escenario_demo(25.0)
    isotermico["t_inicial"] = 25.0
    isotermico["potencia"] = 0.0
    isotermico["ua"] = 0.0
    r = simular(isotermico)
    c_exacta = calcular_concentracion_exacta(isotermico["c0"], r["integral_k"])
    resultados.append(verificar("Euler frente a la solución exacta (error < 1 %)",
                                calcular_error_porcentual(r["concentraciones"][r["paso_parada"]], c_exacta), 0.0, 1.0))

    con_flujo = crear_escenario_demo(25.0)
    con_flujo["t_inicial"] = 25.0
    con_flujo["potencia"] = 0.0
    con_flujo["ua"] = 0.0
    con_flujo["caudal"] = 2.0
    con_flujo["c_entrada"] = 1.0
    r = simular(con_flujo)
    c_estable = 1.0 / (1 + 0.05 * calcular_tiempo_residencia(20.0, 2.0))
    resultados.append(verificar("con flujo C se estabiliza en C_ent/(1 + k·V/Q)",
                                r["concentraciones"][r["paso_parada"]], c_estable, 1e-3))

    demo = simular(crear_escenario_demo(35.0))
    resultados.append(verificar("el termostato mantiene T cerca de 35 °C",
                                demo["temperaturas"][demo["paso_parada"]], 35.0, 0.5))

    aprobadas = 0
    for correcto in resultados:
        if correcto:
            aprobadas += 1
    print("Aprobadas: " + str(aprobadas) + " de " + str(len(resultados)))
    return aprobadas

# %%
probar()

# %% [markdown]
# ## Menú principal

# %%
# mostrar_menu : () -> nada
#   No recibe datos.
#   Devuelve: nada; imprime las opciones del programa
def mostrar_menu():
    print()
    print("===== SIMULADOR DE REACTOR (Grupo 3) =====")
    print("1. Definir el sistema")
    print("2. Simular")
    print("3. Mostrar tabla")
    print("4. Mostrar alertas")
    print("5. Mostrar resumen")
    print("6. Guardar o comparar escenarios")
    print("7. Salir")

# %%
mostrar_menu()

# %%
# main : () -> nada
#   No recibe datos.
#   Devuelve: nada; repite el menú hasta que el usuario elige 7 (salir)
def main():
    parametros = {}
    resultado = {}
    escenarios = {"A": {}, "B": {}}
    opcion = ""
    while opcion != "7":
        mostrar_menu()
        opcion = input("Elija una opción (1 a 7): ")
        if opcion == "1":
            parametros = definir_sistema()
            resultado = {}
        elif opcion == "2":
            if len(parametros) == 0:
                print("Primero defina el sistema (opción 1).")
            else:
                resultado = simular(parametros)
                print("Simulación terminada en el paso " + str(resultado["paso_parada"]) + ": " + resultado["motivo"] + ".")
        elif opcion == "3":
            if len(resultado) == 0:
                print("Primero simule (opción 2).")
            else:
                cada = int(pedir_numero("Mostrar una fila cada cuántos pasos (1 a 100000): ", 1, 100000))
                mostrar_tabla(resultado, cada)
        elif opcion == "4":
            if len(resultado) == 0:
                print("Primero simule (opción 2).")
            else:
                mostrar_alertas(resultado)
        elif opcion == "5":
            if len(resultado) == 0:
                print("Primero simule (opción 2).")
            else:
                mostrar_resumen(resultado)
        elif opcion == "6":
            escenarios = gestionar_escenarios(escenarios, resultado)
        elif opcion == "7":
            print("Fin del programa.")
        else:
            print("Opción inválida: escriba un número del 1 al 7.")

# %%
main()

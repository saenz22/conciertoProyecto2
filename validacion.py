from entrada import Ciudad, Instancia

# Tope seguro para evitar desbordamiento de enteros de 32 bits en FlatZinc/Gecode
# con el objetivo (distanciaMaxima * (2 * N + 2)) + rango.
MAX_N_MINIZINC = 23169


def validar(instancia: Instancia) -> list:
    # Revisa que la instancia cumpla las reglas del problema.
    #
    # Debe revisar, como mínimo:
    #     - 1 <= N <= MAX_N_MINIZINC y M >= 1.
    #     - Toda ciudad tiene 0 <= x <= N y 0 <= y <= N.
    #     - No hay dos ciudades en el mismo punto.
    #     - No hay nombres repetidos.
    #     - Existe al menos un punto libre (M < (N+1)^2); si no, el
    #       problema es infactible.
    #
    # Args:
    #     instancia: la instancia ya parseada.
    #
    # Returns:
    #     Lista de mensajes de error legibles. Lista vacía si todo es válido.
    #     Debe reportar TODOS los errores encontrados, no solo el primero.
    errores = []

    n_valido = instancia.n >= 1
    if not n_valido:
        errores.append("N debe ser mayor o igual que 1.")
    elif instancia.n > MAX_N_MINIZINC:
        errores.append(
            f"N = {instancia.n} supera el límite máximo soportado ({MAX_N_MINIZINC}) "
            "para evitar desbordamiento entero de 32 bits en MiniZinc."
        )

    if instancia.m < 1:
        errores.append("M debe ser mayor o igual que 1.")

    puntos = set()
    nombres = set()
    for indice, ciudad in enumerate(instancia.ciudades, start=1):
        if not ciudad.nombre or ciudad.nombre.strip() == "":
            errores.append(f"La ciudad {indice} debe tener nombre.")
        elif ciudad.nombre in nombres:
            errores.append(f"El nombre de ciudad '{ciudad.nombre}' está repetido.")
        nombres.add(ciudad.nombre)

        if n_valido:
            if ciudad.x < 0 or ciudad.x > instancia.n:
                errores.append(
                    f"La ciudad '{ciudad.nombre}' tiene X = {ciudad.x}; "
                    f"debe estar entre 0 y {instancia.n}."
                )
            if ciudad.y < 0 or ciudad.y > instancia.n:
                errores.append(
                    f"La ciudad '{ciudad.nombre}' tiene Y = {ciudad.y}; "
                    f"debe estar entre 0 y {instancia.n}."
                )

        punto = (ciudad.x, ciudad.y)
        if punto in puntos:
            errores.append(
                f"Hay ciudades repetidas en la posición ({ciudad.x}, {ciudad.y})."
            )
        puntos.add(punto)

    if n_valido:
        cantidad_puntos = (instancia.n + 1) * (instancia.n + 1)
        if instancia.m >= cantidad_puntos:
            errores.append(
                "No existe ningún punto libre para el concierto: todas las "
                f"{cantidad_puntos} posiciones están ocupadas."
            )

    return errores
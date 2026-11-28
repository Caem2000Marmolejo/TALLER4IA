"""Puntos 1–3. Retroceso, consistencia de arcos y heurísticas."""
from collections import deque
from models.csp import SearchTrace, copy_domains


def backtracking_search(csp, domains=None, select_variable=None,
                        order_values=None, trace=None):
    """Punto 1: retorna {tarea: franja} o None si no hay solución.

    Entradas: csp representa el problema; domains contiene los dominios vigentes,
    reducidos por AC-3 cuando corresponde.
    csp.variables contiene los identificadores de las tareas, en orden.
    domains es {tarea: [franjas enteras]}; assignment es {tarea: franja}.
    El bloque por completar define expand(assignment).

    Tips:
    - choose(csp, assignment, domains) retorna una tarea pendiente;
      ordered(csp, x, assignment, domains) retorna sus valores en orden.
    - consistent(x, valor, assignment) retorna si el candidato es compatible
      con la asignación parcial; es el comprobador suministrado para este bloque.
    - search(nueva_asignacion) es la llamada recursiva suministrada. Recibe
      una asignación independiente y retorna una solución completa o None.
    """
    trace = trace if trace is not None else SearchTrace(False)
    domains = copy_domains(csp.domains if domains is None else domains)
    choose = select_variable or (lambda p, a, d: next(x for x in p.variables if x not in a))
    ordering = order_values or (lambda p, x, a, d: list(d[x]))

    # Registra las decisiones y los cambios de la búsqueda.
    def snapshot(assignment):
        return {x: [assignment[x]] if x in assignment else list(domains[x])
                for x in csp.variables}

    def ordered(problem, variable, assignment, current_domains):
        values = ordering(problem, variable, assignment, current_domains)
        trace.record('select', f'Elegir {variable}. Orden de valores: {values}.',
                     assignment, snapshot(assignment) if trace.enabled else domains, variable)
        return values

    def consistent(variable, value, assignment):
        current = snapshot(assignment) if trace.enabled else domains
        trace.attempt(assignment, current, variable, value)
        valid = csp.consistent(variable, value, assignment)
        if valid and trace.enabled:
            child = {**assignment, variable: value}
            trace.record('assign', f'Asignar {variable} a la franja {value}.',
                         child, snapshot(child), variable, value)
        elif not valid:
            trace.record('reject', 'El valor entra en conflicto con una tarea asignada.',
                         assignment, current, variable, value)
        return valid

    def search(assignment):
        result = expand(assignment)
        if result is None and len(assignment) < len(csp.variables):
            trace.fail(assignment, snapshot(assignment) if trace.enabled else domains)
            if assignment and trace.enabled:
                variable = next(reversed(assignment))
                parent = {x: v for x, v in assignment.items() if x != variable}
                trace.restore(parent, snapshot(parent), variable)
        return result

    # TODO: Add your code here
    def expand(assignment):
        if len(assignment) == len(csp.variables):
            return assignment
        v = choose(csp, assignment, domains)
        valores = ordered(csp, v, assignment, domains)
        for value in valores:
            if consistent(v, value, assignment):
                new_assignment = assignment.copy()
                new_assignment[v] = value
                result = search(new_assignment)
                if result is not None:
                    return result

        return None
    # FIN DEL BLOQUE DEL ESTUDIANTE

    return search({})


def revise(csp, x, y, domains):
    """Punto 2: revisa X→Y modificando domains[x].

    Retorna True únicamente si cambia ese dominio; False en caso contrario.

    Tips:
    - x e y son identificadores de tareas; domains[x] y domains[y] son listas.
    - csp.compatible(x, valor_x, y, valor_y) comprueba las restricciones
      entre ese par de tareas, respetando la dirección de las precedencias.
    - Si elimina elementos mientras recorre una lista, itere sobre una copia.
    """
    # TODO: Add your code here
    revisado = False
    values_x = list(domains[x])
    for value_x in values_x:
        support = False
        for value_y in domains[y]:
            if csp.compatible(x, value_x, y, value_y):
                support = True
        if not support:
            domains[x].remove(value_x)
            revisado = True
    return revisado
    # FIN DEL BLOQUE DEL ESTUDIANTE


def ac3(csp, domains):
    """Punto 2: reduce domains; retorna False si detecta un dominio vacío.

    Un retorno True indica consistencia de arcos, no garantiza una solución.

    Tips:
    - Cada arco es un par (x, y) de identificadores de tareas.
      csp.neighbors[x] contiene los vecinos de x.
    - revise(csp, x, y, domains) retorna si modificó domains[x].
    """
    # TODO: Add your code here
    for a in csp.variables:
        if len(domains[a]) == 0:
            return False
    queue = deque()
    for a in csp.variables:
        for b in csp.neighbors[a]:
            queue.append((a, b))
    while len(queue) > 0:
        a, b = queue.popleft()
        if revise(csp, a, b, domains):
            if len(domains[a]) == 0:
                return False
            for c in csp.neighbors[a]:
                if c != b:
                    queue.append((c, a))
    return True
    # FIN DEL BLOQUE DEL ESTUDIANTE


def select_unassigned_variable(csp, assignment, domains):
    """Punto 3: retorna el identificador de la variable elegida por MRV y grado.

    Tips:
    - csp.consistent(x, valor, assignment) comprueba si un candidato es
      compatible con la asignación parcial. Los dominios deben conservarse.
    - csp.neighbors[x] contiene sus vecinos; csp.variables conserva el orden
      original para los desempates.
    """
    # TODO: Add your code here
    best_var = None
    menor = None
    max_grado = None
    for x in csp.variables:
        if x not in assignment:
            compatible_count = 0
            for value in domains[x]:
                if csp.consistent(x, value, assignment):
                    compatible_count += 1
            grado = 0
            for neighbor in csp.neighbors[x]:
                if neighbor not in assignment:
                    grado += 1
            if best_var is None:
                best_var = x
                menor = compatible_count
                max_grado = grado
            elif compatible_count < menor:
                best_var = x
                menor = compatible_count
                max_grado = grado
            elif compatible_count == menor and grado > max_grado:
                best_var = x
                menor = compatible_count
                max_grado = grado

    return best_var
    # FIN DEL BLOQUE DEL ESTUDIANTE


def order_domain_values(csp, variable, assignment, domains):
    """Punto 3: retorna los valores compatibles ordenados por LCV.

    Retorne una lista nueva sin modificar domains y conserve el orden original
    en los empates.

    Tips:
    - Use valores de domains compatibles con assignment, tanto para los
      candidatos como para los vecinos pendientes; compruébelos con
      csp.consistent(x, valor, assignment).
    - csp.compatible(variable, valor, vecino, valor_vecino) comprueba cada par
      sin modificar los dominios.
    """
    # TODO: Add your code here
    candidatos = []
    for valor in domains[variable]:
        if csp.consistent(variable, valor, assignment):
            candidatos.append(valor)

    valores = []
    index = 0
    for valor in candidatos:
        conflicts = 0
        for vecino in csp.neighbors[variable]:
            if vecino not in assignment:
                for neighbor_value in domains[vecino]:
                    if csp.consistent(vecino, neighbor_value, assignment):
                        if not csp.compatible(variable, valor, vecino, neighbor_value):
                            conflicts += 1
        valores.append((conflicts, index, valor))
        index += 1

    valores.sort()

    result = []
    for item in valores:
        result.append(item[2])

    return result
    # FIN DEL BLOQUE DEL ESTUDIANTE
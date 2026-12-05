import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from entrada import Ciudad, Instancia
from tools.solucionVoraz import resolver_fuerza_bruta
from validacion import MAX_N_MINIZINC, validar


# Pruebas de las reglas que determinan si una instancia es válida.
class PruebasValidacion(unittest.TestCase):

    # Comprueba que una instancia válida produce una lista de errores vacía.
    def test_instancia_valida(self) -> None:
        instancia = Instancia(
            n=5,
            ciudades=(Ciudad("A", 1, 1), Ciudad("B", 4, 3)),
        )
        self.assertEqual(validar(instancia), [])

    # Comprueba que una misma validación informa coordenadas fuera de rango, nombres
    # repetidos y puntos ocupados más de una vez.
    def test_reporta_todos_los_errores(self) -> None:
        instancia = Instancia(
            n=2,
            ciudades=(
                Ciudad("A", -1, 3),
                Ciudad("A", -1, 3),
                Ciudad("C", 5, -2),
            ),
        )
        errores = validar(instancia)

        self.assertGreaterEqual(len(errores), 5)
        self.assertTrue(any("repetido" in error for error in errores))
        self.assertTrue(any("repetidas" in error for error in errores))

    # Comprueba que se reporta un error cuando las ciudades ocupan todo el cuadrado.
    def test_rechaza_cuadrado_sin_punto_libre(self) -> None:
        puntos = tuple(
            Ciudad(f"C{i}", x, y)
            for i, (x, y) in enumerate(
                ((0, 0), (0, 1), (1, 0), (1, 1))
            )
        )
        errores = validar(Instancia(n=1, ciudades=puntos))
        self.assertTrue(any("ningún punto libre" in error for error in errores))

    # Comprueba que las soluciones minimax incluyen un punto vecino óptimo y excluyen la
    # ubicación ocupada.
    def test_verificador_de_fuerza_bruta_encuentra_empate(self) -> None:
        instancia = Instancia(n=2, ciudades=(Ciudad("A", 1, 1),))
        puntos = resolver_fuerza_bruta(instancia, "minimax")
        self.assertIn((0, 1), puntos)
        self.assertTrue(all(
            punto not in {(1, 1)} for punto in puntos
        ))

    def test_no_genera_rango_invertido_cuando_n_menor_que_uno(self) -> None:
        # Comprueba que cuando N < 1 no reporta rangos invertidos tipo 'entre 0 y -5'.
        errores = validar(Instancia(n=-5, ciudades=(Ciudad("A", 0, 0),)))
        self.assertTrue(any("mayor o igual que 1" in error for error in errores))
        self.assertFalse(any("entre 0 y -5" in error for error in errores))

    def test_rechaza_n_sobre_limite_minizinc(self) -> None:
        # Comprueba que se rechaza N por encima del tope de 32 bits y acepta el límite exacto.
        self.assertEqual(
            validar(Instancia(n=MAX_N_MINIZINC, ciudades=(Ciudad("A", 0, 0),))),
            [],
        )
        errores = validar(
            Instancia(n=MAX_N_MINIZINC + 1, ciudades=(Ciudad("A", 0, 0),))
        )
        self.assertTrue(any("desbordamiento" in error for error in errores))


if __name__ == "__main__":
    unittest.main()
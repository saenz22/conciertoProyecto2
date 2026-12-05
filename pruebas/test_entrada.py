import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from entrada import ErrorEntrada, parsear_entrada


class PruebasParsearEntrada(unittest.TestCase):
    # Pruebas de lectura de instancias y de rechazo de entradas mal formadas.
    def test_lee_la_entrada_del_enunciado(self) -> None:
        # Comprueba el tamaño, la cantidad de ciudades y datos de la primera y la última ciudad del ejemplo.
        texto = "12\n5\nPalmira 2 3\nCali 10 2\nBuga 11 0\nTulua 0 3\nRioFrio 1 2"
        instancia = parsear_entrada(texto)

        self.assertEqual(instancia.n, 12)
        self.assertEqual(instancia.m, 5)
        self.assertEqual(instancia.ciudades[0].nombre, "Palmira")
        self.assertEqual((instancia.ciudades[-1].x, instancia.ciudades[-1].y), (1, 2))

    def test_rechaza_m_alto_y_lineas_faltantes(self) -> None:
        # Comprueba que se rechaza una entrada con menos ciudades que las declaradas en M.
        with self.assertRaises(ErrorEntrada):
            parsear_entrada("10\n2\nA 1 1")

    def test_rechaza_nombre_con_espacios(self) -> None:
        # Comprueba que se rechaza una fila de ciudad con un nombre de varias palabras.
        with self.assertRaises(ErrorEntrada):
            parsear_entrada("10\n1\nNueva Ciudad 1 1")

    def test_rechaza_entero_invalido(self) -> None:
        # Comprueba que el lector informa que N debe ser un entero cuando recibe texto.
        with self.assertRaisesRegex(ErrorEntrada, "entero válido"):
            parsear_entrada("diez\n1\nA 1 1")

    def test_rechaza_entero_con_guion_bajo_o_unicode(self) -> None:
        # Comprueba que se rechazan enteros no estrictos como 1_2 o dígitos Unicode.
        with self.assertRaisesRegex(ErrorEntrada, "entero válido"):
            parsear_entrada("1_2\n1\nA 1 1")
        with self.assertRaisesRegex(ErrorEntrada, "entero válido"):
            parsear_entrada("١٢\n1\nA 1 1")

    def test_reporta_linea_en_blanco_en_m_o_ciudades(self) -> None:
        # Comprueba que una línea en blanco en M o entre ciudades reporta la línea exacta.
        with self.assertRaisesRegex(ErrorEntrada, "línea 2 está en blanco"):
            parsear_entrada("10\n\nA 1 1")
        with self.assertRaisesRegex(ErrorEntrada, "línea 4 está en blanco"):
            parsear_entrada("10\n2\nA 1 1\n\nB 2 2")


if __name__ == "__main__":
    unittest.main()
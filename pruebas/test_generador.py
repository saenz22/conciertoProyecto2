import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from entrada import Ciudad, Instancia, parsear_entrada
from generador import cargar_plantilla, formatear_arreglo, generar_minizinc
from tools.solucionVoraz import resolver_fuerza_bruta


def _buscar_minizinc() -> str | None:
    # Localiza el binario minizinc en PATH o rutas estándar de Windows.
    en_path = shutil.which("minizinc")
    if en_path:
        return en_path
    candidatos = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "MiniZinc" / "minizinc.exe",
        Path("C:/Program Files/MiniZinc/minizinc.exe"),
        Path("C:/Program Files (x86)/MiniZinc/minizinc.exe"),
    ]
    for ruta in candidatos:
        if ruta.is_file():
            return str(ruta)
    return None


class PruebasGenerador(unittest.TestCase):
    # Pruebas del formato de los datos y de la generación de modelos MiniZinc.
    def test_formatea_arreglo(self) -> None:
        # Comprueba la representación de una lista de enteros en MiniZinc.
        self.assertEqual(formatear_arreglo([2, 10, 11]), "[2, 10, 11]")

    def test_genera_minizinc_completo(self) -> None:
        # Comprueba que el modelo generado incorpora los datos de la instancia y sustituye los marcadores.
        instancia = Instancia(
            n=12,
            ciudades=(
                Ciudad("Palmira", 2, 3),
                Ciudad("Cali", 10, 2),
            ),
        )
        plantilla = cargar_plantilla()
        codigo = generar_minizinc(instancia, plantilla)

        self.assertIn("int: N = 12;", codigo)
        self.assertIn("array[1..M] of int: ciudadX = [2, 10];", codigo)
        self.assertNotIn("__", codigo)

    def test_detecta_marcador_sin_reemplazar(self) -> None:
        # Comprueba que el generador lanza un ValueError si queda un marcador en el modelo.
        instancia = Instancia(n=2, ciudades=(Ciudad("A", 0, 0),))
        with self.assertRaisesRegex(ValueError, "marcadores"):
            generar_minizinc(
                instancia,
                "int: N = __N__; int: M = __M__; int: otro = __OTRO__;",
            )

    def test_permite_nombre_ciudad_con_guiones_bajos(self) -> None:
        # Comprueba que un nombre de ciudad con patrón __TEXTO__ no se confunde con un marcador.
        instancia = Instancia(
            n=4,
            ciudades=(Ciudad("__TEST__", 1, 1), Ciudad('Tuluá"1', 3, 2)),
        )
        codigo = generar_minizinc(instancia, cargar_plantilla())
        self.assertIn('"__TEST__"', codigo)
        self.assertIn('"Tuluá\\"1"', codigo)

    def test_salida_incluye_nombres_en_output(self) -> None:
        # Comprueba que la plantilla generada utiliza el arreglo nombres en su bloque output.
        instancia = parsear_entrada(
            "12\n5\nPalmira 2 3\nCali 10 2\nBuga 11 0\nTulua 0 3\nRioFrio 1 2"
        )
        codigo = generar_minizinc(instancia, cargar_plantilla())
        self.assertIn("nombres[i]", codigo)
        self.assertIn("distancia[i] >= 1", codigo)

    def test_minizinc_real_coincide_con_fuerza_bruta(self) -> None:
        # Ejecuta MiniZinc si está instalado y verifica coincidencia con el oráculo minimax_rango.
        minizinc = _buscar_minizinc()
        if not minizinc:
            self.skipTest("minizinc no está disponible en el entorno.")

        instancia = parsear_entrada(
            "12\n5\nPalmira 2 3\nCali 10 2\nBuga 11 0\nTulua 0 3\nRioFrio 1 2"
        )
        codigo = generar_minizinc(instancia, cargar_plantilla())
        proceso = subprocess.run(
            [minizinc, "--solver", "gecode", "-"],
            input=codigo,
            text=True,
            encoding="utf-8",
            capture_output=True,
            timeout=15,
            check=False,
        )
        self.assertEqual(proceso.returncode, 0, proceso.stderr)
        coincidencia = re.search(r"concierto = \((\d+), (\d+)\)", proceso.stdout)
        self.assertIsNotNone(coincidencia, proceso.stdout)
        punto = (int(coincidencia.group(1)), int(coincidencia.group(2)))
        self.assertIn(punto, resolver_fuerza_bruta(instancia, "minimax_rango"))
        self.assertIn("Palmira: 5", proceso.stdout)


if __name__ == "__main__":
    unittest.main()
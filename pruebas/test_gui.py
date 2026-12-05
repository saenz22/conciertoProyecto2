import sys
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gui import Aplicacion


class PruebasGui(unittest.TestCase):
    # Pruebas funcionales de la interfaz gráfica sin interacción manual.

    def setUp(self) -> None:
        self.raiz = tk.Tk()
        self.raiz.withdraw()
        self.app = Aplicacion(self.raiz)

    def tearDown(self) -> None:
        self.raiz.destroy()

    def test_muestra_guia_de_formato_al_iniciar(self) -> None:
        # Comprueba que la interfaz muestra visiblemente cómo debe ingresarse la entrada.
        texto_guia = self.app.guia_entrada.cget("text")
        self.assertIn("Línea 1: N", texto_guia)
        self.assertIn("Nombre X Y", texto_guia)

    def test_flujo_ejemplo_solucionar_copiar_y_limpiar(self) -> None:
        # Comprueba el flujo completo cargar ejemplo -> solucionar -> copiar -> limpiar.
        self.app.cargar_ejemplo()
        self.app.al_solucionar()

        codigo = self.app.salida.get("1.0", "end-1c")
        self.assertIn("int: N = 12;", codigo)
        self.assertIn("solve minimize", codigo)
        self.assertEqual(self.app.resumen_instancia.cget("text"), "N = 12  |  M = 5")
        self.assertEqual(len(self.app.tabla.get_children()), 5)

        self.app.copiar_al_portapapeles()
        self.assertEqual(self.raiz.clipboard_get(), codigo)

        self.app.limpiar()
        self.assertEqual(self.app.entrada.get("1.0", "end-1c"), "")
        self.assertEqual(self.app.salida.get("1.0", "end-1c"), "")
        self.assertEqual(len(self.app.tabla.get_children()), 0)

    def test_entrada_invalida_muestra_error_y_limpia_salida(self) -> None:
        # Comprueba que ante una entrada inválida se limpia el código previo y se informa error.
        self.app.cargar_ejemplo()
        self.app.al_solucionar()

        self.app.entrada.delete("1.0", "end")
        self.app.entrada.insert("1.0", "10\n1\nCiudad 99 1")
        with patch("gui.messagebox.showerror") as mock_error:
            self.app.al_solucionar()
            mock_error.assert_called_once()

        self.assertEqual(self.app.salida.get("1.0", "end-1c"), "")
        self.assertEqual(len(self.app.tabla.get_children()), 0)
        self.assertEqual(self.app.resumen_instancia.cget("text"), "Entrada con errores")


if __name__ == "__main__":
    unittest.main()

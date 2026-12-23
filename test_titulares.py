"""python3 -m unittest: primera línea de los mensajes de Telegram (mismo archivo en los 4 repos de los bots)."""
import unittest

from titulares import corto, titular


class Titulares(unittest.TestCase):
    def test_quita_el_modelo_y_las_caracteristicas(self):
        for largo, bien in (
            ("CYBERBEANS Cubre Pedales de Freno y Acelerador para Tesla Model 3 Model Y", "CYBERBEANS Cubre Pedales de Freno y Acelerador"),
            ("dé Wallbox 7,4 kW Monofásico con App, Cable Tipo 2 de 7,5 m | Cargador", "dé Wallbox 7,4 kW Monofásico con App"),
            ("[Update] GAFAT Compatible con Skoda Enyaq Elroq 2021-2026 2027 Parasoles Parabrisas Interior, UPF", "GAFAT Parasoles Parabrisas Interior"),
            ("Mellerware - Freidora sin aceite Crunchy Plus 5.5L 1500W | 11 Menús", "Mellerware Freidora sin aceite Crunchy Plus 5.5L"),
            ("Makita DGA504Z - Miniamoladora 18V Litio 125mm BL, 18 V, Negro", "Makita DGA504Z Miniamoladora 18V Litio 125mm BL"),
            ("fischer Taco DuoPower, Gris Plus rojo T (Caja de 30 Tacos)", "fischer Taco DuoPower"),
        ):
            self.assertEqual(corto(largo), bien)

    def test_titular_con_rebaja_real_y_cabe_en_la_notificacion(self):
        self.assertEqual(titular("Parasol de techo VION", 20), "Parasol de techo VION, un 20 % menos")
        self.assertEqual(titular("Parasol de techo VION", 17, True), "Parasol de techo VION, 17 % bajo el PVPR")
        self.assertEqual(titular("Parasol de techo VION"), "Parasol de techo VION")
        self.assertLess(len(titular("Organizador " + "larguísimo " * 20, 45, True)), 78)

    def test_titulo_vacio_o_raro_no_rompe(self):
        for t in ("X", "【】 |", "(2 uds.) Funda", "para Tesla Model Y"):
            self.assertTrue(corto(t))


if __name__ == "__main__":
    unittest.main()

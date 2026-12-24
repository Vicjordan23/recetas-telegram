"""python3 -m unittest: mensajes de recetas y de ofertas del canal de Telegram."""
import unittest

import publicar_ofertas
import publicar_telegram as pt

URL = "https://recetasdeairfryer.com/gofres/?utm_source=telegram&utm_medium=social"


class Mensajes(unittest.TestCase):
    def test_receta_con_titular_y_enlace(self):
        t = pt.con_titular({"texto": f"¡Gofres & crema en Freidora de Aire! 🍰🔥 Crujientes 😋\n\n👉 {URL}", "url": URL})
        self.assertEqual(t.split("\n")[:2], ["🍰 <b>Gofres &amp; crema en Freidora de Aire</b>", "Crujientes 😋"])
        self.assertTrue(t.endswith('&amp;utm_medium=social">Ver la receta completa</a>'))

    def test_receta_con_dos_puntos(self):
        t = pt.con_titular({"texto": f"🥟 Samosas en freidora de aire: crujientes, caseras.\n{URL}", "url": URL})
        self.assertEqual(t.split("\n")[:2], ["<b>🥟 Samosas en freidora de aire</b>", "Crujientes, caseras."])

    def test_oferta(self):
        p = {"a": "B000000001", "t": "Taurus - Freidora de Aire 10L, 2800W", "p": 9000, "antes": 12000, "d": 25, "img": "x"}
        c = publicar_ofertas.mensaje(p, "23/12", "12:40")["caption"]
        self.assertTrue(c.startswith("🏷 <b>Taurus Freidora de Aire 10L, un 25 % menos</b>\n\n<b>90,00 €</b> (antes <s>120,00 €</s>)"))
        self.assertIn("del 23/12 a las 12:40; puede cambiar.", c)
        self.assertIn("(PVPR <s>", publicar_ofertas.mensaje(dict(p, pvpr=True), "23/12")["caption"])


if __name__ == "__main__":
    unittest.main()

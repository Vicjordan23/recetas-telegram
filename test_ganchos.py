"""python3 -m unittest: ganchos de los reels (mismo archivo en los 4 repos de los bots)."""
import unittest

import ganchos

FICHA = "Wallbox de 7,4 kW con cable de 7 m para coche eléctrico"


def g(formula="pregunta", hablado="¿Todavía cargas en un enchufe normal?", pantalla="¿Aún cargas en un enchufe?", nota=8):
    return {"formula": formula, "hablado": hablado, "pantalla": pantalla, "nota": nota}


class Ganchos(unittest.TestCase):
    def test_se_queda_con_la_mejor_nota(self):
        e = ganchos.elegir([g(nota=5), g("si te pasa", "Si cargar se te hace eterno, mira esto.", "¿Cargar es eterno?", 9)], FICHA)
        self.assertEqual((e["formula"], e["pantalla"]), ("si te pasa", "¿CARGAR ES ETERNO?"))

    def test_no_repite_formula_si_hay_otra(self):
        dos = [g(nota=10), g("deja de", "Deja de cargar en el enchufe de la cocina.", "Deja ese enchufe", 6)]
        self.assertEqual(ganchos.elegir(dos, FICHA, ["pregunta"])["formula"], "deja de")
        self.assertEqual(ganchos.elegir(dos[:1], FICHA, ["pregunta"])["formula"], "pregunta")

    def test_descarta_lo_que_no_se_puede_decir(self):
        malos = [g(hablado="Yo lo uso todos los días en casa."), g(hablado="¿Un chollo para tu coche eléctrico?"),
                 g(hablado="¿Cargas a 22 kW en casa?"), g(hablado="¿Un cable de 7 m para casa?"), g(pantalla="Una frase demasiado larga para leerla sin sonido"),
                 g(formula="inventada"), g(hablado="Hola"), g(pantalla="SOLO HOY"), {}, None, "texto"]
        for malo in malos:
            self.assertIsNone(ganchos.elegir([malo], FICHA), malo)
        self.assertIsNone(ganchos.elegir(None, FICHA))

    def test_toda_la_reserva_cumple_las_normas(self):
        for filas in ganchos._TIPOS.values():
            for _, opciones in filas:
                for formula, hablado, pantalla in opciones:
                    v = ganchos.valido({"formula": formula, "hablado": hablado, "pantalla": pantalla}, "V16")
                    self.assertIsNotNone(v, (hablado, pantalla))
                    self.assertEqual((v["hablado"], v["pantalla"]), (hablado, pantalla))

    def test_reserva_por_tipo_y_por_modelo(self):
        self.assertIn("enchufe", ganchos.reserva("voltio", "dé Wallbox 7,4 kW", "Wallbox", evitar=["si te pasa"])["hablado"])
        self.assertIn("Kia EV3", ganchos.reserva("voltio", "Pieza sin tipo", "Pieza", "Kia EV3", ["la pega"])["hablado"])
        self.assertIn("Pieza rara", ganchos.reserva("tesla", "Pieza rara", "Pieza rara")["hablado"])

    def test_reserva_manda_lo_que_se_nombra_antes(self):
        self.assertIn("balda", ganchos.reserva("brico", "Einhell Taladro percutor con batería y brocas", "x", evitar=["si te pasa"])["hablado"])
        self.assertIn("llega fría", ganchos.reserva("recetas", "Ninja freidora doble cesta", "x", evitar=["pregunta"])["hablado"])

    def test_recuerda_las_ultimas_formulas(self):
        ganchos._usadas.clear()
        cola = [{"gancho": {"formula": f}} for f in ("deja de", "llamada", "pregunta")] + [{"id": "espacio"}]
        self.assertEqual(ganchos.recientes(cola), ["llamada", "pregunta"])
        ganchos.apuntar(g("la pega"))
        self.assertEqual(ganchos.recientes(cola), ["pregunta", "la pega"])
        ganchos._usadas.clear()

    def test_el_encargo_no_ofrece_las_formulas_recientes(self):
        self.assertNotIn("«Deja de", ganchos.pedido(["deja de"]))


if __name__ == "__main__":
    unittest.main()

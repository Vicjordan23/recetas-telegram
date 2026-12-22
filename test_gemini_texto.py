"""Reparto de claves y reintentos de gemini_texto.py. Ejecutar: python3 -m unittest test_gemini_texto"""
import io
import json
import os
import unittest
import urllib.error
from unittest import mock

import gemini_texto as g


def error(codigo, cuota=""):
    return urllib.error.HTTPError("u", codigo, "", {}, io.BytesIO(json.dumps({"quotaId": cuota}).encode()))


class Reparto(unittest.TestCase):
    def setUp(self):
        g._agotadas.clear()
        self.reloj, self.hechas = 0.0, []

    def lanzar(self, claves, responder, cuantas=1, plazo=1500, **kw):
        """Pide con un Gemini de mentira: responder(n.º de petición, clave, modelo) devuelve el JSON o lanza el error."""
        def pedir(texto, clave, modelo, limite):
            self.hechas.append((clave, modelo))
            self.reloj += 1
            r = responder(len(self.hechas), clave, modelo)
            if isinstance(r, Exception):
                raise r
            return r

        def dormir(s):
            self.reloj += s
        with mock.patch.dict(os.environ, GEMINI_API_KEY=claves), mock.patch.object(g, "_pedir", pedir), \
                mock.patch.object(g.time, "monotonic", lambda: self.reloj), mock.patch.object(g.time, "sleep", dormir), \
                mock.patch("builtins.print"):
            salida = []
            for r in g.respuestas("x", hasta=self.reloj + plazo, **kw):
                salida.append(r[1])
                if len(salida) == cuantas:
                    break
            return salida

    def test_orden_de_las_claves(self):
        self.assertEqual(g.combinaciones(["a", "b", "c"])[0][1], "a")
        art = g.combinaciones(["a", "b", "c"], articulos=True)
        self.assertEqual(art[0][:2], (3, "c"))
        self.assertEqual({m for _, c, m in art if c == "a"}, set(g.LIGEROS))
        self.assertEqual(len(g.combinaciones(["a"], articulos=True)), len(g.MODELOS + g.LIGEROS))

    def test_saturado_espera_y_repite(self):
        total = len(g.combinaciones(["a", "b"]))
        self.assertEqual(self.lanzar("a, b", lambda i, c, m: error(503) if i <= total else {"ok": 1}), [{"ok": 1}])
        self.assertEqual(len(self.hechas), total + 1)

    def test_cuota_del_dia_no_se_repite(self):
        self.assertEqual(self.lanzar("a", lambda i, c, m: error(429, "RequestsPerDayPerProject")), [])
        self.assertEqual(len(self.hechas), len(g.combinaciones(["a"])))
        self.assertEqual(self.lanzar("a", lambda i, c, m: {"ok": 1}), [])

    def test_cuota_por_minuto_si_se_repite(self):
        total = len(g.combinaciones(["a"]))
        self.assertEqual(self.lanzar("a", lambda i, c, m: error(429, "PerMinute") if i <= total else {"ok": 1}), [{"ok": 1}])

    def test_si_una_respuesta_no_vale_da_la_del_siguiente(self):
        self.assertEqual(self.lanzar("a", lambda i, c, m: {"n": i}, cuantas=2), [{"n": 1}, {"n": 2}])

    def test_se_para_al_acabar_el_plazo_y_sin_claves(self):
        self.assertEqual(self.lanzar("a", lambda i, c, m: TimeoutError(), plazo=100), [])
        self.assertLess(self.reloj, 110)
        self.assertEqual(self.lanzar("", lambda i, c, m: {"ok": 1}), [])


if __name__ == "__main__":
    unittest.main()

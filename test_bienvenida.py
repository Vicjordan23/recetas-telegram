"""Pruebas sin red de bienvenida.py: python3 -m unittest"""
import json
import sys
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent
RAIZ = RAIZ if (RAIZ / "bienvenida.py").exists() else RAIZ.parent
sys.path.insert(0, str(RAIZ))
import bienvenida as b  # noqa: E402

CFG = json.loads((RAIZ / "bienvenida.json").read_text(encoding="utf-8"))
LISTA = [("Producto de prueba con un título muy largo & raro, negro", f"https://www.amazon.es/dp/B00000000{i}?tag=x-21") for i in range(5)]
MIERCOLES = datetime(2026, 12, 23, 12, 0)


class Bienvenida(unittest.TestCase):
    def lanzar(self, fijado, *args, fallo=None):
        """Ejecuta main() con Telegram simulado. Devuelve los métodos llamados."""
        llamadas = []

        def tg(metodo, campos, archivo=None):
            llamadas.append(metodo)
            if metodo == fallo:
                return {"ok": False, "description": "not enough rights"}
            return {"ok": True, "result": {"pinned_message": fijado} if metodo == "getChat" else {"message_id": 7}}

        with mock.patch.object(b, "telegram", tg), mock.patch.object(b, "elegir", lambda: LISTA), \
                mock.patch.object(b, "datetime", mock.Mock(now=lambda z: MIERCOLES)), mock.patch.object(sys, "argv", ["b", *args]), \
                mock.patch.object(sys, "stdout", mock.Mock()):
            try:
                b.main()
            except SystemExit:
                llamadas.append("error")
        return llamadas

    def test_semana(self):
        self.assertEqual(b.semana(date(2026, 12, 23)), "21 al 27 de diciembre")
        self.assertEqual(b.semana(date(2026, 12, 31)), "28 de diciembre al 3 de enero")

    def test_texto_cabe_lleva_aviso_y_no_lleva_precios(self):
        t = b.construir(CFG, LISTA, date(2026, 12, 23))
        self.assertLessEqual(len(b.visible(t)), b.LIMITE)
        self.assertIn(b.AFILIADO, t)
        self.assertIn("5. ", t)
        self.assertNotIn("€", t)
        self.assertLessEqual(len(CFG["descripcion"]), 255)
        self.assertTrue((RAIZ / "regalo" / CFG["pdf"]).exists())

    def test_sin_crear_no_manda_nada_si_lo_fijado_es_otro(self):
        self.assertEqual(self.lanzar({"text": "otro"}), ["getChat"])
        self.assertEqual(self.lanzar({}), ["getChat"])

    def test_crear_manda_fija_y_describe(self):
        self.assertEqual(self.lanzar({}, "--crear"), ["getChat", "sendDocument", "pinChatMessage", "setChatDescription"])

    def test_si_no_puede_fijar_lo_borra(self):
        self.assertEqual(self.lanzar({}, "--crear", fallo="pinChatMessage"), ["getChat", "sendDocument", "pinChatMessage", "deleteMessage", "error"])

    def test_cambia_una_vez_por_semana(self):
        fijado = {"message_id": 7, "document": {"file_name": CFG["pdf"]}, "caption": "Destacados del 14 al 20 de diciembre"}
        self.assertEqual(self.lanzar(fijado), ["getChat", "editMessageCaption"])
        self.assertEqual(self.lanzar({**fijado, "caption": "Destacados del 21 al 27 de diciembre"}), ["getChat"])


if __name__ == "__main__":
    unittest.main()

"""En el TikTok de Recetas solo salen los reels 3D de humor (ids «video-…»)."""
import os
import unittest
from datetime import datetime
from unittest import mock

import publicar_tiktok as pt


def enviados(cola, ahora):
    salida = []
    with mock.patch.dict(os.environ, {"BUFFER_API_KEY": "x"}), \
            mock.patch.object(pt, "leer", lambda ruta, defecto: cola if ruta.name == "cola.json" else {}), \
            mock.patch.object(pt, "ahora_madrid", lambda: ahora), \
            mock.patch.object(pt, "canal_tiktok", lambda: {"id": "c"}), \
            mock.patch.object(pt, "guardar", lambda estado: None), \
            mock.patch.object(pt, "crear", lambda canal, e: salida.append(e["id"]) or "1"):
        pt.main([])
    return salida


def reel(id_):
    return {"id": id_, "desde": "2026-12-25 12:00", "video": "v.mp4", "tiktok": "texto"}


class SoloHumor(unittest.TestCase):
    ahora = datetime(2026, 12, 25, 12, 10)

    def test_no_salen_espacio_ni_producto(self):
        cola = [reel("extra-2026-12-25-1-ESPACIO"), reel("extra-2026-12-25-2-B0CY2WGWC6"), reel("dia-2026-12-25-1-B0X")]
        self.assertEqual(enviados(cola, self.ahora), [])

    def test_sale_el_de_humor_aunque_haya_otros_antes(self):
        cola = [reel("dia-2026-12-25-1-B0X"), reel("extra-2026-12-25-1-ESPACIO"), reel("video-navidad-recetas")]
        self.assertEqual(enviados(cola, self.ahora), ["video-navidad-recetas"])


if __name__ == "__main__":
    unittest.main()

import json
import os
import unittest
from datetime import datetime, timezone
from unittest import mock

import metricas_redes as m

AHORA = datetime(2026, 12, 30, 12, tzinfo=timezone.utc)


class Pruebas(unittest.TestCase):
    def test_mensajes_de_la_semana_o_el_ultimo(self):
        f = lambda fecha, i, estado="enviado": {"estado": estado, "fecha": fecha, "id": i}
        self.assertEqual(m.mensajes_x({"twitter": {"a": f("2026-12-30", "1"), "b": f("2026-12-25", "2"), "c": f("2026-12-01", "3"), "d": f("2026-12-29", "4", "revisar")}}, AHORA), ["1", "2"])
        self.assertEqual(m.mensajes_x({"twitter": {"c": f("2026-12-05", "3"), "e": f("2026-12-03", "5")}}, AHORA), ["3"])
        self.assertEqual(m.mensajes_x({}, AHORA), [])

    def test_red_sin_variable_no_se_mira_y_un_fallo_deja_lo_anterior(self):
        def cae(_):
            raise RuntimeError("caído")
        with mock.patch.dict(os.environ, {"PINTEREST_USUARIO": "x"}, clear=True), mock.patch.dict(m.REDES, {"pinterest": (cae, "PINTEREST_USUARIO")}):
            d = m.medir({"pinterest": {"seguidores": 6, "leido": "antes", "error": None}}, AHORA)
        self.assertIsNone(d["youtube"])
        self.assertIsNone(d["x"])
        self.assertEqual(d["pinterest"], {"seguidores": 6, "leido": "antes", "error": "caído"})

    def test_youtube_suma_solo_la_semana(self):
        video = lambda fecha, n: {"snippet": {"publishedAt": fecha}, "statistics": {"viewCount": str(n), "likeCount": "1"}}

        def pedir(url, datos=None, cabeceras=None):
            if "oauth2" in url:
                return {"access_token": "t"}
            if "/channels" in url:
                return {"items": [{"snippet": {"customUrl": "@marca"}, "statistics": {"subscriberCount": "3", "videoCount": "2", "viewCount": "90"}, "contentDetails": {"relatedPlaylists": {"uploads": "U"}}}]}
            if "/playlistItems" in url:
                return {"items": [{"contentDetails": {"videoId": "a"}}, {"contentDetails": {"videoId": "b"}}]}
            return {"items": [video("2026-12-29T10:00:00Z", 40), video("2026-11-01T10:00:00Z", 50)]}
        claves = {"YOUTUBE_CLIENTE": json.dumps({"installed": {"client_id": "i", "client_secret": "s"}}), "YOUTUBE_TOKEN": json.dumps({"refresh_token": "r"})}
        with mock.patch.dict(os.environ, claves, clear=True), mock.patch.object(m, "pedir", pedir):
            d = m.youtube(AHORA)
        self.assertEqual((d["usuario"], d["seguidores"], d["vistas_total"], d["recientes"], d["vistas"], d["ultimo"]), ("marca", 3, 90, 1, 40, "2026-12-29T10:00:00Z"))


if __name__ == "__main__":
    unittest.main()

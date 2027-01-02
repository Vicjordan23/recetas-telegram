"""python3 -m unittest test_publicar_reels: Instagram baja el vídeo de su dirección cuando la subida directa falla."""
import os
import unittest
from unittest import mock

import publicar_reels as pr


class Instagram(unittest.TestCase):
    def probar(self, url, fallo='Meta devolvio 400: {"type":"ProcessingFailedError"}'):
        llamadas = []

        def llamar(u, token, datos=None, cabeceras=None, cuerpo=None):
            llamadas.append(u)
            if cuerpo is not None:
                if fallo:
                    raise pr.Fallo(fallo)
                return {"success": True}
            if "media_publish" in u:
                return {"id": "publicado-" + datos["creation_id"]}
            if "upload_type=resumable" in u:
                return {"id": "c1", "uri": "https://subida"}
            if "video_url=" in u:
                return {"id": "c2"}
            return {"status_code": "FINISHED", "caption": "x"}

        video = pr.Video(b"mp4")
        video.url = url
        with mock.patch.dict(os.environ, {"IG_USER_ID": "1"}):
            return pr.preparar_instagram(video, "hola", "t", llamar, lambda s: None)(), llamadas

    def test_usa_la_direccion(self):
        id_, llamadas = self.probar("https://x/v.mp4")
        self.assertEqual(id_, "publicado-c2")
        self.assertEqual(sum("media_publish" in u for u in llamadas), 1)

    def test_subida_normal(self):
        id_, llamadas = self.probar("https://x/v.mp4", fallo="")
        self.assertEqual(id_, "publicado-c1")
        self.assertFalse(any("video_url" in u for u in llamadas))

    def test_otros_fallos_siguen_fallando(self):
        with self.assertRaises(pr.Fallo):
            self.probar("")
        with self.assertRaises(pr.Fallo):
            self.probar("https://x/v.mp4", fallo="Meta devolvio 401")


if __name__ == "__main__":
    unittest.main()

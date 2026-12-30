import copy
import os
import unittest
from unittest import mock

import publicar_redes_buffer as p

E = {"id": "video-x", "desde": "2026-12-30 10:00", "video": "reels/video-x.mp4", "instagram": "Hola <b> 🔌\nmás",
     "facebook": "Hola\n\nChiste\n\n🌐 https://chollovoltio.es/?utm_source=facebook&utm_medium=reel\n\nAnimación 3D con voces creadas con IA.\n#uno #dos"}
FB = {"video-x": {"facebook": {"estado": "publicado"}}}
HOY = "2026-12-30"


class Pruebas(unittest.TestCase):
    def test_toca(self):
        self.assertEqual(p.toca([E], FB, {}, HOY), E)
        self.assertIsNone(p.toca([E], {}, {}, HOY))               # aún no ha salido en Facebook
        self.assertIsNone(p.toca([E], FB, {}, "2026-12-31"))      # nada de atrasos
        self.assertIsNone(p.toca([dict(E, id="dia-x")], FB, {}, HOY))
        for estado in ("enviado", "revisar"):
            self.assertIsNone(p.toca([E], FB, {"video-x": {"estado": estado}}, HOY))
        self.assertEqual(p.toca([E], FB, {"video-x": {"estado": "rechazado", "intentos": 2}}, HOY), E)
        self.assertIsNone(p.toca([E], FB, {"video-x": {"estado": "rechazado", "intentos": 3}}, HOY))

    def test_canal_solo_de_la_marca(self):
        lista = [{"id": "1", "name": "chollesla", "service": "threads"}, {"id": "2", "name": "chollo.brico", "service": "threads"}]
        self.assertEqual(p.elegir(lista, "threads", "brico")["id"], "2")
        self.assertIsNone(p.elegir(lista, "threads", "voltio"))
        self.assertIsNone(p.elegir(lista, "threads", ""))
        self.assertIsNone(p.elegir(lista, "youtube", "brico"))

    def test_textos(self):
        t = p.texto_para("threads", E)
        self.assertIn("utm_source=threads", t)
        self.assertNotIn("#uno", t)
        largo = dict(E, facebook=E["facebook"].replace("Chiste", "Chiste " * 90))
        t = p.texto_para("threads", largo)
        self.assertLessEqual(len(t), 500)
        self.assertIn("https://", t)
        self.assertIn("IA", t)
        self.assertIn("#uno", p.texto_para("youtube", E))
        self.assertEqual(p.titulo(E), "Hola b 🔌 #Shorts")
        self.assertLessEqual(len(p.titulo({"instagram": "palabra " * 40})), 100)

    def corre(self, canales, respuesta, estado=None):
        guardados = []
        env = {"BUFFER_MARCA": "voltio", "BUFFER_REDES": "youtube", "GITHUB_REPOSITORY": "a/b"}
        datos = {"redes_buffer.json": estado or {}, "cola.json": [E], "publicados.json": FB}
        with mock.patch.dict(os.environ, env), mock.patch.object(p, "leer", lambda r, d: datos[r.name]), \
                mock.patch.object(p, "canales", return_value=canales) as c, \
                mock.patch.object(p, "guardar", lambda e: guardados.append(copy.deepcopy(e))), \
                mock.patch.object(p, "ahora_madrid", lambda: __import__("datetime").datetime(2026, 12, 30, 12)), \
                mock.patch.object(p, "pedir", return_value={"createPost": respuesta}) as envio:
            p.main([])
        return guardados, envio, c

    def test_envio(self):
        g, envio, _ = self.corre([{"id": "9", "name": "Chollo Voltio", "service": "youtube"}], {"post": {"id": "77"}})
        self.assertEqual(g[0]["youtube"]["video-x"]["estado"], "revisar")
        self.assertEqual(g[-1]["youtube"]["video-x"]["estado"], "enviado")
        d = envio.call_args[0][1]["input"]
        self.assertEqual((d["channelId"], d["metadata"]["youtube"]["type"]), ("9", "short"))
        self.assertTrue(d["assets"][0]["video"]["url"].endswith("a/b/main/reels/video-x.mp4"))

    def test_x(self):
        e = {"id": "video-x", "video": "https://a/b.mp4", "instagram": "Hola",
             "facebook": "El gancho 🌨️\n\n" + "palabra " * 40 + "\n\n🌐 Web: https://chollesla.es/?utm_source=facebook&utm_medium=reel\n"
                         "📢 Telegram: https://t.me/chollesla\n\nAnimación creada con IA.\n#Tesla"}
        d = p.datos("twitter", "c", e)
        self.assertEqual(d["metadata"], {"twitter": {"isAiGenerated": True}})
        self.assertEqual(d["text"], "El gancho 🌨️\n\n👉 https://chollesla.es/?utm_source=x&utm_medium=reel\nVídeo creado con IA.")
        e["facebook"] = "palabra " * 80
        self.assertLessEqual(p.largo_x(p.datos("twitter", "c", e)["text"]), 280)

    def test_rechazo_y_sin_canal(self):
        g, _, _ = self.corre([{"id": "9", "name": "Voltio", "service": "youtube"}], {"message": "no"})
        self.assertEqual(g[-1]["youtube"]["video-x"]["estado"], "rechazado")
        g, envio, _ = self.corre([], {})
        self.assertEqual(g[-1]["sin_canal"], {"youtube": HOY})
        envio.assert_not_called()
        g, _, c = self.corre([], {}, {"sin_canal": {"youtube": HOY}})
        c.assert_not_called()                                     # no gasta consultas de Buffer el resto del día


if __name__ == "__main__":
    unittest.main()

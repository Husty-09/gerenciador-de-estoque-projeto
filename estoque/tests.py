import json
from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from .models import Categoria, Produto

class InventarioTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user("operador", password="senha-de-teste")
        cls.cat = Categoria.objects.create(nome="Elétrica")

    def setUp(self):
        self.client.force_login(self.user)
        self.produto = dict(sku="ab-01", nome="Cabo", categoria_id=self.cat.pk, saldo=6, minimo=2)

    def enviar(self, method, path, dados):
        return self.client.generic(method, "/api/"+path, json.dumps(dados), content_type="application/json")

    def test_login_logout(self):
        self.client.logout()
        self.assertEqual(self.enviar("POST","login",{"usuario":"operador","senha":"incorreta"}).status_code,401)
        self.assertEqual(self.enviar("POST","login",{"usuario":"operador","senha":"senha-de-teste"}).status_code,200)
        self.assertEqual(self.client.get("/api/produtos").status_code,200)
        self.client.post("/api/logout")
        self.assertEqual(self.client.get("/api/produtos").status_code,401)

    def test_csrf(self):
        client = Client(enforce_csrf_checks=True)
        dados = {"usuario":"operador","senha":"senha-de-teste"}
        self.assertEqual(client.post("/api/login", dados, content_type="application/json").status_code,403)

    def test_crud_produto(self):
        r = self.enviar("POST","produtos",self.produto)
        self.assertEqual(r.status_code,201)
        path = "produtos/"+str(r.json()["id"])
        self.assertEqual(self.client.get("/api/"+path).json()["sku"],"AB-01")
        self.assertEqual(self.enviar("PUT",path,self.produto | {"saldo":0}).json()["saldo"],0)
        self.assertEqual(self.client.delete("/api/"+path).status_code,200)
        self.assertEqual(self.client.get("/api/"+path).status_code,404)

    def test_crud_categoria(self):
        r = self.enviar("POST","categorias",{"nome":"Ferragens"})
        self.assertEqual(r.status_code,201)
        path = "categorias/"+str(r.json()["id"])
        self.assertEqual(self.client.get("/api/"+path).json()["nome"],"Ferragens")
        self.assertEqual(self.enviar("PUT",path,{"nome":"Fixadores"}).json()["nome"],"Fixadores")
        self.assertEqual(self.client.delete("/api/"+path).status_code,200)

    def test_sku_unico(self):
        self.enviar("POST","produtos",self.produto)
        self.assertEqual(self.enviar("POST","produtos",self.produto | {"sku":"AB-01"}).status_code,409)
        self.assertEqual(Produto.objects.count(),1)

    def test_saldo_negativo(self):
        self.assertEqual(self.enviar("POST","produtos",self.produto | {"saldo":-1}).status_code,422)
        self.assertFalse(Produto.objects.exists())

    def test_categoria_em_uso(self):
        self.enviar("POST","produtos",self.produto)
        self.assertEqual(self.client.delete(f"/api/categorias/{self.cat.pk}").status_code,409)

    def test_documentacao(self):
        paths=self.client.get("/api/openapi.json").json()["paths"]
        self.assertIn("/api/produtos/{id}",paths)

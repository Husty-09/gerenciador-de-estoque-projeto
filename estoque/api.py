from typing import Annotated
from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_protect
from ninja import NinjaAPI, Schema, Field
from ninja.security import django_auth
from pydantic import StringConstraints
from .models import Categoria, Produto

api = NinjaAPI(title="Estoque | API do operador", version="1.0", auth=django_auth)
Nome = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
class Credenciais(Schema):
    usuario: str
    senha: str
class CategoriaIn(Schema):
    nome: Nome
class CategoriaOut(CategoriaIn):
    id: int
class ProdutoIn(Schema):
    nome: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    sku: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40)]
    categoria_id: int
    saldo: int = Field(ge=0, le=2147483647)
    minimo: int = Field(ge=0, le=2147483647)
class ProdutoOut(ProdutoIn):
    id: int

@api.exception_handler(IntegrityError)
def conflito(request, exc):
    return JsonResponse({"detail":"Registro duplicado ou vínculo que impede a operação."}, status=409)

@api.post("/login", auth=None, tags=["Sessão"], summary="Abrir sessão com usuário e senha")
@csrf_protect
def entrar(request, dados: Credenciais):
    user = authenticate(request, username=dados.usuario, password=dados.senha)
    if user is None:
        return JsonResponse({"detail":"Credenciais inválidas."}, status=401)
    login(request, user)
    return JsonResponse({"usuario":user.get_username()})

@api.post("/logout", tags=["Sessão"], summary="Encerrar sessão")
def sair(request):
    logout(request)
    return {"ok":True}

@api.get("/categorias", response=list[CategoriaOut], tags=["Categorias"])
def listar_categorias(request):
    return Categoria.objects.order_by("nome")

@api.post("/categorias", response={201:CategoriaOut}, tags=["Categorias"])
def criar_categoria(request, dados: CategoriaIn):
    return 201, Categoria.objects.create(**dados.dict())

@api.get("/categorias/{id}", response=CategoriaOut, tags=["Categorias"])
def consultar_categoria(request, id: int):
    return get_object_or_404(Categoria, pk=id)

@api.put("/categorias/{id}", response=CategoriaOut, tags=["Categorias"])
def editar_categoria(request, id: int, dados: CategoriaIn):
    categoria = get_object_or_404(Categoria, pk=id)
    categoria.nome = dados.nome
    categoria.save(update_fields=["nome"])
    return categoria

@api.delete("/categorias/{id}", tags=["Categorias"])
def excluir_categoria(request, id: int):
    get_object_or_404(Categoria, pk=id).delete()
    return {"ok":True}

@api.get("/produtos", response=list[ProdutoOut], tags=["Produtos"])
def listar_produtos(request):
    return Produto.objects.order_by("nome", "id")

def campos_produto(dados):
    campos = dados.dict()
    get_object_or_404(Categoria, pk=dados.categoria_id)
    campos["sku"] = dados.sku.upper()
    return campos

@api.post("/produtos", response={201:ProdutoOut}, tags=["Produtos"])
@transaction.atomic
def criar_produto(request, dados: ProdutoIn):
    return 201, Produto.objects.create(**campos_produto(dados))

@api.get("/produtos/{id}", response=ProdutoOut, tags=["Produtos"])
def consultar_produto(request, id: int):
    return get_object_or_404(Produto, pk=id)

@api.put("/produtos/{id}", response=ProdutoOut, tags=["Produtos"])
@transaction.atomic
def editar_produto(request, id: int, dados: ProdutoIn):
    produto = get_object_or_404(Produto.objects.select_for_update(), pk=id)
    campos = campos_produto(dados)
    for campo, valor in campos.items():
        setattr(produto, campo, valor)
    produto.save()
    return produto

@api.delete("/produtos/{id}", tags=["Produtos"])
def excluir_produto(request, id: int):
    get_object_or_404(Produto, pk=id).delete()
    return {"ok":True}

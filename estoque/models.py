from django.db import models

class Categoria(models.Model):
    nome = models.CharField(max_length=80, unique=True)

class Produto(models.Model):
    sku = models.CharField(max_length=40, unique=True)
    nome = models.CharField(max_length=120)
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT)
    saldo = models.PositiveIntegerField()
    minimo = models.PositiveIntegerField()

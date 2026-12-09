# Gerenciador de estoque
Aplicação para operadores de almoxarifado manterem categorias, produtos, saldos contados e níveis mínimos. Cada produto apresenta a indicação **Repor** quando o saldo é igual ou inferior ao mínimo.

## Executar com Docker
Requisitos: Docker com Compose e porta local 8000 disponível. Crie um arquivo `.env` na raiz com duas linhas, `SECRET_KEY=...` e `POSTGRES_PASSWORD=...`. Substitua cada valor por um segredo aleatório distinto, por exemplo a saída de `python -c "import secrets; print(secrets.token_urlsafe(48))"`.

```sh
docker compose up --build -d
docker compose exec web python manage.py createsuperuser
```

Abra [a aplicação](http://127.0.0.1:8000), entre com as credenciais criadas, cadastre uma categoria e depois um produto. Edite o saldo contado para atualizar a indicação de reposição. Para excluir uma categoria, primeiro exclua ou reclassifique os produtos vinculados. O botão Sair encerra a sessão.

## API e arquitetura
A [interface Swagger](http://127.0.0.1:8000/api/docs) e o [contrato OpenAPI](http://127.0.0.1:8000/api/openapi.json) acompanham o servidor. A tela inicial fornece o cookie CSRF. Requisições de escrita enviam seu valor em `X-CSRFToken` e preservam os cookies da sessão. Login recebe JSON com `usuario` e `senha`. Os recursos `/api/categorias` e `/api/produtos` aceitam GET e POST. Os caminhos com `/{id}` aceitam GET, PUT e DELETE. O corpo de produto inclui nome, sku, categoria_id, saldo e minimo.

A interface HTML usa a API Django Ninja. Os esquemas validam entradas e as operações coordenam o ORM Django. O PostgreSQL aplica unicidade e integridade referencial. O Gunicorn serve a aplicação e o Compose coordena a inicialização após a verificação de saúde do banco. O volume nomeado mantém os dados após `docker compose down`. A porta HTTP fica restrita ao computador local.

## Verificar e distribuir
```sh
docker compose exec web python manage.py check
docker compose exec web python manage.py makemigrations --check --dry-run
docker compose exec web python manage.py test -v 2
```

O workflow em `.github/workflows/entrega.yml` constrói a imagem, aplica migrações, testa contra PostgreSQL e consulta o contrato servido por HTTP. Em push aprovado em main, o job CD empacota os arquivos versionados e envia o ZIP aos artefatos da execução. O ambiente de execução demonstrado é local.

## Entregáveis
- [Requisitos de negócio](output/pdf/BRD.pdf)
- [Especificação do software](output/pdf/ERS.pdf)
- [Evidências de execução](output/pdf/Evidencias.pdf)
- [Cronograma e responsabilidades](docs/planejamento.md)
- [Diagramas do projeto](docs/diagramas.md)

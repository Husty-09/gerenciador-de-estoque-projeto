# Modelos do almoxarifado
## Casos de uso
```mermaid
flowchart LR
  O[Operador] --> A([Abrir e encerrar sessão])
  O --> B([Gerenciar categorias])
  O --> C([Gerenciar produtos])
  O --> D([Conferir necessidade de reposição])
```
## Classes de domínio
```mermaid
classDiagram
  Categoria "1" <-- "0..*" Produto : pertence
  class Categoria {
    int id
    string nome
  }
  class Produto {
    int id
    string sku
    string nome
    int saldo
    int minimo
  }
```
## Entidade-relacionamento
```mermaid
erDiagram
  CATEGORIA ||--o{ PRODUTO : classifica
  CATEGORIA {
    bigint id PK
    varchar nome UK
  }
  PRODUTO {
    bigint id PK
    bigint categoria_id FK
    varchar sku UK
    varchar nome
    integer saldo
    integer minimo
  }
```
## Sequência de atualização
```mermaid
sequenceDiagram
  actor O as Operador
  participant UI as Tela
  participant API as API autenticada
  participant DB as PostgreSQL
  O->>UI: Confirma novo saldo
  UI->>API: PUT /api/produtos/{id} com sessão e CSRF
  API->>DB: Bloqueia produto, valida categoria e grava
  DB-->>API: Confirma transação
  API-->>UI: 200 com produto atualizado
  UI->>API: Consulta catálogo atualizado
  UI-->>O: Exibe saldo e indicação de reposição
```

# Como apresentar o gerenciador de estoque

**Matheus Calonico e Henrique Bittencourt** · Roteiro de 6 minutos

Use o BRD para apresentar o problema, demonstre uma conferência de estoque pela tela e mostre o mesmo produto na API. Termine com as evidências dos testes.

## 1. Preparar o outro PC antes da apresentação

1. Leve o ZIP completo, extraia os arquivos e abra a pasta que contém `compose.yaml` e `manage.py`.
2. No Windows, inicie o Docker Desktop e aguarde o mecanismo Docker ficar pronto. Faça a primeira instalação com internet para baixar as imagens e dependências.
3. Abra o PowerShell nessa pasta. Para criar o arquivo de configuração na primeira instalação, execute o bloco abaixo. Se o arquivo já existir, o bloco preserva os valores.

   ```powershell
   if (-not (Test-Path -LiteralPath .env)) {
       $chave = [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')
       $senhaBanco = [guid]::NewGuid().ToString('N')
       Set-Content -LiteralPath .env -Encoding ascii -Value @(
           "SECRET_KEY=$chave"
           "POSTGRES_PASSWORD=$senhaBanco"
       )
   }
   ```

4. Inicie os serviços e confira o estado dos containers.

   ```powershell
   docker compose up --build -d
   docker compose ps
   ```

5. Crie a conta que você usará na tela de login. Execute este comando uma vez e guarde o usuário e a senha escolhidos.

   ```powershell
   docker compose exec web python manage.py createsuperuser
   ```

6. Abra a [aplicação](http://127.0.0.1:8000) e teste o login. Abra também o [Swagger](http://127.0.0.1:8000/api/docs) e confira se a lista de operações aparece. Esses endereços funcionam no computador que está executando o projeto.
7. Para o ensaio, use um SKU diferente do exemplo da apresentação. Ao terminar, saia da conta para começar a demonstração pela tela de login. Se reiniciar o PC, abra o Docker Desktop e execute `docker compose up -d` na mesma pasta.

## 2. Conduzir a demonstração

| Tempo | Ação | Ponto a explicar |
|---|---|---|
| 0:00–0:45 | Abra os objetivos no [BRD](output/pdf/BRD.pdf). | “Ao terminar a contagem física, como o operador sabe quais itens precisa repor?” |
| 0:45–2:15 | Entre na aplicação, crie a categoria **Oficina** e cadastre **Correia dentada**, SKU **MT-01**, saldo **3** e mínimo **5**. | A listagem mostra **Repor** porque o saldo está abaixo do mínimo. |
| 2:15–3:00 | Edite o saldo para **5** e depois para **6**. | No limite, a situação continua **Repor**. Com seis unidades, muda para **Regular**. |
| 3:00–4:15 | Tente excluir **Oficina** e confirme a tentativa. Mostre a mensagem de conflito. Crie **Manutenção**, edite o produto para transferi-lo e então exclua **Oficina**. | O sistema protege a classificação do produto e permite excluir a categoria quando ela fica livre. |
| 4:15–5:15 | Mostre no Swagger as operações GET e PUT de produtos. No mesmo navegador autenticado, abra a [resposta da API em JSON](http://127.0.0.1:8000/api/produtos). | Localize o SKU **MT-01**, o saldo **6** e o mínimo **5**. São os dados que os colegas acabaram de ver na tela. |
| 5:15–6:00 | Abra a página **Testes e distribuição** do [relatório de evidências](output/pdf/Evidencias.pdf). | Mostre os oito testes aprovados e explique que a CI verifica a aplicação e o CD disponibiliza o ZIP. |

## 3. Responder às perguntas e contornar imprevistos

- **Como a regra foi especificada?** Abra a seção 5 da [ERS](output/pdf/ERS.pdf). A regra RN05 explica por que a igualdade ainda exige reposição.
- **Como comprovar os testes ao vivo?** Com os containers em execução, rode `docker compose exec web python manage.py test -v 2`. A suíte usa um banco de teste separado dos dados da demonstração.
- **A API respondeu com 401?** Faça login na aplicação e reabra o link do JSON no mesmo navegador, usando o mesmo endereço `127.0.0.1`.
- **O Docker não está disponível no laboratório?** Use o [relatório de evidências](output/pdf/Evidencias.pdf). As figuras 4 a 6 mostram os três saldos e a figura 7 mostra o produto após a transferência. Esses PDFs abrem diretamente da pasta extraída.

Depois da apresentação, execute `docker compose stop` para parar os serviços e manter os dados para a próxima demonstração.

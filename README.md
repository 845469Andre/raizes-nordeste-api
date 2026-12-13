# API de Gestão de Estoque por Unidade — Raízes do Nordeste

Projeto Back-End desenvolvido em **Python 3.12 + FastAPI + SQLAlchemy**. Fluxo crítico: controle de estoque por unidade. Também estão implementados os pedidos multicanal (`canalPedido`) e o pagamento mock. O programa de fidelização está documentado como proposta no relatório (PDF).

## Como rodar o projeto (Python 3.12)

1. Crie e ative um ambiente virtual:
   ```bash
   # Windows:
   py -3.12 -m venv .venv
   .venv\Scripts\activate
   # Linux/Mac:
   python3.12 -m venv .venv
   source .venv/bin/activate
   ```

2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure as variáveis de ambiente:
   ```bash
   cp .env.example .env
   ```

4. Inicie o servidor:
   ```bash
   uvicorn app.main:app --reload
   ```

5. Acesse a documentação interativa (Swagger):
   - `http://127.0.0.1:8000/docs`

## Usuários iniciais (criados automaticamente no primeiro start)
- **Gerente:** `gerente@raizes.com` / senha: `123456` (pode cadastrar unidades/produtos, registrar ENTRADA e SAIDA, consultar histórico)
- **Atendente:** `atendente@raizes.com` / senha: `123456` (pode consultar saldo e registrar apenas SAIDA)

## Rodar testes automatizados
```bash
pytest -v
```

## Evidências do projeto

* Coleção Postman: pasta `postman/`
* DER (modelo de dados): pasta `docs/`
* Swagger: `http://127.0.0.1:8000/docs`
* As senhas dos usuários iniciais servem apenas para desenvolvimento.

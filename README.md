# API de Gestão de Estoque por Unidade — Raízes do Nordeste

Projeto Back-End desenvolvido em **Python 3.12 + FastAPI + SQLAlchemy** (MVP: Controle de Estoque por Unidade + fluxo mínimo evolutivo de `canalPedido` e pagamento mock).

## Como rodar o projeto (Python 3.12)

1. Crie e ative um ambiente virtual:
   ```bash
   python3.12 -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux/Mac:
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

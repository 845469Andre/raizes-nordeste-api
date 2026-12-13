import os
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///./test_raizes.db"
if os.path.exists("./test_raizes.db"):
    os.remove("./test_raizes.db")

from app.main import app
from app.infrastructure.database import engine


def test_fluxo_estoque_e_evolutivo():
    with TestClient(app) as c:
        token_gerente = c.post("/auth/login", json={"email": "gerente@raizes.com", "senha": "123456"}).json()["access_token"]
        token_atendente = c.post("/auth/login", json={"email": "atendente@raizes.com", "senha": "123456"}).json()["access_token"]

        headers_gerente = {"Authorization": f"Bearer {token_gerente}"}
        headers_atendente = {"Authorization": f"Bearer {token_atendente}"}

        # 1. Atendente NÃO pode registrar ENTRADA (403 Forbidden)
        resp_entrada_negada = c.post(
            "/estoque/movimentacoes",
            json={"unidade_id": 1, "produto_id": 1, "tipo": "ENTRADA", "quantidade": 5},
            headers=headers_atendente,
        )
        assert resp_entrada_negada.status_code == 403
        assert resp_entrada_negada.json()["erro"]["codigo"] == "PERMISSAO_NEGADA"

        # 2. Gerente registra ENTRADA de 5 unidades (saldo inicial 10 -> 15)
        resp_entrada = c.post(
            "/estoque/movimentacoes",
            json={"unidade_id": 1, "produto_id": 1, "tipo": "ENTRADA", "quantidade": 5, "observacao": "Reposição"},
            headers=headers_gerente,
        )
        assert resp_entrada.status_code == 201
        assert resp_entrada.json()["saldo_atualizado"] == 15

        # 3. Atendente registra SAIDA de 3 unidades (saldo 15 -> 12)
        resp_saida = c.post(
            "/estoque/movimentacoes",
            json={"unidade_id": 1, "produto_id": 1, "tipo": "SAIDA", "quantidade": 3, "observacao": "Venda balcão"},
            headers=headers_atendente,
        )
        assert resp_saida.status_code == 201
        assert resp_saida.json()["saldo_atualizado"] == 12

        # 4. Tentativa de SAIDA maior que o saldo disponível (409 Conflict)
        resp_saldo_insuf = c.post(
            "/estoque/movimentacoes",
            json={"unidade_id": 1, "produto_id": 1, "tipo": "SAIDA", "quantidade": 999},
            headers=headers_atendente,
        )
        assert resp_saldo_insuf.status_code == 409
        assert resp_saldo_insuf.json()["erro"]["codigo"] == "SALDO_INSUFICIENTE"

        # 5. Paginação e filtro em /produtos e /estoque/movimentacoes
        assert c.get("/produtos?page=1&limit=1", headers=headers_gerente).status_code == 200
        assert len(c.get("/produtos?page=1&limit=1", headers=headers_gerente).json()) == 1
        assert c.get("/estoque/movimentacoes?unidade_id=1&produto_id=1&page=1&limit=5", headers=headers_gerente).status_code == 200

        # 6. T13: Pedido com canalPedido inválido (422)
        resp_canal_inv = c.post("/pedidos", json={"unidade_id": 1, "canalPedido": "INVALIDO"}, headers=headers_gerente)
        assert resp_canal_inv.status_code == 422

        # 7. Pedido válido com canalPedido TOTEM + filtro ?canalPedido=TOTEM
        resp_pedido = c.post("/pedidos", json={"unidade_id": 1, "canalPedido": "TOTEM"}, headers=headers_gerente)
        assert resp_pedido.status_code == 201
        pedido_id = resp_pedido.json()["id"]
        assert len(c.get("/pedidos?canalPedido=TOTEM", headers=headers_gerente).json()) >= 1

        # 8. T14: Pagamento recusado pelo gateway mock
        resp_pag_rec = c.post(
            "/pagamentos/mock",
            json={"pedido_id": pedido_id, "status_pagamento": "RECUSADO"},
            headers=headers_gerente,
        )
        assert resp_pag_rec.status_code == 422
        assert resp_pag_rec.json()["erro"]["codigo"] == "PAGAMENTO_RECUSADO"

    engine.dispose()
    if os.path.exists("./test_raizes.db"):
        os.remove("./test_raizes.db")

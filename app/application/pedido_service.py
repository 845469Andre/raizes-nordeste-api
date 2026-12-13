from sqlalchemy.orm import Session
from app.domain.enums import CanalPedido, StatusPagamento
from app.domain.exceptions import RecursoNaoEncontradoError, PagamentoRecusadoError
from app.infrastructure.repositories import EstoqueRepository, PedidoRepository


class PedidoService:
    @staticmethod
    def criar_pedido(db: Session, unidade_id: int, canal_pedido: CanalPedido):
        unidade = EstoqueRepository.buscar_unidade(db, unidade_id)
        if not unidade:
            raise RecursoNaoEncontradoError(f"Unidade com id={unidade_id} não encontrada.")
        pedido = PedidoRepository.criar_pedido(db, unidade_id=unidade_id, canal_pedido=canal_pedido.value)
        return {
            "id": pedido.id,
            "unidade_id": pedido.unidade_id,
            "canalPedido": pedido.canal_pedido,
            "status": pedido.status,
            "criado_em": pedido.criado_em,
        }

    @staticmethod
    def listar_pedidos(db: Session, canal_pedido: CanalPedido | None = None):
        canal_val = canal_pedido.value if canal_pedido is not None else None
        pedidos = PedidoRepository.listar_pedidos(db, canal_pedido=canal_val)
        return [
            {
                "id": p.id,
                "unidade_id": p.unidade_id,
                "canalPedido": p.canal_pedido,
                "status": p.status,
                "criado_em": p.criado_em,
            }
            for p in pedidos
        ]

    @staticmethod
    def processar_pagamento_mock(db: Session, pedido_id: int, status_pagamento: StatusPagamento):
        pedido = PedidoRepository.buscar_pedido(db, pedido_id)
        if not pedido:
            raise RecursoNaoEncontradoError(f"Pedido com id={pedido_id} não encontrado.")
        pagamento = PedidoRepository.registrar_pagamento_mock(db, pedido, status_pagamento.value)
        if status_pagamento == StatusPagamento.RECUSADO:
            raise PagamentoRecusadoError(f"Pagamento recusado para o pedido id={pedido_id}.")
        return {
            "id": pagamento.id,
            "pedido_id": pagamento.pedido_id,
            "status_pagamento": pagamento.status_pagamento,
            "status_pedido": pedido.status,
            "processado_em": pagamento.processado_em,
        }

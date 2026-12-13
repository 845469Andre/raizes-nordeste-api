from sqlalchemy.orm import Session
from app.infrastructure.models import (
    UnidadeModel,
    ProdutoModel,
    EstoqueUnidadeModel,
    MovimentacaoEstoqueModel,
    PedidoModel,
    PagamentoMockModel,
)


class EstoqueRepository:
    @staticmethod
    def buscar_unidade(db: Session, unidade_id: int) -> UnidadeModel | None:
        return db.query(UnidadeModel).filter(UnidadeModel.id == unidade_id).first()

    @staticmethod
    def buscar_produto(db: Session, produto_id: int) -> ProdutoModel | None:
        return db.query(ProdutoModel).filter(ProdutoModel.id == produto_id).first()

    @staticmethod
    def listar_estoque_unidade(db: Session, unidade_id: int) -> list[EstoqueUnidadeModel]:
        return db.query(EstoqueUnidadeModel).filter(EstoqueUnidadeModel.unidade_id == unidade_id).all()

    @staticmethod
    def buscar_estoque_item(db: Session, unidade_id: int, produto_id: int) -> EstoqueUnidadeModel | None:
        return (
            db.query(EstoqueUnidadeModel)
            .filter(
                EstoqueUnidadeModel.unidade_id == unidade_id,
                EstoqueUnidadeModel.produto_id == produto_id,
            )
            .first()
        )

    @staticmethod
    def listar_movimentacoes(
        db: Session,
        unidade_id: int | None = None,
        produto_id: int | None = None,
        page: int = 1,
        limit: int = 10,
    ) -> list[MovimentacaoEstoqueModel]:
        query = db.query(MovimentacaoEstoqueModel)
        if unidade_id is not None:
            query = query.filter(MovimentacaoEstoqueModel.unidade_id == unidade_id)
        if produto_id is not None:
            query = query.filter(MovimentacaoEstoqueModel.produto_id == produto_id)
        offset = (page - 1) * limit
        return query.order_by(MovimentacaoEstoqueModel.criado_em.desc()).offset(offset).limit(limit).all()


class PedidoRepository:
    @staticmethod
    def criar_pedido(db: Session, unidade_id: int, canal_pedido: str) -> PedidoModel:
        pedido = PedidoModel(unidade_id=unidade_id, canal_pedido=canal_pedido)
        db.add(pedido)
        db.commit()
        db.refresh(pedido)
        return pedido

    @staticmethod
    def buscar_pedido(db: Session, pedido_id: int) -> PedidoModel | None:
        return db.query(PedidoModel).filter(PedidoModel.id == pedido_id).first()

    @staticmethod
    def listar_pedidos(db: Session, canal_pedido: str | None = None) -> list[PedidoModel]:
        query = db.query(PedidoModel)
        if canal_pedido is not None:
            query = query.filter(PedidoModel.canal_pedido == canal_pedido)
        return query.order_by(PedidoModel.id.desc()).all()

    @staticmethod
    def registrar_pagamento_mock(db: Session, pedido: PedidoModel, status_pagamento: str) -> PagamentoMockModel:
        pagamento = PagamentoMockModel(pedido_id=pedido.id, status_pagamento=status_pagamento)
        pedido.status = "PAGO" if status_pagamento == "APROVADO" else "PAGAMENTO_RECUSADO"
        db.add(pagamento)
        db.commit()
        db.refresh(pagamento)
        return pagamento

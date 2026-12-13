from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import relationship
from app.infrastructure.database import Base


class UnidadeModel(Base):
    __tablename__ = "unidades"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(120), nullable=False)
    cidade = Column(String(100), nullable=False)
    tipo_cozinha = Column(String(50), nullable=False, default="COMPLETA")
    ativo = Column(Boolean, default=True, nullable=False)


class ProdutoModel(Base):
    __tablename__ = "produtos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(120), nullable=False)
    unidade_medida = Column(String(20), nullable=False, default="UN")
    sazonal = Column(Boolean, default=False, nullable=False)
    ativo = Column(Boolean, default=True, nullable=False)


class UsuarioModel(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(120), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    senha_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)
    ativo = Column(Boolean, default=True, nullable=False)


class EstoqueUnidadeModel(Base):
    __tablename__ = "estoque_unidades"
    __table_args__ = (
        UniqueConstraint("unidade_id", "produto_id", name="uq_unidade_produto"),
        CheckConstraint("quantidade_atual >= 0", name="ck_saldo_nao_negativo"),
    )

    id = Column(Integer, primary_key=True, index=True)
    unidade_id = Column(Integer, ForeignKey("unidades.id"), nullable=False)
    produto_id = Column(Integer, ForeignKey("produtos.id"), nullable=False)
    quantidade_atual = Column(Integer, nullable=False, default=0)
    atualizado_em = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    unidade = relationship("UnidadeModel")
    produto = relationship("ProdutoModel")


class MovimentacaoEstoqueModel(Base):
    __tablename__ = "movimentacoes_estoque"

    id = Column(Integer, primary_key=True, index=True)
    unidade_id = Column(Integer, ForeignKey("unidades.id"), nullable=False)
    produto_id = Column(Integer, ForeignKey("produtos.id"), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    tipo = Column(String(20), nullable=False)
    quantidade = Column(Integer, nullable=False)
    observacao = Column(String(255), nullable=True)
    criado_em = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    unidade = relationship("UnidadeModel")
    produto = relationship("ProdutoModel")
    usuario = relationship("UsuarioModel")


class PedidoModel(Base):
    __tablename__ = "pedidos"

    id = Column(Integer, primary_key=True, index=True)
    unidade_id = Column(Integer, ForeignKey("unidades.id"), nullable=False)
    canal_pedido = Column("canalPedido", String(20), nullable=False, index=True)
    status = Column(String(30), nullable=False, default="AGUARDANDO_PAGAMENTO")
    criado_em = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    unidade = relationship("UnidadeModel")


class PagamentoMockModel(Base):
    __tablename__ = "pagamentos_mock"

    id = Column(Integer, primary_key=True, index=True)
    pedido_id = Column(Integer, ForeignKey("pedidos.id"), nullable=False)
    status_pagamento = Column(String(20), nullable=False)
    processado_em = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    pedido = relationship("PedidoModel")

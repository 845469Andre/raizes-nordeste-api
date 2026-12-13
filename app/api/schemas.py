from datetime import datetime
from pydantic import BaseModel, EmailStr, Field
from app.domain.enums import TipoMovimentacao, CanalPedido, StatusPagamento


# --- Auth ---
class LoginRequest(BaseModel):
    email: EmailStr
    senha: str = Field(..., min_length=4)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


# --- Unidades ---
class UnidadeCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=120)
    cidade: str = Field(..., min_length=2, max_length=100)
    tipo_cozinha: str = Field(default="COMPLETA")


class UnidadeResponse(BaseModel):
    id: int
    nome: str
    cidade: str
    tipo_cozinha: str
    ativo: bool

    model_config = {"from_attributes": True}


# --- Produtos ---
class ProdutoCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=120)
    unidade_medida: str = Field(default="UN")
    sazonal: bool = False


class ProdutoResponse(BaseModel):
    id: int
    nome: str
    unidade_medida: str
    sazonal: bool
    ativo: bool

    model_config = {"from_attributes": True}


# --- Estoque e Movimentações ---
class EstoqueItemResponse(BaseModel):
    unidade_id: int
    produto_id: int
    quantidade_atual: int
    atualizado_em: datetime

    model_config = {"from_attributes": True}


class MovimentacaoCreate(BaseModel):
    unidade_id: int = Field(..., gt=0)
    produto_id: int = Field(..., gt=0)
    tipo: TipoMovimentacao
    quantidade: int = Field(..., gt=0, description="Quantidade inteira maior que zero")
    observacao: str | None = Field(default=None, max_length=255)


class MovimentacaoResponse(BaseModel):
    id: int
    unidade_id: int
    produto_id: int
    usuario_id: int
    tipo: str
    quantidade: int
    saldo_atualizado: int | None = None
    observacao: str | None
    criado_em: datetime

    model_config = {"from_attributes": True}


# --- Pedidos e Pagamento Mock (Evolutivo Mínimo) ---
class PedidoCreate(BaseModel):
    unidade_id: int = Field(..., gt=0)
    canalPedido: CanalPedido


class PedidoResponse(BaseModel):
    id: int
    unidade_id: int
    canalPedido: str
    status: str
    criado_em: datetime


class PagamentoMockRequest(BaseModel):
    pedido_id: int = Field(..., gt=0)
    status_pagamento: StatusPagamento


class PagamentoMockResponse(BaseModel):
    id: int
    pedido_id: int
    status_pagamento: str
    status_pedido: str
    processado_em: datetime

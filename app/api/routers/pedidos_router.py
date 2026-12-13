from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.domain.enums import CanalPedido
from app.infrastructure.database import get_db
from app.infrastructure.models import UsuarioModel
from app.application.pedido_service import PedidoService
from app.api.dependencies import get_usuario_atual
from app.api.schemas import PedidoCreate, PedidoResponse, PagamentoMockRequest, PagamentoMockResponse

router = APIRouter(tags=["Pedidos e Pagamento Mock"])


@router.post("/pedidos", response_model=PedidoResponse, status_code=status.HTTP_201_CREATED)
def criar_pedido(
    dados: PedidoCreate,
    db: Session = Depends(get_db),
    _: UsuarioModel = Depends(get_usuario_atual),
):
    return PedidoService.criar_pedido(db=db, unidade_id=dados.unidade_id, canal_pedido=dados.canalPedido)


@router.get("/pedidos", response_model=list[PedidoResponse])
def listar_pedidos(
    canalPedido: CanalPedido | None = None,
    db: Session = Depends(get_db),
    _: UsuarioModel = Depends(get_usuario_atual),
):
    return PedidoService.listar_pedidos(db=db, canal_pedido=canalPedido)


@router.post("/pagamentos/mock", response_model=PagamentoMockResponse, status_code=status.HTTP_201_CREATED)
def processar_pagamento_mock(
    dados: PagamentoMockRequest,
    db: Session = Depends(get_db),
    _: UsuarioModel = Depends(get_usuario_atual),
):
    return PedidoService.processar_pagamento_mock(
        db=db, pedido_id=dados.pedido_id, status_pagamento=dados.status_pagamento
    )

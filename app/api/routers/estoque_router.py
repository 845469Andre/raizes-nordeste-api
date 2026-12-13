from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.infrastructure.models import UsuarioModel
from app.application.estoque_service import EstoqueService
from app.api.dependencies import get_usuario_atual, exigir_gerente_ou_admin
from app.api.schemas import EstoqueItemResponse, MovimentacaoCreate, MovimentacaoResponse

router = APIRouter(tags=["Estoque por Unidade"])


@router.get("/unidades/{unidade_id}/estoque", response_model=list[EstoqueItemResponse])
def consultar_estoque(
    unidade_id: int,
    db: Session = Depends(get_db),
    _: UsuarioModel = Depends(get_usuario_atual),
):
    return EstoqueService.consultar_estoque_unidade(db, unidade_id)


@router.post("/estoque/movimentacoes", response_model=MovimentacaoResponse, status_code=status.HTTP_201_CREATED)
def movimentar_estoque(
    dados: MovimentacaoCreate,
    db: Session = Depends(get_db),
    usuario: UsuarioModel = Depends(get_usuario_atual),
):
    return EstoqueService.registrar_movimentacao(
        db=db,
        usuario=usuario,
        unidade_id=dados.unidade_id,
        produto_id=dados.produto_id,
        tipo=dados.tipo,
        quantidade=dados.quantidade,
        observacao=dados.observacao,
    )


@router.get("/estoque/movimentacoes", response_model=list[MovimentacaoResponse])
def listar_historico(
    unidade_id: int | None = None,
    produto_id: int | None = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: UsuarioModel = Depends(exigir_gerente_ou_admin),
):
    return EstoqueService.listar_movimentacoes(
        db=db, unidade_id=unidade_id, produto_id=produto_id, page=page, limit=limit
    )

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.infrastructure.models import UnidadeModel, ProdutoModel, UsuarioModel
from app.api.dependencies import get_usuario_atual, exigir_gerente_ou_admin
from app.api.schemas import UnidadeCreate, UnidadeResponse, ProdutoCreate, ProdutoResponse

router = APIRouter(tags=["Unidades e Produtos"])


@router.post("/unidades", response_model=UnidadeResponse, status_code=status.HTTP_201_CREATED)
def criar_unidade(
    dados: UnidadeCreate,
    db: Session = Depends(get_db),
    _: UsuarioModel = Depends(exigir_gerente_ou_admin),
):
    unidade = UnidadeModel(**dados.model_dump())
    db.add(unidade)
    db.commit()
    db.refresh(unidade)
    return unidade


@router.get("/unidades", response_model=list[UnidadeResponse])
def listar_unidades(
    db: Session = Depends(get_db),
    _: UsuarioModel = Depends(get_usuario_atual),
):
    return db.query(UnidadeModel).filter(UnidadeModel.ativo == True).all()


@router.post("/produtos", response_model=ProdutoResponse, status_code=status.HTTP_201_CREATED)
def criar_produto(
    dados: ProdutoCreate,
    db: Session = Depends(get_db),
    _: UsuarioModel = Depends(exigir_gerente_ou_admin),
):
    produto = ProdutoModel(**dados.model_dump())
    db.add(produto)
    db.commit()
    db.refresh(produto)
    return produto


@router.get("/produtos", response_model=list[ProdutoResponse])
def listar_produtos(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: UsuarioModel = Depends(get_usuario_atual),
):
    offset = (page - 1) * limit
    return (
        db.query(ProdutoModel)
        .filter(ProdutoModel.ativo == True)
        .offset(offset)
        .limit(limit)
        .all()
    )

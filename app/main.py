from datetime import datetime, timezone
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.infrastructure.database import Base, engine, SessionLocal
from app.infrastructure.models import UsuarioModel, UnidadeModel, ProdutoModel, EstoqueUnidadeModel
from app.infrastructure.security import gerar_hash_senha
from app.domain.enums import RoleUsuario
from app.domain.exceptions import DominioError
from app.api.routers import auth_router, cadastros_router, estoque_router, pedidos_router


def seed_dados_iniciais():
    """Cria usuários, unidade e produtos iniciais para facilitar os testes."""
    db = SessionLocal()
    try:
        if db.query(UsuarioModel).count() == 0:
            gerente = UsuarioModel(
                nome="Carlos Gerente",
                email="gerente@raizes.com",
                senha_hash=gerar_hash_senha("123456"),
                role=RoleUsuario.GERENTE.value,
            )
            atendente = UsuarioModel(
                nome="Ana Atendente",
                email="atendente@raizes.com",
                senha_hash=gerar_hash_senha("123456"),
                role=RoleUsuario.ATENDENTE.value,
            )
            unidade = UnidadeModel(nome="Unidade Recife Centro", cidade="Recife", tipo_cozinha="COMPLETA")
            prod1 = ProdutoModel(nome="Tapioca Carne de Sol", unidade_medida="UN", sazonal=False)
            prod2 = ProdutoModel(nome="Cuscuz Recheado", unidade_medida="UN", sazonal=False)
            db.add_all([gerente, atendente, unidade, prod1, prod2])
            db.commit()
            db.refresh(unidade)
            db.refresh(prod1)

            estoque_inicial = EstoqueUnidadeModel(
                unidade_id=unidade.id,
                produto_id=prod1.id,
                quantidade_atual=10,
            )
            db.add(estoque_inicial)
            db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_dados_iniciais()
    yield


app = FastAPI(
    title="Raízes do Nordeste — API de Estoque por Unidade",
    description="MVP Back-End para controle de estoque, movimentações e auditoria por unidade.",
    version="1.0.0",
    lifespan=lifespan,
)


def montar_resposta_erro(codigo: str, mensagem: str, status_code: int, caminho: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "erro": {
                "codigo": codigo,
                "mensagem": mensagem,
                "status": status_code,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "caminho": caminho,
            }
        },
    )


@app.exception_handler(DominioError)
async def dominio_exception_handler(request: Request, exc: DominioError):
    return montar_resposta_erro(exc.codigo, exc.mensagem, exc.status_code, request.url.path)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return montar_resposta_erro("ERRO_HTTP", str(exc.detail), exc.status_code, request.url.path)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return montar_resposta_erro(
        "DADOS_INVALIDOS",
        "Erro de validação nos dados enviados na requisição.",
        422,
        request.url.path,
    )


app.include_router(auth_router.router)
app.include_router(cadastros_router.router)
app.include_router(estoque_router.router)
app.include_router(pedidos_router.router)

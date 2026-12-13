from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.infrastructure.models import UsuarioModel
from app.infrastructure.security import verificar_senha, criar_token_acesso
from app.domain.exceptions import CredenciaisInvalidasError
from app.api.schemas import LoginRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login", response_model=TokenResponse)
def login(dados: LoginRequest, db: Session = Depends(get_db)):
    usuario = db.query(UsuarioModel).filter(UsuarioModel.email == dados.email).first()
    if not usuario or not verificar_senha(dados.senha, usuario.senha_hash):
        raise CredenciaisInvalidasError()

    token = criar_token_acesso({"sub": usuario.email, "role": usuario.role})
    return TokenResponse(access_token=token, role=usuario.role)

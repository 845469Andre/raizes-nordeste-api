from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import jwt

from app.infrastructure.database import get_db
from app.infrastructure.models import UsuarioModel
from app.infrastructure.security import decodificar_token
from app.domain.enums import RoleUsuario
from app.domain.exceptions import PermissaoNegadaError

bearer_scheme = HTTPBearer()


def get_usuario_atual(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> UsuarioModel:
    token = credentials.credentials
    try:
        payload = decodificar_token(token)
        email: str | None = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido.")
    except jwt.PyJWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expirado ou inválido.")

    usuario = db.query(UsuarioModel).filter(UsuarioModel.email == email, UsuarioModel.ativo == True).first()
    if not usuario:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado ou inativo.")
    return usuario


def exigir_gerente_ou_admin(usuario: UsuarioModel = Depends(get_usuario_atual)) -> UsuarioModel:
    if usuario.role not in [RoleUsuario.GERENTE.value, RoleUsuario.ADMIN.value]:
        raise PermissaoNegadaError("Acesso restrito a Gerentes ou Administradores.")
    return usuario

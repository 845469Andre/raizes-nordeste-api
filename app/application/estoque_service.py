from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.domain.enums import TipoMovimentacao
from app.domain.exceptions import RecursoNaoEncontradoError
from app.domain.estoque_domain import validar_permissao_movimentacao, calcular_novo_saldo
from app.infrastructure.models import UsuarioModel, EstoqueUnidadeModel, MovimentacaoEstoqueModel
from app.infrastructure.repositories import EstoqueRepository


class EstoqueService:
    @staticmethod
    def consultar_estoque_unidade(db: Session, unidade_id: int) -> list[EstoqueUnidadeModel]:
        unidade = EstoqueRepository.buscar_unidade(db, unidade_id)
        if not unidade:
            raise RecursoNaoEncontradoError(f"Unidade com id={unidade_id} não encontrada.")
        return EstoqueRepository.listar_estoque_unidade(db, unidade_id)

    @staticmethod
    def registrar_movimentacao(
        db: Session,
        usuario: UsuarioModel,
        unidade_id: int,
        produto_id: int,
        tipo: TipoMovimentacao,
        quantidade: int,
        observacao: str | None = None,
    ) -> dict:
        validar_permissao_movimentacao(usuario.role, tipo)

        unidade = EstoqueRepository.buscar_unidade(db, unidade_id)
        if not unidade:
            raise RecursoNaoEncontradoError(f"Unidade com id={unidade_id} não encontrada.")

        produto = EstoqueRepository.buscar_produto(db, produto_id)
        if not produto:
            raise RecursoNaoEncontradoError(f"Produto com id={produto_id} não encontrado.")

        estoque = EstoqueRepository.buscar_estoque_item(db, unidade_id, produto_id)
        saldo_anterior = estoque.quantidade_atual if estoque else 0
        novo_saldo = calcular_novo_saldo(saldo_anterior, tipo, quantidade)

        if not estoque:
            estoque = EstoqueUnidadeModel(
                unidade_id=unidade_id,
                produto_id=produto_id,
                quantidade_atual=novo_saldo,
            )
            db.add(estoque)
        else:
            estoque.quantidade_atual = novo_saldo
            estoque.atualizado_em = datetime.now(timezone.utc)

        movimentacao = MovimentacaoEstoqueModel(
            unidade_id=unidade_id,
            produto_id=produto_id,
            usuario_id=usuario.id,
            tipo=tipo.value,
            quantidade=quantidade,
            observacao=observacao,
        )
        db.add(movimentacao)
        db.commit()
        db.refresh(movimentacao)
        db.refresh(estoque)

        return {
            "id": movimentacao.id,
            "unidade_id": movimentacao.unidade_id,
            "produto_id": movimentacao.produto_id,
            "usuario_id": movimentacao.usuario_id,
            "tipo": movimentacao.tipo,
            "quantidade": movimentacao.quantidade,
            "saldo_atualizado": estoque.quantidade_atual,
            "observacao": movimentacao.observacao,
            "criado_em": movimentacao.criado_em,
        }

    @staticmethod
    def listar_movimentacoes(
        db: Session,
        unidade_id: int | None = None,
        produto_id: int | None = None,
        page: int = 1,
        limit: int = 10,
    ) -> list[MovimentacaoEstoqueModel]:
        return EstoqueRepository.listar_movimentacoes(
            db=db, unidade_id=unidade_id, produto_id=produto_id, page=page, limit=limit
        )

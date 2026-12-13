from app.domain.enums import RoleUsuario, TipoMovimentacao
from app.domain.exceptions import PermissaoNegadaError, SaldoInsuficienteError


def validar_permissao_movimentacao(role: str, tipo: TipoMovimentacao) -> None:
    if tipo == TipoMovimentacao.ENTRADA and role == RoleUsuario.ATENDENTE.value:
        raise PermissaoNegadaError("Atendentes não têm permissão para registrar entrada de estoque.")


def calcular_novo_saldo(saldo_atual: int, tipo: TipoMovimentacao, quantidade: int) -> int:
    if tipo == TipoMovimentacao.ENTRADA:
        return saldo_atual + quantidade
    if saldo_atual < quantidade:
        raise SaldoInsuficienteError(
            saldo_disponivel=saldo_atual,
            quantidade_solicitada=quantidade,
        )
    return saldo_atual - quantidade

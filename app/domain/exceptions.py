class DominioError(Exception):
    """Exceção base para regras de negócio."""
    def __init__(self, codigo: str, mensagem: str, status_code: int = 400):
        self.codigo = codigo
        self.mensagem = mensagem
        self.status_code = status_code
        super().__init__(mensagem)


class RecursoNaoEncontradoError(DominioError):
    def __init__(self, mensagem: str):
        super().__init__(codigo="RECURSO_NAO_ENCONTRADO", mensagem=mensagem, status_code=404)


class SaldoInsuficienteError(DominioError):
    def __init__(self, saldo_disponivel: int, quantidade_solicitada: int):
        super().__init__(
            codigo="SALDO_INSUFICIENTE",
            mensagem=f"Saldo disponível ({saldo_disponivel}) é menor que a quantidade solicitada para saída ({quantidade_solicitada}).",
            status_code=409,
        )


class PermissaoNegadaError(DominioError):
    def __init__(self, mensagem: str = "Perfil sem permissão para executar esta operação."):
        super().__init__(codigo="PERMISSAO_NEGADA", mensagem=mensagem, status_code=403)


class CredenciaisInvalidasError(DominioError):
    def __init__(self):
        super().__init__(codigo="CREDENCIAIS_INVALIDAS", mensagem="E-mail ou senha inválidos.", status_code=401)


class PagamentoRecusadoError(DominioError):
    def __init__(self, mensagem: str = "Pagamento recusado pelo gateway mock."):
        super().__init__(codigo="PAGAMENTO_RECUSADO", mensagem=mensagem, status_code=422)

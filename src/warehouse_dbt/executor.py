"""Roda o dbt pela API Python, sem depender do executável `dbt`.

Chamar o dbt pelo `dbtRunner` tem duas vantagens sobre o terminal: o teste
recebe o resultado como objeto (quais nós passaram, quais falharam) em vez de
ler texto, e o mesmo código roda onde o executável é bloqueado por política
de segurança da máquina.
"""

from __future__ import annotations

import os
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from dbt.cli.main import dbtRunner

_EMPACOTADO = Path(__file__).resolve().parent / "dbt_ecommerce"
# No repositório do Analytics Engineering, o projeto dbt fica na raiz. Instalado como dependência
# (a Orquestração com Dagster orquestra este warehouse), o pacote leva uma cópia, porque a raiz do
# repositório não vem junto.
PROJETO = (
    _EMPACOTADO if _EMPACOTADO.is_dir() else Path(__file__).resolve().parents[2] / "dbt_ecommerce"
)

# Lista fechada de comandos. O executor não repassa comando arbitrário: só o
# que o fluxo do projeto usa.
COMANDOS_PERMITIDOS = frozenset(
    {"build", "run", "test", "snapshot", "compile", "docs", "parse", "seed"}
)


class FalhaNoDbt(RuntimeError):
    """O dbt terminou com erro. A mensagem lista os nós que falharam."""


@dataclass(frozen=True)
class ResultadoDoDbt:
    sucesso: bool
    nos: dict[str, str]

    def falhas(self) -> list[str]:
        return sorted(no for no, estado in self.nos.items() if estado in {"error", "fail"})

    def avisos(self) -> list[str]:
        return sorted(no for no, estado in self.nos.items() if estado == "warn")


@contextmanager
def _ambiente(banco: Path) -> Iterator[None]:
    anterior = os.environ.get("DBT_DUCKDB_PATH")
    os.environ["DBT_DUCKDB_PATH"] = str(banco)
    try:
        yield
    finally:
        if anterior is None:
            os.environ.pop("DBT_DUCKDB_PATH", None)
        else:
            os.environ["DBT_DUCKDB_PATH"] = anterior


def rodar(argumentos: Sequence[str], banco: Path, *, exigir_sucesso: bool = True) -> ResultadoDoDbt:
    if not argumentos or argumentos[0] not in COMANDOS_PERMITIDOS:
        raise ValueError(f"comando do dbt não permitido: {argumentos[:1]}")

    completos = [
        *argumentos,
        "--project-dir",
        str(PROJETO),
        "--profiles-dir",
        str(PROJETO),
        "--target-path",
        str(banco.parent / "dbt_target"),
        "--log-path",
        str(banco.parent / "dbt_logs"),
    ]
    with _ambiente(banco):
        execucao = dbtRunner().invoke(completos)

    nos: dict[str, str] = {}
    resultado = execucao.result
    for item in getattr(resultado, "results", None) or []:
        nos[item.node.unique_id] = str(item.status).lower()

    saida = ResultadoDoDbt(sucesso=bool(execucao.success), nos=nos)
    if exigir_sucesso and not saida.sucesso:
        detalhe = ", ".join(saida.falhas()) or str(execucao.exception)
        raise FalhaNoDbt(f"dbt {argumentos[0]} falhou: {detalhe}")
    return saida

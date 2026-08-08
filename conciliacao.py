#!/usr/bin/env python3
"""Conciliação de onboarding - CRM x Custodiante.

Uso:
    python conciliacao_revisado.py --crm crm.csv --custodiante custodiante.csv --saida ./relatorios

Entradas esperadas:
    CRM:          cpf,nome,data_cadastro
    Custodiante:  cpf,numero_conta,data_abertura

Saídas:
    duplicidades.csv  -> CPFs com mais de uma conta distinta na custodiante
    sem_conta.csv     -> CPFs cadastrados no CRM sem conta na custodiante
    sem_cadastro.csv  -> contas na custodiante sem cadastro correspondente no CRM
"""

import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path


def normalizar_cpf(valor: str) -> str | None:
    """Remove formatação e valida o tamanho básico do CPF."""
    if not valor:
        return None
    digitos = re.sub(r"\D", "", valor)
    return digitos if len(digitos) == 11 else None


def ler_csv(caminho: Path, colunas_esperadas: set[str], campos_obrigatorios: set[str]) -> list[dict]:
    """Lê CSV, valida cabeçalho e ignora linhas inválidas com aviso no stderr."""
    if not caminho.exists():
        print(f"[erro] Arquivo não encontrado: {caminho}", file=sys.stderr)
        sys.exit(1)

    linhas_validas: list[dict] = []

    with caminho.open(newline="", encoding="utf-8-sig") as arquivo:
        leitor = csv.DictReader(arquivo)

        if leitor.fieldnames is None:
            print(f"[aviso] Arquivo vazio: {caminho}", file=sys.stderr)
            return []

        leitor.fieldnames = [coluna.strip().lower() for coluna in leitor.fieldnames]
        cabecalho = set(leitor.fieldnames)
        faltando = colunas_esperadas - cabecalho

        if faltando:
            print(f"[erro] Colunas ausentes em {caminho}: {sorted(faltando)}", file=sys.stderr)
            sys.exit(1)

        for numero_linha, linha in enumerate(leitor, start=2):
            # Normaliza valores para evitar espaços acidentais nas exportações.
            linha = {chave: (valor.strip() if valor else "") for chave, valor in linha.items()}

            cpf = normalizar_cpf(linha.get("cpf", ""))
            if cpf is None:
                print(
                    f"[aviso] Linha {numero_linha} de {caminho.name} ignorada: CPF inválido/ausente",
                    file=sys.stderr,
                )
                continue

            campos_vazios = [campo for campo in campos_obrigatorios if not linha.get(campo)]
            if campos_vazios:
                print(
                    f"[aviso] Linha {numero_linha} de {caminho.name} ignorada: "
                    f"campo(s) obrigatório(s) vazio(s): {', '.join(sorted(campos_vazios))}",
                    file=sys.stderr,
                )
                continue

            linha["cpf"] = cpf
            linhas_validas.append(linha)

    return linhas_validas


def gerar_relatorios(crm: list[dict], custodiante: list[dict], saida: Path) -> None:
    saida.mkdir(parents=True, exist_ok=True)

    contas_por_cpf: dict[str, list[dict]] = defaultdict(list)
    for linha in custodiante:
        contas_por_cpf[linha["cpf"]].append(linha)

    cpfs_crm = {linha["cpf"]: linha for linha in crm}
    cpfs_custodiante = set(contas_por_cpf)

    # (a) CPFs com mais de uma conta distinta na custodiante.
    caminho_duplicidades = saida / "duplicidades.csv"
    with caminho_duplicidades.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(["cpf", "quantidade_contas", "numeros_conta"])

        for cpf, contas in sorted(contas_por_cpf.items()):
            numeros_conta = sorted({conta["numero_conta"] for conta in contas})
            if len(numeros_conta) > 1:
                escritor.writerow([cpf, len(numeros_conta), ";".join(numeros_conta)])

    # (b) CPFs no CRM sem conta na custodiante.
    caminho_sem_conta = saida / "sem_conta.csv"
    with caminho_sem_conta.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(["cpf", "nome", "data_cadastro"])

        for cpf, linha in sorted(cpfs_crm.items()):
            if cpf not in cpfs_custodiante:
                escritor.writerow([cpf, linha.get("nome", ""), linha.get("data_cadastro", "")])

    # (c) Contas na custodiante sem cadastro no CRM.
    caminho_sem_cadastro = saida / "sem_cadastro.csv"
    with caminho_sem_cadastro.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(["cpf", "numero_conta", "data_abertura"])

        for cpf, contas in sorted(contas_por_cpf.items()):
            if cpf not in cpfs_crm:
                for conta in contas:
                    escritor.writerow([cpf, conta["numero_conta"], conta.get("data_abertura", "")])

    print(f"Relatórios gerados em: {saida}")
    print(f"  - {caminho_duplicidades.name}")
    print(f"  - {caminho_sem_conta.name}")
    print(f"  - {caminho_sem_cadastro.name}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Conciliação CRM x Custodiante")
    parser.add_argument("--crm", required=True, type=Path, help="CSV do CRM")
    parser.add_argument("--custodiante", required=True, type=Path, help="CSV da custodiante")
    parser.add_argument("--saida", required=True, type=Path, help="Diretório de saída")
    args = parser.parse_args()

    crm = ler_csv(
        args.crm,
        colunas_esperadas={"cpf", "nome", "data_cadastro"},
        campos_obrigatorios={"cpf", "nome", "data_cadastro"},
    )
    custodiante = ler_csv(
        args.custodiante,
        colunas_esperadas={"cpf", "numero_conta", "data_abertura"},
        campos_obrigatorios={"cpf", "numero_conta", "data_abertura"},
    )

    gerar_relatorios(crm, custodiante, args.saida)


if __name__ == "__main__":
    main()

# Teste Técnico - Conciliação CRM x Custodiante

Script em Python desenvolvido para o item 3 do teste técnico de sustentação de onboarding.

O programa compara dois arquivos CSV e gera três relatórios:

- `duplicidades.csv`: CPFs com mais de uma conta distinta na custodiante;
- `sem_conta.csv`: CPFs cadastrados no CRM sem conta na custodiante;
- `sem_cadastro.csv`: contas na custodiante sem cadastro correspondente no CRM.

## Requisitos

- Python 3.10 ou superior
- Nenhuma biblioteca externa

## Arquivos de entrada

### CRM

```csv
cpf,nome,data_cadastro
123.456.789-01,Cliente Exemplo,2026-08-01
```

### Custodiante

```csv
cpf,numero_conta,data_abertura
12345678901,10001,2026-08-01
```

## Execução

```bash
python conciliacao.py \
  --crm crm.csv \
  --custodiante custodiante.csv \
  --saida ./relatorios
```

## Tratamentos implementados

- normalização de CPF com e sem formatação;
- validação básica de CPF por quantidade de dígitos;
- validação de cabeçalhos e campos obrigatórios;
- aviso e descarte de linhas inválidas;
- tratamento de arquivo vazio;
- identificação de duplicidade por números de conta distintos.

> A validação do CPF é propositalmente básica e não substitui a validação dos dígitos verificadores.

# ingestion

Componente de ingestão do pipeline FreeCurrency. Busca cotações de moedas na [FreeCurrency API](https://freecurrencyapi.com) e carrega os dados como arquivos Parquet em um data lake MinIO usando `dlt`.

## O que faz

Busca as cotações mais recentes de um conjunto de moedas em relação a uma moeda base (BRL por padrão) e gera um registro por moeda alvo. Cada execução adiciona um novo arquivo Parquet ao MinIO, acumulando histórico ao longo do tempo.

## Stack

| Ferramenta | Papel |
|---|---|
| `requests` | Chamadas HTTP à FreeCurrency API |
| `dlt` | Valida, formata e carrega os dados no destino |
| `python-dotenv` | Carrega variáveis de ambiente do `.env` |

## Estrutura do projeto

```
ingestion/
├── src/
│   ├── source.py    # definições de resource e source do dlt
│   └── pipeline.py  # executor do pipeline dlt
├── .env             # chave de API e configurações (não versionado)
├── pyproject.toml   # dependências gerenciadas com uv
└── README.md
```

## Configuração

Requer Python 3.13+ e [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

Copie `.env.example` para `.env` e preencha com seus valores:

```
API_ENDPOINT=https://api.freecurrencyapi.com/v1/latest
API_KEY=sua_chave_aqui
DEFAULT_CURRENCIES=EUR,JPY,USD
```

## Executando localmente

```bash
uv run python src/source.py
```

A saída é gravada em uma pasta local `data/` no formato Parquet, espelhando a estrutura do MinIO usada em produção.

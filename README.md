# TP02 — Mineração de Dados Multimodal

Este projeto foi desenvolvido no âmbito da unidade curricular de Mineração de Dados, no ISPTEC. Analisa a perceção pública sobre as aplicações Yango e Heetch em Luanda, combinando notícias, comentários do YouTube e uma gravação própria.

## Tema

Como é a perceção pública das aplicações Yango e Heetch em Luanda e em que diferem o discurso institucional das experiências apresentadas pelos utilizadores nos comentários do YouTube?

O trabalho tem como base o período entre 1 de abril de 2022 e 15 de dezembro de 2026. A comparação é exploratória, principalmente porque a Heetch aparece em menos fontes e comentários do que a Yango.

## Fontes

- Páginas Web de notícia e informação pública.
- Comentários e respostas do YouTube, recolhidos pela YouTube Data API v3.
- Uma gravação própria com a leitura de um roteiro.

Foram recolhidos 1006 comentários e respostas do YouTube. A revisão manual da transcrição do áudio foi concluída.

O Exercício 6 não foi realizado por falta de tempo. Não foram usados dados de vídeo para análise.

## Organização

```text
notebooks/                 notebook principal
src/                       scripts de recolha e análise
data/
├── raw/                   dados brutos
├── processed/             dados integrados e resultados
└── exports/               gráficos e tabelas
requirements.txt           dependências do projeto
requirements-freeze.txt    versões usadas no ambiente
RELATORIO_TP02_ENTREGA.pdf relatório final
Apresentacao_TP02_Moderno.pptx
```

## Ambiente

Usar Python 3.11 ou superior.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m spacy download pt_core_news_sm
```

## Ficheiros principais

- Notebook: `notebooks/TP02_HenriqueMendes_20221014.ipynb`
- Corpus integrado: `data/processed/corpus_multimodal.csv`
- Dataset Parquet: `data/processed/dataset_multimodal.parquet`
- Dicionário de dados: `data/processed/dicionario_dados.csv`
- Proveniência: `data/processed/proveniencia_integracao.json`
- Auditoria: `data/processed/ex7_auditoria_qualidade.csv`
- Análise textual: `data/processed/ex9_*.csv`
- Modelação: `data/processed/ex10_*.csv`
- Gráficos: `data/exports/`

## Executar

Abrir o projeto no VS Code ou Jupyter Lab e executar o notebook principal de cima para baixo:

```powershell
jupyter lab
```

Os scripts principais também podem ser executados diretamente:

```powershell
python src/ex5_audio.py
python src/ex5_wer.py
python src/ex7_ex9_ex10_completo.py
```

A recolha de novos dados pode exigir ligação à internet e uma chave da YouTube Data API. A chave deve ser guardada apenas no ficheiro `.env` local, usando como exemplo `.env.example`.

## Exercícios concluídos

- Exercício 1 — ambiente e reprodutibilidade
- Exercício 2 — protocolo de recolha
- Exercício 3 — recolha Web
- Exercício 4 — comentários do YouTube
- Exercício 5 — transcrição do áudio e cálculo do WER
- Exercício 7 — auditoria e limpeza
- Exercício 8 — integração dos dados
- Exercício 9 — análise textual
- Exercício 10 — modelação e avaliação

## Dados integrados

O corpus contém 1037 registos:

- 2 páginas Web;
- 1006 comentários/respostas do YouTube;
- 29 segmentos do áudio próprio.

O campo `source` usa apenas `web`, `youtube_comment` e `audio_transcript`. O valor `is_leitura_roteiro` é verdadeiro apenas para os segmentos do áudio próprio. Esse áudio foi excluído da análise temática e da modelação.

## Resultados principais

- WER do áudio com unificação das variantes de “kwanza”: 0,2280.
- Baseline pela moda: accuracy de 67,93%.
- Naive Bayes: accuracy de 70,89%.
- Regressão Logística: accuracy de 75,53% e F1 macro de 63,28%.

## Limitações

- Os comentários do YouTube não representam todos os utilizadores de Luanda.
- Existem menos dados sobre a Heetch do que sobre a Yango.
- Muitos comentários são breves, informais ou relacionados com o contexto dos vídeos.
- A gravação própria é uma leitura de roteiro e não representa fala espontânea.
- O corpus inclui apenas duas páginas Web dentro do âmbito.

## Autor

- Henrique Mendes
- Número 20221014
- ISPTEC — Mineração de Dados

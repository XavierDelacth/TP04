# Contexto do Projeto — TP02 Mineração de Dados

## Identificação

- **Trabalho:** TP02 — Coleta, pré-processamento e integração de dados multimodais
- **Disciplina:** Mineração de Dados
- **Instituição:** ISPTEC
- **Estudante:** Henrique Mendes
- **Número:** 20221014
- **Repositório/pasta:** `TP04` (projeto `tp02-dm`)

## Tema

Percepção pública das aplicações de mobilidade **Yango** e **Heetch** em Luanda, Angola.

## Pergunta de investigação

> Como é a percepção pública das aplicações de mobilidade Yango e Heetch em Luanda e em que diferem o discurso institucional (notícias e páginas das empresas) e as experiências relatadas por utilizadores (comentários e vídeos do YouTube)?

## Âmbito

- **Apps incluídas:** Yango e Heetch (transporte por aplicação).
- **Área geográfica:** Luanda, Angola (incluindo conteúdos que se refiram explicitamente ao contexto de Luanda/Angola).
- **Período temporal (protocolo):** 1 de abril de 2022 a 15 de dezembro de 2026 (*assunção, ajustável*).
  - **Justificação:** cobre a chegada/expansão pública da Yango em Angola (abril de 2022) e o período de operação/expansão da Heetch em Luanda.
- **Fora do âmbito:** Bolt, Tupuca e T'Leva (identificados como trabalho futuro).
- **Decisão de âmbito (15/12/2026):** o trabalho foi delimitado a Yango e Heetch para garantir cobertura suficiente e viabilidade no prazo. Dados brutos já recolhidos fora do âmbito (ex.: Bolt) foram mantidos em `data/raw/`, mas marcados como excluídos (`included: false`).

## Fontes de dados

| Fonte | Método | Campos principais | Estado |
|---|---|---|---|
| Notícias/páginas web | `requests` + `BeautifulSoup` + `trafilatura` (`src/web.py`), com verificação de `robots.txt` | `source`, `url`, `title`, `date`, `text`, `collected_at`, `method`, `http_status`, `included` | Recolha inicial concluída (3 registos em `data/raw/web_raw.jsonl`; 2 dentro do âmbito) |
| Comentários do YouTube | YouTube Data API v3 (`src/youtube.py`) | `comment_id`, `video_id`, `author_display_name` (anonimizar), `published_at`, `text`, `like_count`, `reply_count` | **Pesquisa/verificação de candidatos feita; comentários NÃO recolhidos** |
| Transcrições de vídeos | `faster-whisper` (planeado) | `video_id`, `url`, `title`, `published_at`, `transcript_text`, `language`, `duration` | Não iniciado |
| Avaliações App Store | Apenas se permitido pelos termos | `rating`, `title`, `review_text`, `date`, `version`, `country` | Condicional / não iniciado |

## Dados web recolhidos (brutos)

Registos em `data/raw/web_raw.jsonl`:

| included | Data | Fonte | Título | URL |
|---:|---|---|---|---|
| true | 2023-03-03 | Forbes África Lusófona | «Há uma grande procura por um serviço moderno de transporte urbano em Angola» | https://forbesafricalusofona.com/ha-uma-grande-procura-por-um-servico-moderno-de-transporte-urbano-em-angola/ |
| false | 2023-12-13 | VerAngola | Bolt vai chegar a Angola. Empresa pronta para lançar serviços em Luanda | https://www.verangola.net/va/pt/122023/Transportes/38172/Bolt-vai-chegar-a-Angola-Empresa-pronta-para-lançar-serviços-em-Luanda.htm |
| true | 2025-01-14 | Expansão | Negócio de milhões mas semi-informal e de trabalho precário | https://expansao.co.ao/angola/detalhe/negocio-de-milhoes-mas-semi-informal-e-de-trabalho-precario-63620.html |

Observações:
- A página da Bolt foi mantida como dado bruto, mas excluída do âmbito (`included: false`).
- A página da Expansão menciona Yango e Heetch no mercado de ride-hailing em Luanda e foi usada para cobrir Heetch.
- HTML bruto guardado em `data/raw/html/`.

## YouTube — estado da pesquisa (15/12/2026)

- **Chamadas realizadas:** 17 `search.list` + 9 `videos.list` (inclui teste e verificação dos 6 IDs).
- **Quota estimada:** ~1709 unidades.
- **Candidatos:** 670 itens brutos; 349 IDs únicos com metadados; 169 dentro do âmbito (filtros mínimos).
- **Soma de comentários (dentro do âmbito):** 4222 (inclui categoria “geral” com ruído).
- **Núcleo Yango/Heetch/ambas:** 94 vídeos, 1567 comentários somados.
- **Ficheiros gerados:** `data/raw/video_candidatos.csv`, `data/raw/youtube_initial6.json`, `data/raw/youtube_search_summary.json`, `data/raw/video_candidatos_resumo_app.csv`, `data/raw/video_candidatos_top15.csv/.json`, `data/exports/youtube_top20_comentarios.png`.
- **Pendências:** triagem manual da lista final; recolha de comentários (não iniciada); transcrição (não iniciada).

### IDs iniciais verificados

| video_id | Situação |
|---|---|
| `nDyZbDqZ5Sw` | Existe; Yango; 0 comentários |
| `uKysXVCCDEw` | Existe; Yango; 1 comentário |
| `eYwPbRqyhhw` | Existe; Yango; 212 comentários |
| `aoDwtD_ewvg` | Existe; Yango; 43 comentários |
| `B3HhAkRmmBA` | Existe; **fora do âmbito** (Tupuca) |
| `w-amJm2nQ8Q` | Existe; geral/táxi apps (não foco Yango/Heetch) |

## Estrutura relevante

```text
data/raw/                 # dados brutos (não versionados por padrão)
data/processed/           # dados limpos (a gerar)
data/exports/             # gráficos/tabelas/saídas
notebooks/TP02_HenriqueMendes_20221014.ipynb
src/web.py                # recolha/extracção web
src/youtube.py            # pesquisa/metadados YouTube
README.md                 # documentação do projeto
```

## Reprodutibilidade e segurança

- Executar notebook de cima para baixo.
- Flags por defeito para evitar rede:
  - `EXECUTAR_RECOLHA_WEB=False`
  - `EXECUTAR_PESQUISA_YOUTUBE=False`
- A chave `YOUTUBE_API_KEY` deve ficar apenas no `.env` local (não versionado).
- Não imprimir nem gravar chaves/segredos em notebooks, CSVs ou commits.
- Respeitar `robots.txt`, termos das plataformas, quotas da API e privacidade.

## Limitações e riscos

- Cobertura menor da Heetch face à Yango (desequilíbrio na comparação).
- O nome “Heetch” pode trazer resultados de outros países; filtrar por Luanda/Angola/pt.
- Parte do conteúdo sobre Yango pode estar associada a incidentes de segurança/crime, enviesando sentimento.
- Extração web pode perder lead/data ou incluir ruído (assinaturas, artefactos de formatação).
- Categoria “geral” no YouTube contém ruído; exige triagem manual antes da recolha de comentários.

## Próximos passos

1. Triagem manual dos candidatos YouTube (priorizar Yango/Heetch/ambas, relevância Luanda/Angola).
2. Recolher comentários dos vídeos selecionados (com deduplicação e anonimização).
3. Expandir recolha web com mais páginas dentro do âmbito (equilibrar Yango/Heetch).
4. Transcrever vídeos selecionados (se necessário) com `faster-whisper`.
5. Limpeza, normalização e integração multimodal.
6. Análise comparativa e relatório final.
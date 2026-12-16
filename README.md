# TP02 — Mineração de Dados Multimodal (ISPTEC)

Projeto prático da unidade curricular **Mineração de Dados** (ISPTEC), focado na recolha, pré-processamento e integração de dados multimodais sobre mobilidade urbana em Luanda.

## 1. Contexto

As aplicações de transporte por aplicação têm vindo a ganhar espaço em Luanda, com impacto na mobilidade urbana, nos preços, na segurança percebida e na experiência de passageiros e motoristas. Este trabalho analisa a percepção pública em torno de duas apps: **Yango** e **Heetch**.

## 2. Pergunta de investigação

> **Como é a percepção pública das aplicações de mobilidade Yango e Heetch em Luanda e em que diferem o discurso institucional (notícias e páginas das empresas) e as experiências relatadas por utilizadores (comentários e vídeos do YouTube)?**

## 3. Âmbito

- **Apps analisadas:** Yango e Heetch (transporte por aplicação).
- **Área geográfica:** Luanda, Angola (com conteúdos que se refiram explicitamente ao contexto de Luanda/Angola).
- **Período de recolha (protocolo):** 1 de abril de 2022 a 15 de dezembro de 2026 (*assunção, ajustável*).
  - Justificação: o início cobre a fase de chegada/expansão pública da Yango em Angola (abril de 2022) e o período de operação/expansão da Heetch.
- **Fora do âmbito (trabalho futuro):** Bolt, Tupuca e T'Leva. Registos brutos já recolhidos fora do âmbito podem ser mantidos em `data/raw/`, mas devem ser marcados como excluídos (`included: false`).
- **Natureza da comparação:** a Heetch tem menor presença digital/cobertura mediática do que a Yango em Luanda, pelo que a comparação entre as duas apps é **exploratória** e os resultados não devem ser generalizados.

## 4. Fontes de dados (protocolo)

| Fonte | Tipo | Método | Estado |
|---|---|---|---|
| Notícias/páginas web | Texto institucional/jornalístico | `requests` + `BeautifulSoup` + `trafilatura` (`src/web.py`) | Recolha inicial feita (páginas públicas, com verificação de `robots.txt`) |
| Comentários do YouTube | Texto de utilizadores | YouTube Data API v3 (`src/youtube.py`) | Pesquisa/verificação de candidatos feita; **comentários ainda não recolhidos** |
| Transcrições de vídeos | Áudio/vídeo -> texto | `faster-whisper` (planeado) | Não iniciado |
| Avaliações App Store | Texto de utilizadores | Apenas se permitido pelos termos | Condicional / não iniciado |

> A recolha respeita `robots.txt`, termos de uso, quotas da API e princípios de minimização de dados.

## 5. Estrutura do repositório

```text
tp02-dm/
├── data/
│   ├── raw/                  # Dados brutos (não alterar; conteúdo ignorado no git)
│   │   ├── html/             # HTML bruto das páginas web recolhidas
│   │   └── .gitkeep
│   ├── processed/            # Dados limpos/normalizados (a gerar)
│   └── exports/              # Resultados para entrega (tabelas, gráficos, figuras)
├── notebooks/
│   └── TP02_HenriqueMendes_20221014.ipynb   # Notebook principal
├── reports/                  # Relatório técnico (PDF)
├── src/
│   ├── web.py                # Funções de recolha/extracção web
│   └── youtube.py            # Funções de pesquisa/metadados YouTube API v3
├── .env.example              # Exemplo de variáveis de ambiente (sem segredos)
├── .gitignore
├── requirements.txt
├── requirements-freeze.txt
└── README.md
```

## 6. Requisitos

- Python 3.11+ (recomendado)
- Dependências em `requirements.txt`
- Para a parte do YouTube: chave da **YouTube Data API v3** no ficheiro `.env` local

Instalação (exemplo):

```bash
conda create -n tp02-dm python=3.11 -y
conda activate tp02-dm
python -m pip install -r requirements.txt
```

## 7. Configuração do `.env`

Copiar o exemplo e preencher localmente (o `.env` **não deve ser versionado**):

```bash
cp .env.example .env
```

Conteúdo esperado:

```env
YOUTUBE_API_KEY=coloque_a_sua_chave_aqui
```

Notas de segurança:
- Nunca colocar a chave no notebook, no código-fonte, em CSVs ou em commits.
- O `.gitignore` já ignora `.env`.
- Se uma chave for exposta acidentalmente, deve ser rotacionada no Google Cloud.

## 8. Como reproduzir

### 8.1 Notebook (execução normal)

```bash
jupyter lab
```

Abrir `notebooks/TP02_HenriqueMendes_20221014.ipynb` e executar as células de cima para baixo.

### 8.2 Execução por linha de comando

```bash
python -m nbconvert --to notebook --execute notebooks/TP02_HenriqueMendes_20221014.ipynb --output-dir _tmp --output TP02_HenriqueMendes_20221014.executed.ipynb --ExecutePreprocessor.timeout=300
```

### 8.3 Flags de segurança (rede)

Para evitar pedidos de rede acidentais, o notebook usa flags:

- `EXECUTAR_RECOLHA_WEB=False` (padrão): não faz pedidos web; lê dados já guardados.
- `EXECUTAR_PESQUISA_YOUTUBE=False` (padrão): não faz chamadas à YouTube API.

Só alterar para `True` quando se pretende repetir a recolha/pesquisa de forma controlada.

## 9. Dados brutos e reprodutibilidade

- `data/raw/` contém os dados brutos tal como recolhidos (não reescrever; apenas acrescentar quando aplicável).
- O HTML bruto das páginas web é guardado em `data/raw/html/`.
- Os registos web são guardados em `data/raw/web_raw.jsonl` (1 registo por linha).
- Os dados brutos não são versionados no Git por defeito (ver `.gitignore`), para evitar exposição de conteúdo/dados desnecessários.
- Scripts/módulos em `src/` devem ser reutilizáveis e usados pelo notebook para evitar duplicação de lógica.

## 10. Ética e privacidade

- Não recolher nem publicar dados pessoais desnecessários.
- Anonimizar identificadores de autores quando aplicável (ex.: nomes de utilizadores em comentários).
- Não contornar bloqueios técnicos, paywalls ou protecções de acesso.
- Respeitar `robots.txt`, termos de serviço e quotas das APIs.
- Apresentar resultados de forma agregada e com transparência sobre limitações/vieses.

## 11. Limitações conhecidas

- A Heetch tende a ter menor cobertura mediática/volume de comentários que a Yango, o que pode desequilibrar a comparação.
- O nome "Heetch" aparece em outros países; é necessário filtrar por Luanda/Angola e português.
- Parte do conteúdo sobre Yango pode estar associado a incidentes de segurança/crime, enviesando o sentimento.
- A extração automática de páginas web pode introduzir ruído (menus, datas em falta, assinaturas/autoria no texto).

## 12. Estado atual

- [x] Exercício 1 — Ambiente e reprodutibilidade
- [x] Exercício 2 — Protocolo de recolha
- [x] Exercício 3 — Recolha Web (inicial, com verificação de robots)
- [x] Exercício 4 — Preparação/pesquisa de candidatos YouTube (metadados; sem recolha de comentários)
- [ ] Recolha de comentários YouTube
- [ ] Transcrição de áudio/vídeo
- [ ] Integração multimodal
- [ ] Análise/modelação final

## 13. Autor

- **Estudante:** Henrique Mendes
- **Número:** 20221014
- **Instituição:** ISPTEC
- **Unidade curricular:** Mineração de Dados

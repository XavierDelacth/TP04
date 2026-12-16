# Exercício 4 — Recolha executada de comentários YouTube (Yango/Heetch em Luanda)

**Data:** 2026-12-16  
**Projeto:** tp02-dm (TP04) — raiz = pasta atual `TP04`  
**Âmbito:** Yango e Heetch em Luanda (comparação **exploratória**)  
**API:** YouTube Data API v3 (oficial). Sem download de áudio/vídeo.  
**Segurança:** valor da chave e do `COMMENT_SALT` **não** é impresso, registado nem escrito fora de `.env` (verificação abaixo).

## 1. Estado de cada passo

| Passo | Estado | Observações |
| --- | --- | --- |
| 1. `.env` existe; `YOUTUBE_API_KEY` definida e não vazia | **OK** | `.env` presente; `YOUTUBE_API_KEY=presente`. `.env` está no `.gitignore`. |
| 2. `src/youtube.py` e célula de recolha carregam `.env` com `load_dotenv(dotenv_path=...)` apontando explicitamente para a raiz | **OK** | `src/youtube.py` usa `load_dotenv(dotenv_path=env_path, override=False)`; notebook usa `RAIZ/".env"` (caminho explícito mesmo ao correr a partir de `notebooks/`). `COMMENT_SALT` lido/gravado nesse `.env`. |
| 3. Teste barato `videos.list` (ID `eYwPbRqyhhw`, `part=snippet,statistics`) | **OK** | HTTP 200; 1 item; `commentCount=212`. Sem expor a chave. |
| 4. `EXECUTAR_RECOLHA_COMENTARIOS=True` + nbconvert (timeout 1800 s, saída em `_tmp/`) | **OK** | Notebook executado de cima a baixo; resultado em `_tmp/TP02_HenriqueMendes_20221014.ex4_collect.ipynb`. Recolha cobriu exatamente os 16 vídeos de `data/raw/youtube_videos_selecionados.csv`. |
| 5. Flag reposta a `False` + nova execução só local | **OK** | Flag confirmada `False` no notebook-fonte; segundo nbconvert em `_tmp/TP02_HenriqueMendes_20221014.ex4_local.ipynb` (só leitura de dados locais). |
| 6. Validação do JSONL e procura de segredos | **OK** | JSONL válido; campos obrigatórios presentes; sem campos proibidos; chave/salt não encontrados fora de `.env`. |
| 7. Estatísticas locais em `data/exports/` | **OK** | Gráfico, CSVs de volume, média/mediana, 30 termos e tabela por vídeo gerados a partir do JSONL local, sem rede. |
| Recolha de comentários/respostas | **OK** | 1006 registos (676 de topo + 330 respostas), deduplicados por `comment_id`. |
| Erros por vídeo | **OK** | 0 erros reportados. |

## 2. Resultados da recolha

### Totais

| Métrica | Valor |
| --- | ---: |
| Comentários de topo | 676 |
| Respostas | 330 |
| Total de registos (comentários + respostas) | 1006 |
| Quota gasta na recolha (1 unidade/chamada) | 22 |
| Quota do teste `videos.list` (fora da recolha) | 1 |
| Quota total estimada (teste + recolha) | 23 |
| Erros por vídeo | 0 |
| Linhas com JSON inválido | 0 |
| `comment_id` duplicados | 0 |

### Por grupo

| grupo | comentários de topo | respostas | total registos |
| --- | ---: | ---: | ---: |
| yango_nucleo | 236 | 109 | 345 |
| yango_confirmar | 231 | 116 | 347 |
| heetch | 54 | 23 | 77 |
| contexto_taxi_angola | 155 | 82 | 237 |

### Por app (Yango = `yango_nucleo` + `yango_confirmar`; Heetch = `heetch`; contexto = `contexto_taxi_angola`)

| app | comentários de topo | respostas | total registos |
| --- | ---: | ---: | ---: |
| Yango | 467 | 225 | 692 |
| Heetch | 54 | 23 | 77 |
| Contexto (geral) | 155 | 82 | 237 |

## 3. Por vídeo — recolhido vs. indicado e erros

| video_id | grupo | indicado (metadados) | recolhido | diferença | erros |
| --- | --- | ---: | ---: | ---: | --- |
| eYwPbRqyhhw | yango_nucleo | 212 | 212 | 0 | nenhum |
| Xj8zYkIKjiM | yango_nucleo | 52 | 52 | 0 | nenhum |
| L1IEOQ-VIu4 | yango_nucleo | 38 | 38 | 0 | nenhum |
| aoDwtD_ewvg | yango_nucleo | 43 | 43 | 0 | nenhum |
| tilpFBWeIBA | yango_confirmar | 198 | 198 | 0 | nenhum |
| 4L52oRZ2Agc | yango_confirmar | 19 | 19 | 0 | nenhum |
| H7FC_bpEhxA | yango_confirmar | 17 | 17 | 0 | nenhum |
| rA6mMTm6jrc | yango_confirmar | 40 | 40 | 0 | nenhum |
| a0pxJl-CiLE | yango_confirmar | 73 | 73 | 0 | nenhum |
| YG_cy84ZTbw | heetch | 20 | 20 | 0 | nenhum |
| yHKPMRcokPg | heetch | 33 | 33 | 0 | nenhum |
| YSLJX9R8c1Q | heetch | 24 | 24 | 0 | nenhum |
| VZw1xZHcrHg | contexto_taxi_angola | 135 | 135 | 0 | nenhum |
| RnngMRbyuAM | contexto_taxi_angola | 39 | 39 | 0 | nenhum |
| wnsfUFWWiWw | contexto_taxi_angola | 36 | 36 | 0 | nenhum |
| MDIg8xgf0ic | contexto_taxi_angola | 27 | 27 | 0 | nenhum |

`threads_vistos` por vídeo (da recolha) e quota por vídeo não são apresentados em separado; o total de chamadas foi 22 (1 `commentThreads.list` por vídeo + 6 `comments.list` adicionais para respostas em falta). Ver `data/raw/youtube_comments_collect_summary.json`.

## 4. Validação do JSONL (`data/raw/youtube_comments_raw.jsonl`)

| Verificação | Resultado |
| --- | --- |
| Linhas totais | 1006 |
| JSON válido em todas as linhas | **OK** (0 inválidas) |
| Campos obrigatórios (`platform`, `video_id`, `comment_id`, `parent_id`, `text`, `published_at`, `updated_at`, `like_count`, `reply_count`, `author_id_pseudonimo`, `collected_at`, `method`, `video_group`) | **OK** (0 em falta) |
| `authorDisplayName`, `authorChannelUrl`, `authorProfileImageUrl` | **OK** (0 presentes) |
| Deduplicação por `comment_id` | **OK** (0 duplicados) |
| Chave/salt noutros ficheiros além de `.env` | **Não encontrado** (ver abaixo) |

Resultado da procura de segredos fora de `.env`:
- `YOUTUBE_API_KEY`: **não encontrado** fora de `.env`.
- `COMMENT_SALT`: **não encontrado** fora de `.env`.

## 5. Estatísticas locais (sem rede)

### Volume por mês (`data/exports/youtube_volume_por_mes.csv`)

| mês | n |
| --- | ---: |
| 2022-05 | 37 |
| 2022-06 | 115 |
| 2022-07 | 30 |
| 2022-08 | 22 |
| 2022-09 | 12 |
| 2022-10 | 4 |
| 2022-11 | 9 |
| 2022-12 | 2 |
| 2023-01 | 3 |
| 2023-02 | 4 |
| 2023-03 | 9 |
| 2023-04 | 4 |
| 2023-05 | 10 |
| 2023-06 | 7 |
| 2023-07 | 7 |
| 2023-08 | 13 |
| 2023-09 | 5 |
| 2023-10 | 6 |
| 2023-11 | 16 |
| 2023-12 | 65 |
| 2024-01 | 13 |
| 2024-02 | 9 |
| 2024-03 | 12 |
| 2024-04 | 7 |
| 2024-05 | 3 |
| 2024-06 | 7 |
| 2024-07 | 6 |
| 2024-08 | 5 |
| 2024-09 | 4 |
| 2024-10 | 15 |
| 2024-11 | 13 |
| 2024-12 | 4 |
| 2025-01 | 10 |
| 2025-02 | 6 |
| 2025-03 | 2 |
| 2025-04 | 1 |
| 2025-05 | 13 |
| 2025-06 | 175 |
| 2025-07 | 30 |
| 2025-08 | 14 |
| 2025-09 | 80 |
| 2025-10 | 64 |
| 2025-11 | 1 |
| 2025-12 | 4 |
| 2026-01 | 4 |
| 2026-02 | 5 |
| 2026-03 | 5 |
| 2026-04 | 21 |
| 2026-05 | 35 |
| 2026-06 | 3 |
| 2026-07 | 5 |
| 2026-08 | 36 |
| 2026-09 | 7 |
| 2026-10 | 3 |
| 2026-11 | 2 |
| 2026-12 | 2 |

Gráfico: `data/exports/youtube_volume_por_dia_mes.png`.  
Volume por dia: `data/exports/youtube_volume_por_dia.csv` (não transcrito aqui por ser extenso).

### Interações (`like_count + reply_count`)

| Métrica | Valor |
| --- | ---: |
| Média | 1.73 |
| Mediana | 1.0 |

### 30 termos mais frequentes em português (stopwords removidas)

| # | termo | frequência |
| ---: | --- | ---: |
| 1 | obrigado | 103 |
| 2 | yango | 63 |
| 3 | angola | 52 |
| 4 | bom | 49 |
| 5 | tem | 47 |
| 6 | juntos | 45 |
| 7 | fazer | 42 |
| 8 | mano | 41 |
| 9 | trabalho | 39 |
| 10 | dinheiro | 37 |
| 11 | boa | 36 |
| 12 | motorista | 36 |
| 13 | vídeo | 34 |
| 14 | euclides | 33 |
| 15 | parabéns | 31 |
| 16 | canal | 30 |
| 17 | top | 30 |
| 18 | gostei | 30 |
| 19 | podcast | 27 |
| 20 | quero | 27 |
| 21 | dia | 27 |
| 22 | sou | 24 |
| 23 | favor | 22 |
| 24 | grande | 21 |
| 25 | carro | 21 |
| 26 | tenho | 20 |
| 27 | faz | 20 |
| 28 | olá | 19 |
| 29 | aplicativo | 19 |
| 30 | amigo | 19 |

### Percentagem global de comentários que mencionam termos-chave

| indicador | n comentários | percentagem |
| --- | ---: | ---: |
| menciona_yango | 53 | 5.27% |
| menciona_heetch | 13 | 1.29% |
| menciona_luanda_ou_angola | 65 | 6.46% |
| menciona_kwanza_kz_preco | 29 | 2.88% |
| menciona_seguranca | 15 | 1.49% |
| menciona_demora_espera | 3 | 0.30% |
| menciona_motorista_taxista | 45 | 4.47% |

### Tabela por vídeo — proporção de comentários que mencionam ≥1 termo-chave

Termos considerados: `yango`, `heetch`, `luanda`, `angola`, `kwanza`, `kz`, `preço`, `segurança`, `demora`, `espera`, `motorista`, `taxista` (e variações usadas no notebook). **Nenhum vídeo/comentário foi excluído nesta fase.**

| video_id | titulo | grupo | n_registos | n_menciona_algum_termo | pct_menciona_algum_termo |
| --- | --- | --- | ---: | ---: | ---: |
| VZw1xZHcrHg | ELE GANHA 20 MIL KWANZAS DIARIAMENTE FAZENDO TÁXI COM UM CARRO VELHO EM LUANDA | contexto_taxi_angola | 135 | 36 | 26.67 |
| wnsfUFWWiWw | 💸 QUANTO GANHA UM TAXISTA EM ANGOLA? FIZ O TESTE POR 1 DIA (LUANDA 🇦🇴) | contexto_taxi_angola | 36 | 6 | 16.67 |
| RnngMRbyuAM | Quanto Se Ganha com Taxi de Aplicativo em Angola? Dumilde Girou Luanda e Faturou Nessas Plataformas. | contexto_taxi_angola | 39 | 3 | 7.69 |
| MDIg8xgf0ic | 5 Aplicativos para ganhar dinheiro em ANGOLA | contexto_taxi_angola | 27 | 1 | 3.70 |
| YSLJX9R8c1Q | Emprego para Motoristas Heetch, Part Time, Ligeiro e Pesados | heetch | 24 | 10 | 41.67 |
| yHKPMRcokPg | HEETCH Angola \| As melhores empresas de Angola c/ Tamara Gonçalves | heetch | 33 | 8 | 24.24 |
| YG_cy84ZTbw | Álvaro de Veciana - A história da Heetch em Angola \| Clube da Micha | heetch | 20 | 1 | 5.00 |
| 4L52oRZ2Agc | ESCÂNDALO NA Yango: Motoristas acusados de alterar preços no destino! | yango_confirmar | 19 | 12 | 63.16 |
| H7FC_bpEhxA | Yango: Um Serviço De Táxi Que Aos Poucos Vai Somando Problemas Com Cobranças Injusta | yango_confirmar | 17 | 6 | 35.29 |
| tilpFBWeIBA | GANHE 1 MILHÃO DE KWANZAS POR MÊS A PARTIR DE HOJE | yango_confirmar | 198 | 41 | 20.71 |
| a0pxJl-CiLE | VIREI MOTORISTA DA YANGO POR 2 DIAS \| ALCY VLOG 10 | yango_confirmar | 73 | 10 | 13.70 |
| rA6mMTm6jrc | YANGO VS TÁXI NORMAL \| OS CALABOCA | yango_confirmar | 40 | 5 | 12.50 |
| Xj8zYkIKjiM | Assassinato de motorista Yango causa revolta em Angola | yango_nucleo | 52 | 17 | 32.69 |
| L1IEOQ-VIu4 | Motorista da Yango é encontrado morto na lixeira do Benfica, em Luanda | yango_nucleo | 38 | 8 | 21.05 |
| eYwPbRqyhhw | Ele factura 10 milhões de dólares por mês \| Dinheiro Limpo Podcast ep.48 | yango_nucleo | 212 | 16 | 7.55 |
| aoDwtD_ewvg | INGLÊS, YANGO e MULTINACIONAIS - A Jornada de IVAN MUGIMBO -Angopolyglot Podcast | yango_nucleo | 43 | 0 | 0.00 |

## 6. Estimativa honesta de registos úteis face à meta de 1000

| Item | Valor / estimativa |
| --- | --- |
| Registos brutos recolhidos (comentários + respostas) | 1006 |
| Meta de registos textuais no protocolo (Ex. 2) | ≥ 1000 (de ≥ 3 fontes) |
| Registos com pelo menos um termo-chave temático | 208 (≈ 20.7% do total; ver soma da coluna `n_menciona_algum_termo` da tabela por vídeo) |
| Registos úteis estimados após limpeza (Ex. 7) | ~200–400 (dependendo da regra de relevância Luanda/Angola + Yango/Heetch + ruído) |

**Leitura honesta:** o volume bruto de comentários do YouTube já atinge e ultrapassa a meta numérica de 1000 registos, mas **não significa 1000 registos úteis**. Cerca de 20% mencionam explicitamente pelo menos um termo temático; o resto inclui cumprimentos, ruído e conteúdo genérico. Além disso, a Heetch contribui com apenas 77 registos (7,7%), reforçando o caráter **exploratório** da comparação. A limpeza/triagem do Ex. 7 decidirá o corpus final; nenhuma exclusão foi feita nesta fase.

## 7. Ficheiros criados ou alterados

| Ficheiro | Estado | Finalidade |
| --- | --- | --- |
| `notebooks/TP02_HenriqueMendes_20221014.ipynb` | **Alterado** | Ex. 4 reescrito; flag `EXECUTAR_RECOLHA_COMENTARIOS` (agora `False`); parâmetros, recolha, estatísticas e documentação. |
| `src/youtube.py` | **Alterado** | `carregar_chave_api` com `load_dotenv(dotenv_path=..., override=False)` para caminho explícito da raiz. |
| `.env` | **Alterado (local, não versionado)** | `COMMENT_SALT` gerado uma vez e guardado; `YOUTUBE_API_KEY` pré-existente. Valores nunca impressos. |
| `data/raw/youtube_videos_selecionados.csv` | **Criado/verificado** | 16 vídeos, metadados lidos localmente. |
| `data/raw/youtube_comments_raw.jsonl` | **Criado** | 1006 registos de comentários/respostas (append, deduplicado). |
| `data/raw/youtube_comments_collect_summary.json` | **Criado** | Erros por vídeo, quota gasta, contagens por vídeo. |
| `data/exports/youtube_volume_por_dia_mes.png` | **Criado** | Gráfico de volume por dia/mês. |
| `data/exports/youtube_volume_por_dia.csv` | **Criado** | Volume por dia. |
| `data/exports/youtube_volume_por_mes.csv` | **Criado** | Volume por mês. |
| `data/exports/youtube_termos_por_video.csv` | **Criado** | Tabela por vídeo com proporção de menções temáticas. |
| `_tmp/TP02_HenriqueMendes_20221014.ex4_collect.ipynb` | **Criado** | Notebook executado com flag `True` (recolha). |
| `_tmp/TP02_HenriqueMendes_20221014.ex4_local.ipynb` | **Criado** | Notebook executado com flag `False` (só local). |
| `reports/ex4_youtube_recolha_executada_2026-12-16.md` | **Criado** | Este relatório. |

Não foi feito commit.

## 8. Confirmação final de segurança/estado

- `YOUTUBE_API_KEY` e `COMMENT_SALT`: **presentes apenas em `.env`** (que está no `.gitignore`); **não encontrados** em nenhum outro ficheiro do projeto após varredura.
- Valores da chave/salt: **não impressos** em outputs de notebook, logs, CSV, JSONL, erros ou neste relatório.
- Flag `EXECUTAR_RECOLHA_COMENTARIOS` no notebook-fonte: **False** (confirmado após a segunda execução local).
- Áudio/vídeo: **não descarregados**.
- Rede: usada apenas no teste `videos.list` e na recolha de comentários (quota total estimada 23 unidades); a execução final do notebook foi **só local**.

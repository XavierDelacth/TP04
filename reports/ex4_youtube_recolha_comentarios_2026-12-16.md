# Exercício 4 — YouTube (recolha de comentários) — Relatório de preparação/execução

**Data:** 2026-12-16  
**Projeto:** tp02-dm (TP04)  
**Âmbito:** Yango e Heetch em Luanda (comparação **exploratória**)  
**Plataforma:** YouTube (YouTube Data API v3, oficial)

## 1. Confirmação de segurança (chave/API)

- **Nenhuma chave foi impressa, registada ou escrita** em ficheiros do projeto. Verificação por varrimento local: não existem valores de `YOUTUBE_API_KEY` nem de `COMMENT_SALT` escritos em ficheiros do repo (o `.env`/`.env` pai **não existem** neste workspace; a variável de ambiente `YOUTUBE_API_KEY` também não está definida).
- **Nenhum pedido de rede foi feito** nesta execução: o notebook foi corrido de cima a baixo com `EXECUTAR_RECOLHA_COMENTARIOS=False` (padrão). A célula de recolha apenas reporta que está desativada.
- **Não houve download de áudio nem de vídeo.**
- O `COMMENT_SALT` **não foi gerado/escrito** (só é gerado quando a recolha é executada com `EXECUTAR_RECOLHA_COMENTARIOS=True` e é guardado no `.env` local, sem ser impresso).

## 2. Estado da recolha

- **Recolha de comentários NÃO executada** (bloqueio esperado): `YOUTUBE_API_KEY` não está presente em `.env`/ambiente neste workspace, e a flag está `False` por defeito. O código de recolha está implementado no notebook e pronto para correr quando a chave estiver disponível e a flag for definida como `True`.
- **Quota gasta:** 0 unidades (nenhuma chamada à API).
- **Ficheiro `data/raw/youtube_comments_raw.jsonl`:** não criado (não houve recolha).

## 3. Parâmetro / seleção (sem rede)

- `EXECUTAR_RECOLHA_COMENTARIOS = False` (por defeito) adicionado no notebook (Ex. 4). Só quando `True` faz pedidos de rede.
- Metadados dos **16 vídeos** registados localmente (lidos de `data/raw/video_candidatos.csv`, sem chamadas de rede) em `data/raw/youtube_videos_selecionados.csv`.
- IDs excluídos da recolha: `SXRjjaqIKoA` (música/visualizer) e qualquer outro fora da lista fechada.

### Vídeos selecionados (16)

| video_id | titulo | canal | data_publicacao | duracao_segundos | num_comentarios (candidatos) | licenca | grupo |
| --- | --- | --- | --- | ---: | ---: | --- | --- |
| eYwPbRqyhhw | Ele factura 10 milhões de dólares por mês / Dinheiro Limpo Podcast ep. | Dinheiro Limpo | 2025-06-19 | 4268 | 212 | youtube | yango_nucleo |
| Xj8zYkIKjiM | Assassinato de motorista Yango causa revolta em Angola | Joaquim Kanumbua | 2025-09-30 | 789 | 52 | youtube | yango_nucleo |
| L1IEOQ-VIu4 | Motorista da Yango é encontrado morto na lixeira do Benfica, em Luanda | Henrique Stress | 2025-09-30 | 697 | 38 | youtube | yango_nucleo |
| aoDwtD_ewvg | INGLÊS, YANGO e MULTINACIONAIS - A Jornada de IVAN MUGIMBO -Angopolygl | Angopolyglot - Línguas Conectam Pessoas | 2025-09-25 | 2582 | 43 | youtube | yango_nucleo |
| tilpFBWeIBA | GANHE 1 MILHÃO DE KWANZAS POR MÊS A PARTIR DE HOJE | Dinheiro Limpo | 2022-06-14 | 557 | 198 | youtube | yango_confirmar |
| 4L52oRZ2Agc | ESCÂNDALO NA Yango: Motoristas acusados de alterar preços no destino! | Henrique Stress | 2026-04-19 | 842 | 19 | youtube | yango_confirmar |
| H7FC_bpEhxA | Yango: Um Serviço De Táxi Que Aos Poucos Vai Somando Problemas Com Cob | Beleza Em Pessoa | 2023-11-13 | 456 | 17 | youtube | yango_confirmar |
| rA6mMTm6jrc | YANGO VS TÁXI NORMAL / OS CALABOCA | Epandytv | 2026-08-22 | 768 | 40 | youtube | yango_confirmar |
| a0pxJl-CiLE | VIREI MOTORISTA DA YANGO POR 2 DIAS / ALCY VLOG 10 | ALCY | 2023-12-22 | 1241 | 73 | youtube | yango_confirmar |
| YG_cy84ZTbw | Álvaro de Veciana - A história da Heetch em Angola / Clube da Micha | Clube da Micha | 2022-07-20 | 2172 | 20 | youtube | heetch |
| yHKPMRcokPg | HEETCH Angola / As melhores empresas de Angola c/ Tamara Gonçalves | Clube da Micha | 2022-08-22 | 1214 | 33 | youtube | heetch |
| YSLJX9R8c1Q | Emprego para Motoristas Heetch, Part Time, Ligeiro e Pesados | Juliana Vagaa | 2024-10-29 | 656 | 24 | youtube | heetch |
| VZw1xZHcrHg | ELE GANHA 20 MIL KWANZAS DIARIAMENTE FAZENDO TÁXI COM UM CARRO VELHO E | Vlogs do Primata | 2022-05-31 | 1399 | 135 | youtube | contexto_taxi_angola |
| RnngMRbyuAM | Quanto Se Ganha com Taxi de Aplicativo em Angola? Dumilde Girou Luanda | eMaLENGUE | 2023-02-13 | 4038 | 39 | youtube | contexto_taxi_angola |
| wnsfUFWWiWw | 💸 QUANTO GANHA UM TAXISTA EM ANGOLA? FIZ O TESTE POR 1 DIA (LUANDA 🇦🇴) | Familia Silvestre vlogs | 2026-05-05 | 566 | 36 | youtube | contexto_taxi_angola |
| MDIg8xgf0ic | 5 Aplicativos para ganhar dinheiro em ANGOLA | Faustino Goioma - Educador Digital | 2025-05-01 | 391 | 27 | youtube | contexto_taxi_angola |

## 4. Implementação da recolha (pronta, mas não executada)

Implementada no notebook (célula de recolha, sob `if EXECUTAR_RECOLHA_COMENTARIOS:`):
- `commentThreads.list` com `part=snippet,replies`, `maxResults=100`, `textFormat=plainText`, paginação por `pageToken` até ao fim.
- `comments.list` (part=`snippet`) para respostas adicionais quando `totalReplyCount` > respostas devolvidas no thread.
- Erros/403/404/comentários desativados tratados por vídeo (registados em resumo, sem rebentar).
- Quota contabilizada (1 unidade por chamada) e registada em `data/raw/youtube_comments_collect_summary.json`.
- Saída: `data/raw/youtube_comments_raw.jsonl` (1 linha por comentário/resposta) com campos: `platform="youtube"`, `video_id`, `comment_id`, `parent_id` (vazio se topo), `text`, `published_at`, `updated_at`, `like_count`, `reply_count`, `author_id_pseudonimo`, `collected_at` (UTC ISO), `method="YouTube Data API v3 commentThreads/comments"`, `video_group`.
- **Sem** nome de utilizador, URL de canal ou foto.
- Pseudonimização: SHA-256(`authorChannelId + "|" + COMMENT_SALT`) truncado; `COMMENT_SALT` gerado uma vez e guardado em `.env` (não versionado), nunca impresso.
- Deduplicação por `comment_id`; append sem reescrever linhas existentes.

## 5. Nº de comentários/respostas recolhidos

| Métrica | Valor |
| --- | ---: |
| Total comentários+respostas recolhidos | 0 (recolha não executada; sem chave) |
| Quota gasta | 0 |

### Por grupo (recolhidos)

| grupo | n_registos recolhidos |
| --- | ---: |
| yango_nucleo | 0 |
| yango_confirmar | 0 |
| heetch | 0 |
| contexto_taxi_angola | 0 |

### Por app (recolhidos, mapeamento por grupo)

| app | n_registos recolhidos |
| --- | ---: |
| Yango (`yango_nucleo` + `yango_confirmar`) | 0 |
| Heetch (`heetch`) | 0 |
| Contexto (geral) (`contexto_taxi_angola`) | 0 |

**Erros por vídeo:** nenhum (nenhuma chamada feita). Quando executada, a recolha regista erros por vídeo em `data/raw/youtube_comments_collect_summary.json`.

## 6. Estatísticas do Ex. 4 (a partir do ficheiro local, sem rede)

- O ficheiro `data/raw/youtube_comments_raw.jsonl` **não existe** (recolha não executada), pelo que as estatísticas dependentes de comentários (volume por dia/mês, média/mediana de interações, 30 termos frequentes PT, % menções) **não puderam ser calculadas ainda**. O notebook contém o código que as calcula automaticamente a partir do JSONL local quando existir (sem rede) e exporta gráficos/tabelas para `data/exports/`.
- **Não foi excluído nenhum vídeo nesta fase.**

### Tabela por vídeo (ponto 4) — proporção de comentários que mencionam ≥1 termo-chave

Termos: "yango", "heetch", "luanda/angola", "kwanza/kz/preço", "segurança", "demora/espera", "motorista/taxista".  
*Pendente de cálculo — preencher após recolha (o notebook gera `data/exports/youtube_termos_por_video.csv`):*

| video_id | titulo | grupo | n_registos | n_menciona_algum_termo | pct_menciona_algum_termo |
| --- | --- | --- | ---: | ---: | ---: |
| eYwPbRqyhhw | Ele factura 10 milhões de dólares por mês / Dinheiro Limpo Podcast ep. | yango_nucleo | pendente | pendente | pendente |
| Xj8zYkIKjiM | Assassinato de motorista Yango causa revolta em Angola | yango_nucleo | pendente | pendente | pendente |
| L1IEOQ-VIu4 | Motorista da Yango é encontrado morto na lixeira do Benfica, em Luanda | yango_nucleo | pendente | pendente | pendente |
| aoDwtD_ewvg | INGLÊS, YANGO e MULTINACIONAIS - A Jornada de IVAN MUGIMBO -Angopolygl | yango_nucleo | pendente | pendente | pendente |
| tilpFBWeIBA | GANHE 1 MILHÃO DE KWANZAS POR MÊS A PARTIR DE HOJE | yango_confirmar | pendente | pendente | pendente |
| 4L52oRZ2Agc | ESCÂNDALO NA Yango: Motoristas acusados de alterar preços no destino! | yango_confirmar | pendente | pendente | pendente |
| H7FC_bpEhxA | Yango: Um Serviço De Táxi Que Aos Poucos Vai Somando Problemas Com Cob | yango_confirmar | pendente | pendente | pendente |
| rA6mMTm6jrc | YANGO VS TÁXI NORMAL / OS CALABOCA | yango_confirmar | pendente | pendente | pendente |
| a0pxJl-CiLE | VIREI MOTORISTA DA YANGO POR 2 DIAS / ALCY VLOG 10 | yango_confirmar | pendente | pendente | pendente |
| YG_cy84ZTbw | Álvaro de Veciana - A história da Heetch em Angola / Clube da Micha | heetch | pendente | pendente | pendente |
| yHKPMRcokPg | HEETCH Angola / As melhores empresas de Angola c/ Tamara Gonçalves | heetch | pendente | pendente | pendente |
| YSLJX9R8c1Q | Emprego para Motoristas Heetch, Part Time, Ligeiro e Pesados | heetch | pendente | pendente | pendente |
| VZw1xZHcrHg | ELE GANHA 20 MIL KWANZAS DIARIAMENTE FAZENDO TÁXI COM UM CARRO VELHO E | contexto_taxi_angola | pendente | pendente | pendente |
| RnngMRbyuAM | Quanto Se Ganha com Taxi de Aplicativo em Angola? Dumilde Girou Luanda | contexto_taxi_angola | pendente | pendente | pendente |
| wnsfUFWWiWw | 💸 QUANTO GANHA UM TAXISTA EM ANGOLA? FIZ O TESTE POR 1 DIA (LUANDA 🇦🇴) | contexto_taxi_angola | pendente | pendente | pendente |
| MDIg8xgf0ic | 5 Aplicativos para ganhar dinheiro em ANGOLA | contexto_taxi_angola | pendente | pendente | pendente |

## 7. Documentação incluída no notebook (Ex. 4)

Adicionada secção markdown no notebook com: plataforma/método, campos recolhidos, pseudonimização, limitações (viés de quem comenta, vídeos institucionais, pouca Heetch; comparação exploratória), e passos para repetir a recolha.

## 8. Execução do notebook (verificação)

- Notebook executado de cima a baixo com a flag a **False**: `python -m nbconvert --to notebook --execute notebooks/TP02_HenriqueMendes_20221014.ipynb --output-dir _tmp --output TP02_HenriqueMendes_20221014.ex4.ipynb --ExecutePreprocessor.timeout=300` (concluiu; saída em `_tmp/`).
- A flag no notebook fonte (`notebooks/TP02_HenriqueMendes_20221014.ipynb`) foi confirmada como `EXECUTAR_RECOLHA_COMENTARIOS = False` no final.

## 9. Ficheiros criados ou alterados

- **Alterado:** `notebooks/TP02_HenriqueMendes_20221014.ipynb` (substituída a secção Ex. 4 por: intro, parâmetros com `EXECUTAR_RECOLHA_COMENTARIOS=False`, registo de vídeos selecionados, célula de recolha API, célula de estatísticas locais, documentação/limitações/repetição).
- **Criado:** `data/raw/youtube_videos_selecionados.csv` (metadados dos 16 vídeos, lidos localmente).
- **Criado (execução de verificação, fora de data/raw):** `_tmp/TP02_HenriqueMendes_20221014.ex4.ipynb` (cópia executada com flag False).
- **Não criado (aguarda recolha real com chave+flag True):** `data/raw/youtube_comments_raw.jsonl`, `data/raw/youtube_comments_collect_summary.json`, `data/exports/youtube_volume_por_dia_mes.png`, `data/exports/youtube_volume_por_mes.csv`, `data/exports/youtube_volume_por_dia.csv`, `data/exports/youtube_termos_por_video.csv`.

## 10. Como executar a recolha real (quando a chave estiver disponível)

1. Criar `.env` local (não versionado) na raiz com `YOUTUBE_API_KEY=<sua_chave>` (não partilhar/não commitar).
2. No notebook, pôr `EXECUTAR_RECOLHA_COMENTARIOS=True` na célula de parâmetros do Ex. 4.
3. Executar as células do Ex. 4 (ou correr o notebook de cima a baixo). O `COMMENT_SALT` será criado automaticamente no `.env` se faltar (sem ser impresso).
4. Validar `data/raw/youtube_comments_raw.jsonl` e `data/raw/youtube_comments_collect_summary.json` e as exportações em `data/exports/`.
5. **Voltar a pôr `EXECUTAR_RECOLHA_COMENTARIOS=False`**. (A chave nunca deve ser escrita em CSV/JSONL/notebook/commit.)

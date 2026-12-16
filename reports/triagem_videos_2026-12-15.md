# Triagem de vídeos YouTube — Yango e Heetch (Luanda)

**Data:** 2026-12-15  
**Âmbito:** Yango e Heetch em Luanda (comparação **exploratória**).  
**Fonte (leitura local):** `data/raw/video_candidatos.csv`  
**Saída gerada:** `data/raw/video_triagem.csv`  
**Nota:** Sem chamadas de rede/API; nenhuma recolha de comentários foi executada.

## 1. Alterações ao protocolo (Ex. 2) — Parte A

**Ficheiros alterados (apenas estes):**
- `notebooks/TP02_HenriqueMendes_20221014.ipynb` (atualização de texto, sem execução/recolha)
- `README.md` (1 frase adicionada)
- `data/raw/video_triagem.csv` (criado na Parte B)

**Células alteradas no notebook (`TP02_HenriqueMendes_20221014.ipynb`):**
- **Célula 11** (markdown) — “Decisão de âmbito (15/12/2026)”: acrescentado parágrafo sobre a menor presença digital/cobertura mediática da Heetch, poucos candidatos de vídeo/comentários e carácter **exploratório** da comparação (sem generalização).
- **Célula 10** (markdown) — “Riscos e limitações (protocolo)”: acrescentado ponto (5) indicando que o desequilíbrio Yango vs. Heetch é esperado, será **medido** (n.º de registos por app e por fonte) e **reportado no Ex. 8 e no Ex. 9**, e que as conclusões sobre a Heetch serão apresentadas com cautela.
- **Célula 9** (markdown) — “2.4 Meta realista de recolha”: distribuição alvo ajustada para refletir a realidade — o grosso dos registos vem da Yango; para a Heetch, a meta é **“o máximo disponível” (sem número mínimo fixo)**, incluindo todos os candidatos relevantes encontrados, desde que se mantenha o total de **≥ 1 000 registos** e **≥ 3 fontes**.
- **README.md** (secção “3. Âmbito”): acrescentada frase sobre a natureza exploratória da comparação.

*Nenhuma outra célula/ficheiro foi alterado. Nenhum dado bruto existente foi reescrito (apenas foi criado `data/raw/video_triagem.csv`).*

## 2. Critérios de triagem (Parte B)

- **Filtro:** `dentro_ambito = verdadeiro` **E** `num_comentarios >= 10` **E** `app_sugerida` em (`Yango`, `Heetch`, `ambas`, `geral`).
- **Colunas calculadas (apenas a partir de `titulo` e `descricao`):**
  - `menciona_luanda_ou_angola` (contém “luanda”, “angola”, “angolano/a”)
  - `menciona_yango_ou_heetch` (contém “yango” ou “heetch”)
  - `parece_musica` (contém “áudio oficial”, “visualizer”, “feat.”, “letra”, “clipe”, “official audio/video”, “lyric”)
- **Ordenação/seleção apresentada:** primeiro **todas** as linhas `Heetch`/`ambas` (por comentários desc.), depois **todas** as `Yango` (desc.), depois as **25 melhores** `geral` com `menciona_luanda_ou_angola = verdadeiro` e `parece_musica = falso` (desc.).
- **Linhas no output:** 52 (4 Heetch/ambas + 25 Yango + 23 geral qualificados).

## 3. Tabela 1 — Heetch / ambas (todas, por nº comentários desc.)

| video_id | titulo | canal | data_publicacao | duracao_segundos | num_comentarios | app_sugerida | menciona_luanda_ou_angola | menciona_yango_ou_heetch | parece_musica |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SXRjjaqIKoA | 545 - HEETCH (Slatty, Kelvin Lopes & Mano Aras) VISUALIZER | BLUE NATION ENTERTAINMENT | 2025-08-18 | 141 | 110 | Heetch | falso | verdadeiro | verdadeiro |
| yHKPMRcokPg | HEETCH Angola \| As melhores empresas de Angola c/ Tamara Gonçalves | Clube da Micha | 2022-08-22 | 1214 | 33 | ambas | verdadeiro | verdadeiro | falso |
| YSLJX9R8c1Q | Emprego para Motoristas Heetch, Part Time, Ligeiro e Pesados | Juliana Vagaa | 2024-10-29 | 656 | 24 | Heetch | falso | verdadeiro | falso |
| YG_cy84ZTbw | Álvaro de Veciana - A história da Heetch em Angola \| Clube da Micha | Clube da Micha | 2022-07-20 | 2172 | 20 | Heetch | verdadeiro | verdadeiro | falso |

## 4. Tabela 2 — Yango (todas, por nº comentários desc.)

| video_id | titulo | canal | data_publicacao | duracao_segundos | num_comentarios | app_sugerida | menciona_luanda_ou_angola | menciona_yango_ou_heetch | parece_musica |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eYwPbRqyhhw | Ele factura 10 milhões de dólares por mês \| Dinheiro Limpo Podcast ep.48 | Dinheiro Limpo | 2025-06-19 | 4268 | 212 | Yango | falso | falso | falso |
| tilpFBWeIBA | GANHE 1 MILHÃO DE KWANZAS POR MÊS A PARTIR DE HOJE | Dinheiro Limpo | 2022-06-14 | 557 | 198 | Yango | falso | falso | falso |
| p1N7SHNA-to | How I Failed at the Taxi Business in Zambia, Ulendo/Yango Saga and How to Start your Taxi… | Born the Builder | 2024-05-24 | 2512 | 96 | Yango | falso | verdadeiro | falso |
| tkvrdYon_6M | WHAT IS YANGO PRO | Yango Pro \| Africa | 2022-06-15 | 63 | 84 | Yango | falso | verdadeiro | falso |
| a0pxJl-CiLE | VIREI MOTORISTA DA YANGO POR 2 DIAS \| ALCY VLOG 10 | ALCY | 2023-12-22 | 1241 | 73 | Yango | falso | verdadeiro | falso |
| qIE5audyiJo | TSHISEKEDI DANS LA LISTE NOIR DES AMERICAINS,VERITE YANGO OYO | Chronique du Net TV | 2026-01-07 | 845 | 58 | Yango | falso | verdadeiro | falso |
| hPr3DzahkU4 | Je N'ai Jamais Couché Avec FALLY , CYNDI Doit Porte Plainte Contre MA NIKE Pour Protégé S… | ELENGI YA CONGO STUDIO | 2023-01-25 | 1912 | 57 | Yango | falso | falso | falso |
| Xj8zYkIKjiM | Assassinato de motorista Yango causa revolta em Angola | Joaquim Kanumbua | 2025-09-30 | 789 | 52 | Yango | verdadeiro | verdadeiro | falso |
| Qe9GDI4CwpY | UM DIA FAZENDO YANGO ( #uber ) EM #maputo \| #vlogs 😅🇲🇿 #01 | Muisse Outdoor🇲🇿 | 2025-08-25 | 402 | 44 | Yango | falso | verdadeiro | falso |
| aoDwtD_ewvg | INGLÊS, YANGO e MULTINACIONAIS - A Jornada de IVAN MUGIMBO -Angopolyglot Podcast | Angopolyglot - Línguas Conectam Pessoas | 2025-09-25 | 2582 | 43 | Yango | falso | verdadeiro | falso |
| 29rI_gJP9Uc | Como tratar dos pedidos \| Tutorial \| Yango Pro | Yango Pro \| Africa - Português | 2022-12-26 | 64 | 42 | Yango | falso | verdadeiro | falso |
| rA6mMTm6jrc | YANGO VS TÁXI NORMAL \| OS CALABOCA | Epandytv | 2026-08-22 | 768 | 40 | Yango | falso | verdadeiro | falso |
| L1IEOQ-VIu4 | Motorista da Yango é encontrado morto na lixeira do Benfica, em Luanda | Henrique Stress | 2025-09-30 | 697 | 38 | Yango | verdadeiro | verdadeiro | falso |
| YeBvkXXwaIQ | MOTORISTA DE YANGO MORTO NA MATOLA | STV Notícias | 2025-10-17 | 410 | 37 | Yango | falso | verdadeiro | falso |
| s8F-De3EX0Q | Como usar o Aplicativo condutor da Yango Pro \| Tutorial completo | Yango Pro \| Africa - Português | 2022-12-20 | 444 | 33 | Yango | falso | verdadeiro | falso |
| wtG8KFUrVNE | How to Use YANGO App! (Complete Guide) | 360 TECH-CASH | 2023-03-09 | 357 | 30 | Yango | falso | verdadeiro | falso |
| VR4LZzRfNdM | How to Order a Ride On YANGO | 360 TECH-CASH | 2023-03-16 | 374 | 20 | Yango | falso | verdadeiro | falso |
| 4L52oRZ2Agc | ESCÂNDALO NA Yango: Motoristas acusados de alterar preços no destino! | Henrique Stress | 2026-04-19 | 842 | 19 | Yango | falso | verdadeiro | falso |
| H7FC_bpEhxA | Yango: Um Serviço De Táxi Que Aos Poucos Vai Somando Problemas Com Cobranças Injusta | Beleza Em Pessoa | 2023-11-13 | 456 | 17 | Yango | falso | verdadeiro | falso |
| tFbNLHlnNP4 | Primeiros passos no Yango Pro \| Tutorial \| Yango Pro | Yango Pro \| Africa - Português | 2022-12-26 | 67 | 16 | Yango | falso | verdadeiro | falso |
| W-EJfv2IH3Q | "GREVE DE OPERADORES DE YANGO" _ MOTORISTASANUNCIAM PARALISAÇÃO DE ACTIVIDADES PARA O DIA… | MBC TV MOZAMBIQUE | 2026-06-20 | 120 | 13 | Yango | falso | verdadeiro | falso |
| 1oJUBCwP18A | MAKAMBU EZO PESABA ZOZO KANDA YANGO AFFAIRE YA FIANCIALLE NA NGAI BOKO NDUNDA YANGO | Chez Mokonzi Officiel | 2022-04-10 | 746 | 13 | Yango | falso | verdadeiro | falso |
| -u7igigoE_s | Como registrarse en la app de Yango PRO \| Tutorial YevoGo | YevoGo | 2025-01-23 | 73 | 11 | Yango | falso | verdadeiro | falso |
| VXjowWh6xzc | ✅Como PEDIR Un Taxi En YANGO (Tutorial Para Principiantes)🔴 | ZAKA TUTOS | 2025-08-30 | 71 | 11 | Yango | falso | verdadeiro | falso |
| _V7htWahcys | Criadores do aplicativo Yango | Conversas saudaveis Moz | 2025-07-29 | 211 | 10 | Yango | falso | verdadeiro | falso |

## 5. Tabela 3 — Geral (top 25 qualificados: menciona Luanda/Angola = verdadeiro e parece_musica = falso)

| video_id | titulo | canal | data_publicacao | duracao_segundos | num_comentarios | app_sugerida | menciona_luanda_ou_angola | menciona_yango_ou_heetch | parece_musica |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ud3DZRamyu4 | Balanço oficial: tumultos em Angola causaram 22 mortos e 197 feridos em dois dias | Euronews em Português | 2025-07-30 | 74 | 175 | geral | verdadeiro | falso | falso |
| ul6JmdrzxDE | Música Que o Governo de Angola NÃO Quer Que Ouças! - Realidade IA🔥 | AfroVibe Studio | 2025-12-02 | 248 | 164 | geral | verdadeiro | falso | falso |
| VZw1xZHcrHg | ELE GANHA 20 MIL KWANZAS DIARIAMENTE FAZENDO TÁXI COM UM CARRO VELHO EM LUANDA | Vlogs do Primata | 2022-05-31 | 1399 | 135 | geral | verdadeiro | falso | falso |
| hCHcNUzYC9k | calado show aconselha jovens que pretendem emigrar para Portugal#caladoshwo #angola #port… | Notícia da Nguimbe | 2023-08-15 | 60 | 132 | geral | verdadeiro | falso | falso |
| Vo2wYD9Wkh4 | Íntegra do discurso do presidente de Angola, João Lourenço na 81.ª sessão Assembleia Gera… | ONU News | 2026-09-22 | 1539 | 106 | geral | verdadeiro | falso | falso |
| FXpHTTBIK0c | Départ De KOFFI OLOMIDE En ANGOLA Chez LAURANT SOCOCO à Démarré WENGE Et BLACHARD MOSAKA … | ELENGI YA CONGO STUDIO | 2022-06-30 | 1419 | 77 | geral | verdadeiro | falso | falso |
| jT4rLngA3VA | Eyindi Bana Y'ANGOLA Ba MPWATI Vérité Sur MPIAKA Ya FALLY Ayokaka Ba FANS Na Yé Té | ELENGI YA CONGO STUDIO | 2023-01-24 | 2182 | 74 | geral | verdadeiro | falso | falso |
| gYq06daFWTQ | ANGOLA: KOFFI OLOMIDE Très Fâché En Plein Conférence Contre Les Combattants Ba LAURANT SO… | ELENGI YA CONGO STUDIO | 2022-07-07 | 1924 | 59 | geral | verdadeiro | falso | falso |
| 3rDRlYS4Jy0 | Angola Protests: At Least 22 Killed, Nearly 200 Injured in Violent Clashes \| Firstpost Af… | Firstpost | 2025-07-31 | 693 | 54 | geral | verdadeiro | falso | falso |
| RnngMRbyuAM | Quanto Se Ganha com Taxi de Aplicativo em Angola? Dumilde Girou Luanda e Faturou Nessas P… | eMaLENGUE | 2023-02-13 | 4038 | 39 | geral | verdadeiro | falso | falso |
| wnsfUFWWiWw | 💸 QUANTO GANHA UM TAXISTA EM ANGOLA? FIZ O TESTE POR 1 DIA (LUANDA 🇦🇴) | Familia Silvestre vlogs | 2026-05-05 | 566 | 36 | geral | verdadeiro | falso | falso |
| eZcL2CGNetc | ANGOLA GANHOU MEU CORAÇÃO! Meu Primeiro Vlog em Luanda | Rafael em Minas | 2026-10-16 | 1357 | 34 | geral | verdadeiro | falso | falso |
| SRlEesmtJzI | INSPECTOR-CHEFE EXPLICA “AS CATEGORIAS DA CARTA DE CONDUÇÃO ANGOLANA NA” TPA | Celso António | 2022-05-23 | 891 | 29 | geral | verdadeiro | falso | falso |
| MDIg8xgf0ic | 5 Aplicativos para ganhar dinheiro em ANGOLA | Faustino Goioma - Educador Digital | 2025-05-01 | 391 | 27 | geral | verdadeiro | falso | falso |
| SIIiiGHp1H0 | RDC : ANGOLA, CENCO ET ECC CONTRE TSHISEKEDI ET SON POUVOIR | Chronique du Net TV | 2026-06-08 | 923 | 27 | geral | verdadeiro | falso | falso |
| rnC5RoOAuGU | ANGOLA Ca Tire Papa MOELLON Aleki HERITIER La Vérité Triomphe L'Homme Du Moment NINI EBOY… | ELENGI YA CONGO STUDIO | 2023-01-04 | 3020 | 27 | geral | verdadeiro | falso | falso |
| fvLkH-EyHuA | NEGÓCIOS QUE MAIS DÃO CERTO EM ANGOLA \| Reação | LIGA O CÉREBRO | 2025-06-01 | 939 | 26 | geral | verdadeiro | falso | falso |
| CR4lM2GsBZ4 | Serviços de moto-táxi em Angola \| Mototaxista | Miguel Diniz | 2022-06-29 | 503 | 20 | geral | verdadeiro | falso | falso |
| x2P9GbzkEpk | DIRECT PR TSHISEKEDI ET PRJOÃO LOURENÇO: CONFÉRENCE SUR L’ACCORD DE LOBITO ENTRE LA RDC E… | Congo Buzz TV | 2026-08-26 | 3433 | 19 | geral | verdadeiro | falso | falso |
| 4eUiLsGWLNE | Por que o GOVERNO está VENDER o Standard Bank Angola ? ( vale apenas comprar) | Joaquim Kanumbua | 2026-09-07 | 820 | 18 | geral | verdadeiro | falso | falso |
| SEyymU5Qve8 | Acidente no Centro de Luanda Assusta Luandinos e GPL | BEM HAJA - Construindo Gigantes | 2023-08-21 | 219 | 16 | geral | verdadeiro | falso | falso |
| P0TxbRM9kEo | MOTO TÁXI E ANGOLA | Nilton da Costa | 2023-11-17 | 191 | 11 | geral | verdadeiro | falso | falso |
| -E3EuLRQAmQ | GREVE NA ANGOLA TELECOM: TRABALHADORES EXIGEM EXONERAÇÃO DO CONSELHO DE ADMINISTRAÇÃO | Portal A Denúncia | 2022-06-29 | 997 | 11 | geral | verdadeiro | falso | falso |

## 6. Resumo (contagens)

- **Heetch/ambas** com `menciona_luanda_ou_angola = verdadeiro` e `parece_musica = falso`: **2 vídeos**; **soma de comentários = 53** (IDs: `yHKPMRcokPg`, `YG_cy84ZTbw`).
- **Yango** com `menciona_luanda_ou_angola = verdadeiro` e `parece_musica = falso`: **2 vídeos**; **soma de comentários = 90** (IDs: `Xj8zYkIKjiM`, `L1IEOQ-VIu4`).

## 7. Confirmação

- **Sem chamadas de rede/API.** Não foram feitas recolhas nem pedidos ao YouTube/web; todo o trabalho foi feito por leitura/edição local de ficheiros e gravação local de `data/raw/video_triagem.csv`.

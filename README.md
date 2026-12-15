# TP02 - Mineração de Dados Multimodal (ISPTEC)

Tema: percepção pública das apps de mobilidade (Yango, Bolt, Tupuca) em Luanda.
Período de recolha (protocolo): 1 de abril de 2022 a 15 de dezembro de 2026 (assunção, ajustável).

## Como reproduzir
1. conda create -n tp02-dm python=3.11 -y && conda activate tp02-dm
2. python -m pip install -r requirements.txt
3. Copiar .env.example para .env e colocar a chave da YouTube Data API v3
4. jupyter lab e executar o notebook em 
otebooks/ de cima para baixo

## Estrutura
- data/raw: dados brutos, tal como recolhidos (não alterar)
- data/processed: dados limpos e dataset integrado
- data/exports: resultados finais (tabelas, gráficos, previsões)
- 
otebooks: notebook principal
- eports: relatório técnico em PDF
- src: funções reutilizáveis

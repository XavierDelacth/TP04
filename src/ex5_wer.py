"""Ex. 5 - Analise WER (com e sem unificacao de variantes de "kwanza(s)").

Este modulo reutiliza as funcoes de normalizacao/transcricao de ex5_audio
(mesmo pacote src/) e produz:

- data/processed/analise_wer_resumo.json (metricas com e sem unificacao,
  WER por paragrafo, top swaps, palavras mais erradas, categorias,
  tabela de numeros, trocas da marca Heetch e trocas dos toponimos)
- data/processed/alignamento_wer.tsv (alinhamento com a versao unificada)
- data/processed/analise_ex5_tabelas.md (tabelas em markdown)

Unificacao: "quanzas", "quanza", "kwanza", "kwanzas" sao tratadas como a
mesma palavra (canonical: "kwanzas").
"""
import re
import csv
import json
import difflib
from pathlib import Path
from collections import Counter

import jiwer

RAIZ = Path(__file__).resolve().parent.parent

import importlib.util
spec = importlib.util.spec_from_file_location('ex5_audio', str(RAIZ / 'src' / 'ex5_audio.py'))
ex5_audio = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ex5_audio)

TXT_TRANS = ex5_audio.PROCESSED / 'transcricao_audio_proprio.txt'
CSV_TRANS = ex5_audio.PROCESSED / 'transcricao_audio_proprio.csv'
RESUMO_WER = ex5_audio.RESUMO_WER
ALINHAMENTO_WER = ex5_audio.ALINHAMENTO_WER
TABELAS_MD = ex5_audio.PROCESSED / 'analise_ex5_tabelas.md'

VARIANTES_KWANZA = {'quanza', 'quanzas', 'kwanza', 'kwanzas'}
CANON_KWANZA = 'kwanzas'

# Números por extenso encontrados na referência
PATTERNS_REF = [
    ['dois'],
    ['cinco'],
    ['quatro', 'v\u00edrgula', 'quarenta', 'e', 'sete'],
    ['onze', 'por', 'cento'],
    ['vinte', 'e', 'cinco', 'por', 'cento'],
    ['mil', 'e', 'seis'],
    ['seiscentos', 'e', 'setenta', 'e', 'seis'],
    ['trezentos', 'e', 'trinta'],
    ['seiscentos', 'e', 'noventa', 'e', 'dois'],
    ['setenta', 'e', 'sete'],
    ['duzentos', 'e', 'trinta', 'e', 'sete'],
    ['sessenta', 'e', 'cinco'],
    ['quarenta', 'e', 'cinco'],
    ['vinte', 'e', 'nove'],
    ['dois', 'v\u00edrgula', 'oitenta', 'e', 'oito'],
    ['quinze'],
    ['treze'],
    ['um', 'v\u00edrgula', 'quarenta', 'e', 'nove'],
    ['tr\u00eas'],
    ['zero', 'v\u00edrgula', 'trinta'],
    ['cinquenta', 'e', 'tr\u00eas'],
    ['cento', 'e', 'oitenta'],
    ['dezassete', 'v\u00edrgula', 'oitenta', 'e', 'nove'],
    ['quinhentos', 'e', 'sessenta'],
    ['cem', 'mil'],
]

VALORES_REF = {
    'dois': 2,
    'cinco': 5,
    'quatro v\u00edrgula quarenta e sete': 447.0,
    'onze por cento': 11.0,
    'vinte e cinco por cento': 25.0,
    'mil e seis': 1006.0,
    'seiscentos e setenta e seis': 666,
    'trezentos e trinta': 330,
    'seiscentos e noventa e dois': 672,
    'setenta e sete': 77,
    'duzentos e trinta e sete': 237,
    'sessenta e cinco': 65,
    'quarenta e cinco': 45,
    'vinte e nove': 29,
    'dois v\u00edrgula oitenta e oito': 2.88,
    'quinze': 15,
    'treze': 13,
    'um v\u00edrgula quarenta e nove': 149.0,
    'tr\u00e3s': 3,
    'zero v\u00edrgula trinta': 30.0,
    'cinquenta e tr\u00e3s': 53,
    'cento e oitenta': 180,
    'dezassete v\u00edrgula oitenta e nove': 17.89,
    'quinhentos e sessenta': 560,
    'cem mil': 100000.0,
}

TOPONIMOS = {'talatona', 'viana', 'cazenga', 'benfica', 'kilamba', 'maianga', 'luanda', 'angola'}
MARCAS = {'yango', 'heetch', 'youtube'}
VALORES_TERMINOS = {'kwanzas', 'pre\u00e7o', 'tarifa', 'quil\u00f3metros'}
TERMOS_LOCAIS = {'candongueiro', 't\u00e1xi', 'normal'}


def normalizar_completo(texto: str, unificar: bool) -> str:
    t = ex5_audio.normalizar(texto)
    if unificar:
        t = ' '.join(CANON_KWANZA if w in VARIANTES_KWANZA else w for w in t.split())
    return t


def carregar_word_time() -> dict:
    wt = {}
    with CSV_TRANS.open(encoding='utf-8') as f:
        for r in csv.DictReader(f):
            st = float(r['start_sec'])
            en = float(r['end_sec'])
            for w in r['text'].split():
                k = w.lower()
                if k not in wt:
                    wt[k] = (st, en)
                s = w.strip('.,;:')
                if s and s not in wt:
                    wt[s] = (st, en)
    return wt


def alinhar(ref_words: list, hyp_words: list):
    sm = difflib.SequenceMatcher(None, ref_words, hyp_words, autojunk=False)
    matched_ref = [False] * len(ref_words)
    subs = []
    dels = []
    inss = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for i in range(i1, i2):
                matched_ref[i] = True
        elif tag == 'replace':
            n = max(i2 - i1, j2 - j1)
            for k in range(n):
                rw = ref_words[i1 + k] if i1 + k < i2 else None
                hw = hyp_words[j1 + k] if j1 + k < j2 else None
                if rw is not None and hw is not None:
                    subs.append((rw, hw))
                elif rw is not None:
                    dels.append((rw, None))
                else:
                    inss.append((None, hw))
        elif tag == 'delete':
            for w in ref_words[i1:i2]:
                dels.append((w, None))
        elif tag == 'insert':
            for w in hyp_words[j1:j2]:
                inss.append((None, w))
    return matched_ref, subs, dels, inss


def metricas(ref_norm: str, hyp_norm: str) -> dict:
    return {
        'wer': jiwer.wer(ref_norm, hyp_norm),
        'mer': jiwer.mer(ref_norm, hyp_norm),
        'wil': jiwer.wil(ref_norm, hyp_norm),
        'cer': jiwer.cer(ref_norm, hyp_norm),
    }


def per_para_wer(ref_raw: str, hyp_words: list, unificar: bool) -> list:
    ref_paras = [p.strip() for p in ref_raw.split('\n\n') if p.strip()]
    ref_paras_norm = [normalizar_completo(p, unificar) for p in ref_paras]
    ref_counts = [len(p.split()) for p in ref_paras_norm]
    chunks = []
    start = 0
    for c in ref_counts:
        chunks.append(' '.join(hyp_words[start:start + c]))
        start += c
    out = []
    for i in range(len(ref_paras_norm)):
        if ref_counts[i] > 0:
            out.append(jiwer.wer(ref_paras_norm[i], chunks[i]))
        else:
            out.append(None)
    return out


def extrair_numeros_ref(ref_words: list) -> list:
    nums = []
    i = 0
    n = len(ref_words)
    while i < n:
        for p in sorted(PATTERNS_REF, key=len, reverse=True):
            L = len(p)
            if ref_words[i:i + L] == p:
                key = ' '.join(p)
                if key not in VALORES_REF:
                    raise ValueError('Padrão de número desconhecido: %s' % key)
                nums.append({'tokens': p, 'valor': VALORES_REF[key]})
                i += L
                break
        else:
            i += 1
    return nums


def extrair_numeros_hyp(hyp_raw: str) -> list:
    toks = re.findall(r'\d+(?:[.,]\d+)?%?', hyp_raw)
    out = []
    for t in toks:
        s = t.rstrip('%')
        if '.' in s or ',' in s:
            v = float(s.replace(',', '.'))
        else:
            v = int(s)
        out.append({'token': t, 'valor': v})
    return out


def fmt_tempo(t):
    if t is None:
        return None
    return '%.2f-%.2f' % (t[0], t[1])


def tabela_numeros(ref_words: list, hyp_raw: str, word_time: dict) -> list:
    """Tabela de números: cada número da referência (por extenso) é alinhado
    com o número da hipótese (dígitos ou palavras) no mesmo ponto; o "mesmo"
    sinaliza se os valores coincidem."""
    refs = extrair_numeros_ref(ref_words)
    hyps = extrair_numeros_hyp(hyp_raw)
    rows = []
    n = max(len(refs), len(hyps))
    for i in range(n):
        if i < len(refs):
            r = refs[i]
            ref_str = ' '.join(r['tokens'])
            valor_ref = r['valor']
        else:
            ref_str = None
            valor_ref = None
        if i < len(hyps):
            h = hyps[i]
            hip_str = h['token']
            valor_hyp = h['valor']
            t = word_time.get(h['token'])
        else:
            hip_str = None
            valor_hyp = None
            t = None
        mesmo = (valor_ref is not None and valor_hyp is not None
                 and abs(valor_ref - valor_hyp) < 1e-9)
        rows.append({
            'ref': ref_str,
            'hip': hip_str,
            'valor_ref': valor_ref,
            'valor_hyp': valor_hyp,
            'tempo_hyp': t,
            'mesmo': mesmo,
        })
    return rows


def trocas_termo(termo: str, subs: list, dels: list) -> list:
    out = []
    seen = set()
    for (rw, hw) in subs:
        if rw == termo and (rw, hw) not in seen:
            seen.add((rw, hw))
            out.append({'ref': rw, 'hyp': hw})
    for (rw, hw) in dels:
        if rw == termo and (rw, None) not in seen:
            seen.add((rw, None))
            out.append({'ref': rw, 'hyp': None})
    return out


def analisar(unificar: bool) -> dict:
    ref_raw = ex5_audio.extrair_referencia()
    hyp_raw = TXT_TRANS.read_text(encoding='utf-8').strip()
    ref_norm = normalizar_completo(ref_raw, unificar)
    hyp_norm = normalizar_completo(hyp_raw, unificar)
    ref_words = ref_norm.split()
    hyp_words = hyp_norm.split()

    matched_ref, subs, dels, inss = alinhar(ref_words, hyp_words)
    word_time = carregar_word_time()

    m = metricas(ref_norm, hyp_norm)
    pv = per_para_wer(ref_raw, hyp_words, unificar)

    swap_counter = Counter(subs)
    top_swaps = swap_counter.most_common(20)

    err_counter = Counter()
    for (rw, hw) in dels:
        err_counter[rw] += 1
    for (rw, hw) in inss:
        err_counter[hw] += 1
    for (rw, hw) in subs:
        err_counter[rw] += 1
        err_counter[hw] += 1
    worst_words = err_counter.most_common(15)

    categorias = {
        'topónimos': TOPONIMOS,
        'marcas': MARCAS,
        'valores em kwanzas': VALORES_TERMINOS,
        'termos locais': TERMOS_LOCAIS,
    }
    cat_stats = {}
    cat_exemplos = {}
    for nome, s in categorias.items():
        n_ref = sum(1 for w in ref_words if w in s)
        n_err = sum(1 for i, w in enumerate(ref_words) if w in s and not matched_ref[i])
        taxa = (100.0 * n_err / n_ref) if n_ref > 0 else 0.0
        exs = []
        for (rw, hw) in subs:
            if rw in s and (rw, hw) not in exs:
                exs.append([rw, hw])
        for (rw, hw) in dels:
            if rw in s and [rw, None] not in exs:
                exs.append([rw, None])
        cat_stats[nome] = {'n_ref': n_ref, 'n_err': n_err, 'taxa': round(taxa, 2)}
        cat_exemplos[nome] = exs[:3]

    numeros = tabela_numeros(ref_words, hyp_raw, word_time)

    trocas_heetch = []
    seen = set()
    for (rw, hw) in subs:
        if rw == 'heetch' and (rw, hw) not in seen:
            seen.add((rw, hw))
            t = word_time.get(hw)
            trocas_heetch.append({'ref': rw, 'hip': hw, 'tempo_hyp': t})
    for (rw, hw) in dels:
        if rw == 'heetch' and (rw, None) not in seen:
            seen.add((rw, None))
            trocas_heetch.append({'ref': rw, 'hip': None, 'tempo_hyp': None})
    trocas_toponimos = []
    for termo in sorted(TOPONIMOS):
        for item in trocas_termo(termo, subs, dels):
            t = word_time.get(item['hyp']) if item['hyp'] is not None else None
            trocas_toponimos.append({'termo': item['ref'], 'hyp': item['hyp'], 'tempo_hyp': t})

    return {
        'unificar': unificar,
        'metricas': m,
        'per_para_wer': pv,
        'n_substituicoes': len(subs),
        'n_eliminacoes': len(dels),
        'n_insercoes': len(inss),
        'top_swaps': [{'ref': rw, 'hyp': hw, 'freq': f} for (rw, hw), f in top_swaps],
        'worst_words': [{'palavra': w, 'n': n} for (w, n) in worst_words],
        'categorias': cat_stats,
        'exemplos_categorias': cat_exemplos,
        'numeros': numeros,
        'trocas_heetch': trocas_heetch,
        'trocas_toponimos': trocas_toponimos,
        '_word_time': word_time,
        '_subs': subs,
        '_dels': dels,
        '_inss': inss,
    }


def gravar_alinhamento(unif: dict) -> None:
    rows = []
    for (rw, hw) in unif['_subs']:
        t = unif['_word_time'].get(hw)
        rows.append(('substituicao', rw, hw, (round(t[0], 2), round(t[1], 2)) if t else None))
    for (rw, hw) in unif['_dels']:
        rows.append(('eliminacao', rw, None, None))
    for (rw, hw) in unif['_inss']:
        t = unif['_word_time'].get(hw)
        rows.append(('insercao', None, hw, (round(t[0], 2), round(t[1], 2)) if t else None))
    with ALINHAMENTO_WER.open('w', encoding='utf-8', newline='') as f:
        f.write('tipo\tref\thyp\ttempo_hyp\n')
        for r in rows:
            f.write('%s\t%s\t%s\t%s\n' % (
                r[0],
                r[1] if r[1] is not None else '',
                r[2] if r[2] is not None else '',
                r[3] if r[3] is not None else '',
            ))


def render_tabela_numeros(rows: list) -> str:
    lines = ['| # | Número da referência (por extenso) | O que a hipótese escreveu | Valor ref | Valor hip | Tempo (start–end) | Igual? |']
    lines.append('|---|---|---|---|---|---|---|---|')
    for i, r in enumerate(rows, 1):
        ref = r['ref'] if r['ref'] is not None else '-'
        hip = r['hip'] if r['hip'] is not None else '-'
        t = fmt_tempo(r['tempo_hyp'])
        lines.append('| %d | %s | %s | %s | %s | %s | %s |' % (
            i, ref, hip,
            r['valor_ref'] if r['valor_ref'] is not None else '-',
            r['valor_hyp'] if r['valor_hyp'] is not None else '-',
            t if t is not None else '-',
            'sim' if r['mesmo'] else 'não',
        ))
    return '\n'.join(lines)


def render_tabela_termos(title: str, rows: list) -> str:
    lines = ['### %s' % title, '', '| # | Termo da referência | Hipótese | Tempo (start–end) |', '|---|---|---|---|']
    for i, r in enumerate(rows, 1):
        termo = r.get('ref', r.get('termo'))
        hip = r.get('hip', r.get('hyp'))
        t = fmt_tempo(r['tempo_hyp'])
        lines.append('| %d | %s | %s | %s |' % (
            i,
            termo if termo is not None else '-',
            hip if hip is not None else '-',
            t if t is not None else '-'))
    return '\n'.join(lines)


def render_tabela_categorias(cat_stats: dict, cat_stats_sem: dict) -> str:
    lines = ['| Categoria | n_ref (com) | n_err (com) | taxa% (com) | n_ref (sem) | n_err (sem) | taxa% (sem) | Δ n_err | Δ taxa% |',
             '|---|---|---|---|---|---|---|---|---|---|']
    for nome in cat_stats:
        c = cat_stats[nome]
        s = cat_stats_sem.get(nome, {'n_ref': 0, 'n_err': 0, 'taxa': 0.0})
        d_n_err = s['n_err'] - c['n_err']
        d_taxa = round(s['taxa'] - c['taxa'], 2)
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            nome,
            c['n_ref'], c['n_err'], ('%.2f' % c['taxa']),
            s['n_ref'], s['n_err'], ('%.2f' % s['taxa']),
            d_n_err,
            ('%.2f' % d_taxa),
        ))
    return '\n'.join(lines)


def render_md(unif: dict, base: dict = None) -> str:
    out = []
    out.append('# Tabelas da análise Ex. 5 (unificação de "kwanza(s)" aplicada)')
    out.append('')
    out.append('## Métricas (WER/MER/WIL/CER) com e sem unificação')
    out.append('')
    linhas = ['| métrica | com_unificacao | sem_unificacao | diferença |', '|---|---|---|---|']
    for k in ('wer', 'mer', 'wil', 'cer'):
        v_com = unif['metricas'][k]
        v_sem = base['metricas'][k] if base is not None else None
        d = None if (v_com is None or v_sem is None) else round(v_sem - v_com, 6)
        linhas.append('| %s | %s | %s | %s |' % (
            k, v_com, v_sem, ('%s' % d) if d is not None else '-'))
    out.append('\n'.join(linhas))
    out.append('')
    out.append('## Tabela por categoria (com e sem unificação)')
    out.append('')
    if base is not None:
        out.append(render_tabela_categorias(unif['categorias'], base['categorias']))
    out.append('')
    out.append('## Números: referência (por extenso) vs hipótese (dígitos ou palavras)')
    out.append('')
    out.append(render_tabela_numeros(unif['numeros']))
    out.append('')
    out.append(render_tabela_termos('Troca da marca Heetch (hipótese vs referência)', unif['trocas_heetch']))
    out.append('')
    out.append(render_tabela_termos('Troca dos topónimos (hipótese vs referência)', unif['trocas_toponimos']))
    return '\n'.join(out) + '\n'


def main():
    base = analisar(unificar=False)
    unif = analisar(unificar=True)
    resumo = {
        'unificacao_kwanzas': 'quanzas/quanza/kwanza/kwanzas -> kwanzas (aplicado: SIM)',
        'metricas': {
            'com_unificacao': unif['metricas'],
            'sem_unificacao': base['metricas'],
        },
        'per_para_wer': {
            'com_unificacao': unif['per_para_wer'],
            'sem_unificacao': base['per_para_wer'],
        },
        'n_substituicoes': unif['n_substituicoes'],
        'n_eliminacoes': unif['n_eliminacoes'],
        'n_insercoes': unif['n_insercoes'],
        'top_swaps': unif['top_swaps'],
        'worst_words': unif['worst_words'],
        'categorias': unif['categorias'],
        'categorias_sem_unificacao': base['categorias'],
        'exemplos_categorias': unif['exemplos_categorias'],
        'numeros': unif['numeros'],
        'trocas_heetch': unif['trocas_heetch'],
        'trocas_toponimos': unif['trocas_toponimos'],
    }
    RESUMO_WER.write_text(json.dumps(resumo, indent=2, ensure_ascii=False), encoding='utf-8')
    gravar_alinhamento(unif)
    TABELAS_MD.write_text(render_md(unif, base), encoding='utf-8')
    print('analise WER gravada em %s' % RESUMO_WER)
    print('tabelas gravadas em %s' % TABELAS_MD)


if __name__ == '__main__':
    main()

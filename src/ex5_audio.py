"""Ex. 5 — Áudio próprio (transcrição e WER) para o TP02.

Reprodutibilidade: lê o áudio em `data/raw/audio_proprio.aac`, converte para
`data/raw/audio_proprio_16k.wav` (mono, 16 kHz) se necessário, transcreve com
faster-whisper (modelo "small", CPU, int8, language="pt", vad_filter=True,
beam_size=5), verifica a transcrição com spaCy (pt_core_news_sm) e calcula o
WER/MER/WIL/CER contra a referência (`data/raw/audio_roteiro.md`, texto
inteiro, já que o ficheiro não tem secções).

Saídas em data/processed/:
- transcricao_audio_proprio.csv (segmento_id, start_sec, end_sec, text, avg_logprob, no_speech_prob)
- transcricao_audio_proprio.txt (texto corrido)
- transcricao_audio_proprio_meta.json (idioma, probabilidade, tempos, versões)
- anonimizacao_log.csv (contagens de PESSOA/TELEFONE/URL)
- analise_wer_resumo.json (exemplos de normalização, métricas, WER por parágrafo,
  top swaps, 15 palavras mais erradas, categorias)
- alignamento_wer.tsv (substituições, eliminações e inserções com tempos)
Saídas em data/raw/:
- amostra_revisao_manual.md (segmentos entre 00:00:30 e 00:01:40)
Atualiza:
- data/processed/proveniencia_av.json (entrada audio_proprio)
"""
from pathlib import Path
import re
import csv
import json
import time
import difflib
import subprocess
import itertools
from collections import Counter

import num2words
import jiwer
import faster_whisper
from faster_whisper import WhisperModel
import spacy

RAIZ = Path(__file__).resolve().parent.parent
RAW = RAIZ / 'data' / 'raw'
PROCESSED = RAIZ / 'data' / 'processed'

WAV = RAW / 'audio_proprio_16k.wav'
WAV_ORIG = RAW / 'audio_proprio.aac'
REF_MD = RAW / 'audio_roteiro.md'
TXT_TRANS = PROCESSED / 'transcricao_audio_proprio.txt'
CSV_TRANS = PROCESSED / 'transcricao_audio_proprio.csv'
META_TRANS = PROCESSED / 'transcricao_audio_proprio_meta.json'
LOG_ANON = PROCESSED / 'anonimizacao_log.csv'
RESUMO_WER = PROCESSED / 'analise_wer_resumo.json'
ALINHAMENTO_WER = PROCESSED / 'alignamento_wer.tsv'
AMOSTRA = RAW / 'amostra_revisao_manual.md'
PROVENIENCIA = PROCESSED / 'proveniencia_av.json'

# ---------------------------------------------------------------- normalização
NUM_RE = re.compile(r'\d+(?:[.,]\d+)?%?')


def num_para_palavras(token: str) -> str:
    s = token.strip()
    percentual = s.endswith('%')
    if percentual:
        s = s[:-1].strip()
    if ',' in s and '.' not in s:
        int_part, frac = s.split(',')
        int_val = int(int_part) if int_part else 0
        frac_val = int(frac) if frac else 0
    elif '.' in s:
        int_part, frac = s.split('.')
        int_val = int(int_part) if int_part else 0
        frac_val = int(frac) if frac else 0
    else:
        int_val = int(s) if s else 0
        frac_val = None
    if frac_val is not None:
        int_words = num2words.num2words(int_val, lang='pt')
        frac_words = num2words.num2words(frac_val, lang='pt')
        s = f"{int_words} vírgula {frac_words}"
    else:
        s = num2words.num2words(int_val, lang='pt')
    if percentual:
        s = s + ' por cento'
    return s


def normalizar(texto: str) -> str:
    def repl(m):
        return num_para_palavras(m.group(0))
    t = NUM_RE.sub(repl, texto)
    t = t.lower()
    t = re.sub(r'[^\w\s]', ' ', t, flags=re.UNICODE)
    t = re.sub(r'\s+', ' ', t).strip()
    return t


def extrair_referencia() -> str:
    return REF_MD.read_text(encoding='utf-8').strip()


# ---------------------------------------------------------------- transcrição
def converter_audio() -> None:
    if WAV.exists():
        return
    subprocess.run([
        'ffmpeg', '-y', '-i', str(WAV_ORIG),
        '-vn', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', str(WAV)
    ], check=True, capture_output=True)


def duracao_audio(caminho=WAV) -> float:
    import subprocess
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(caminho)], capture_output=True, text=True)
    return float(out.stdout.strip())


def transcrever() -> tuple[list[dict], dict]:
    converter_audio()
    audio_dur = duracao_audio(WAV_ORIG)
    aac_dur = audio_dur  # mesma duração (ffprobe no .aac)
    t0 = time.perf_counter()
    model = WhisperModel('small', device='cpu', compute_type='int8')
    segments, info = model.transcribe(str(WAV), language='pt', vad_filter=True, beam_size=5)
    segments = list(segments)  # consumir o gerador dentro do cronômetro
    elapsed = time.perf_counter() - t0
    rows = []
    clipado = 0
    apos_audio = 0
    for s in segments:
        if s.end > audio_dur:
            apos_audio += 1
        if s.start >= audio_dur:
            continue
        end = round(s.end, 2)
        if end > audio_dur:
            end = round(audio_dur, 2)
            clipado += 1
        rows.append({
            'segmento_id': s.id + 1,
            'start_sec': round(s.start, 2),
            'end_sec': end,
            'text': s.text,
            'avg_logprob': round(s.avg_logprob, 4),
            'no_speech_prob': round(s.no_speech_prob, 4),
        })
    return rows, {
        'source': 'audio_transcript',
        'is_leitura_roteiro': True,
        'arquivo_audio': str(WAV),
        'metodo': 'faster-whisper',
        'modelo': 'systran/faster-whisper-small',
        'parametros': {'device': 'cpu', 'compute_type': 'int8', 'language': 'pt', 'vad_filter': True, 'beam_size': 5},
        'idioma_detectado': info.language,
        'probabilidade_idioma': info.language_probability,
        'n_segmentos': len(rows),
        'duracao_total_segundos': round(max((r['end_sec'] for r in rows), default=0), 2),
        'soma_duracoes_segundos': round(sum(max(0.0, r['end_sec'] - r['start_sec']) for r in rows), 2),
        'fim_ultimo_segmento': round(max((r['end_sec'] for r in rows), default=0), 2),
        'duracao_audio_segundos': round(audio_dur, 2),
        'segmentos_limitados': clipado,
        'segmentos_fim_apos_audio': apos_audio,
        'duracao_aac_ffprobe_segundos': round(aac_dur, 2) if aac_dur is not None else None,
        'tempo_transcricao_segundos': round(elapsed, 2),
        'fator_tempo_real': round(elapsed / audio_dur, 3) if audio_dur else None,
        'versoes': {'faster_whisper': faster_whisper.__version__},
    }


def gravar_transcricao(rows: list[dict], meta: dict) -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    with CSV_TRANS.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['source', 'segmento_id', 'start_sec', 'end_sec', 'text', 'avg_logprob', 'no_speech_prob', 'is_leitura_roteiro'])
        w.writeheader()
        for r in rows:
            rr = dict(r)
            rr['source'] = 'audio_transcript'
            rr['is_leitura_roteiro'] = True
            w.writerow(rr)
    full_text = ' '.join(r['text'] for r in rows).strip()
    TXT_TRANS.write_text(full_text + '\n', encoding='utf-8')
    META_TRANS.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding='utf-8')


# ---------------------------------------------------------------- spaCy
def verificar_anotacao() -> list[dict]:
    import spacy
    text = TXT_TRANS.read_text(encoding='utf-8').strip()
    nlp = spacy.load('pt_core_news_sm')
    doc = nlp(text)
    persons = [ent.text for ent in doc.ents if ent.label_ == 'PERSON']
    import re as _re
    phones = _re.findall(r'\+?\d[\d\s().-]{7,}\d', text)
    urls = _re.findall(r'https?://\S+|www\.\S+', text)
    counts = {'PESSOA': len(persons), 'TELEFONE': len(phones), 'URL': len(urls)}
    with LOG_ANON.open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['tipo', 'n'])
        for k in ('PESSOA', 'TELEFONE', 'URL'):
            w.writerow([k, counts[k]])
    return counts


# ---------------------------------------------------------------- WER

def calcular_wer() -> dict:
    REF = extrair_referencia()
    HYP = TXT_TRANS.read_text(encoding='utf-8').strip()
    ref_norm = normalizar(REF)
    hyp_norm = normalizar(HYP)
    ref_words = ref_norm.split()
    hyp_words = hyp_norm.split()

    wer = jiwer.wer(ref_norm, hyp_norm)
    mer = jiwer.mer(ref_norm, hyp_norm)
    wil = jiwer.wil(ref_norm, hyp_norm)
    cer = jiwer.cer(ref_norm, hyp_norm)

    ref_paras = [p.strip() for p in REF.split('\n\n') if p.strip()]
    ref_paras_norm = [normalizar(p) for p in ref_paras]
    ref_counts = [len(p.split()) for p in ref_paras_norm]
    chunks = []
    start = 0
    for count in ref_counts:
        chunks.append(' '.join(hyp_words[start:start + count]))
        start += count
    per_para = []
    for i, count in enumerate(ref_counts):
        per_para.append(jiwer.wer(ref_paras_norm[i], chunks[i]) if count > 0 else None)

    # alinhamento
    sm = difflib.SequenceMatcher(None, ref_words, hyp_words, autojunk=False)
    ops = sm.get_opcodes()
    word_time = {}
    with CSV_TRANS.open(encoding='utf-8') as f:
        for r in csv.DictReader(f):
            st = float(r['start_sec'])
            en = float(r['end_sec'])
            for w in r['text'].split():
                if w not in word_time:
                    word_time[w] = (st, en)
    matched_ref = [False] * len(ref_words)
    subs = []
    dels = []
    inss = []
    for tag, i1, i2, j1, j2 in ops:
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

    # top swaps
    swap_counter = Counter((rw, hw) for (rw, hw) in subs)
    top_swaps = swap_counter.most_common(20)

    # palavras mais erradas
    err_counter = Counter()
    for (rw, hw) in dels:
        err_counter[rw] += 1
    for (rw, hw) in inss:
        err_counter[hw] += 1
    for (rw, hw) in subs:
        err_counter[rw] += 1
        err_counter[hw] += 1
    worst_words = err_counter.most_common(15)

    # categorias
    toponimos = {'talatona', 'viana', 'cazenga', 'benfica', 'kilamba', 'maianga', 'luanda', 'angola'}
    marcas = {'yango', 'heetch', 'youtube'}
    valores = {'kwanzas', 'preço', 'tarifa', 'quilómetros'}
    termos_locais = {'candongueiro', 'táxi', 'normal'}
    categorias = {'topónimos': toponimos, 'marcas': marcas, 'valores em kwanzas': valores, 'termos locais': termos_locais}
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

    # exemplos de normalização
    ex_tokens = []
    for t in (REF, HYP):
        for m in NUM_RE.finditer(t):
            tok = m.group(0)
            if tok not in ex_tokens:
                ex_tokens.append(tok)
    ex_tokens = ex_tokens[:10]
    exemplos = [{'antes': tok, 'depois': num_para_palavras(tok)} for tok in ex_tokens]

    return {
        'exemplos_normalizacao': exemplos,
        'metrics': {'wer': wer, 'mer': mer, 'wil': wil, 'cer': cer},
        'per_para_wer': per_para,
        'n_substituicoes': len(subs),
        'n_eliminacoes': len(dels),
        'n_insercoes': len(inss),
        'top_swaps': [{'ref': rw, 'hyp': hw, 'freq': f} for (rw, hw), f in top_swaps],
        'worst_words': [{'palavra': w, 'n': n} for (w, n) in worst_words],
        'categorias': cat_stats,
        'exemplos_categorias': cat_exemplos,
    }


def gravar_wer(resumo: dict) -> None:
    RESUMO_WER.write_text(json.dumps(resumo, indent=2, ensure_ascii=False), encoding='utf-8')


# ---------------------------------------------------------------- amostra
def gerar_amostra() -> None:
    rows = []
    with CSV_TRANS.open(encoding='utf-8') as f:
        for r in csv.DictReader(f):
            st = float(r['start_sec'])
            en = float(r['end_sec'])
            if st >= 30.0 and en <= 100.0:
                rows.append(r)
    lines = []
    lines.append('# Amostra de revisão manual — segmentos entre 00:00:30 e 00:01:40 (70 s)')
    lines.append('')
    lines.append('Transcrição do Whisper dos segmentos com start_sec >= 30 e end_sec <= 100 (00:00:30–00:01:40).')
    lines.append('Uma linha por segmento, com o tempo (start–end) e o texto transcrito.')
    lines.append('')
    lines.append('Instruções para ouvir e marcar erros (formato: [ERRO: ouvi "x", transcrito "y"].')
    lines.append('Não inventes correções.')
    lines.append('')
    lines.append('| # | Tempo (start–end) | Transcrição |')
    lines.append('|---|---|---|---|')
    for i, r in enumerate(rows, 1):
        st = float(r['start_sec'])
        en = float(r['end_sec'])
        t = "%02d:%02d-%02d:%02d" % (int(st) // 60, int(st) % 60, int(en) // 60, int(en) % 60)
        lines.append('| %d | %s | %s |' % (i, t, r['text'].replace('|', ' ').replace('\n', ' ')))
    AMOSTRA.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def atualizar_proveniencia() -> None:
    meta = json.loads(META_TRANS.read_text(encoding='utf-8'))
    entry = {
        'source': 'audio_transcript',
        'tipo': 'audio',
        'ficheiro': 'data/raw/audio_proprio.aac',
        'duracao_segundos': meta['duracao_total_segundos'],
        'formato': 'aac',
        'idioma': meta['idioma_detectado'],
        'is_leitura_roteiro': True,
        'condicoes_uso': 'gravação própria, consentimento próprio',
        'ferramentas': {
            'ffmpeg': 'ffmpeg 8.1.2-essentials (ffmpeg.exe, Chocolatey)',
            'faster-whisper': meta['versoes']['faster_whisper'],
        },
        'versoes': meta['versoes'],
    }
    data = {'fontes': {}}
    if PROVENIENCIA.exists():
        data = json.loads(PROVENIENCIA.read_text(encoding='utf-8'))
    data.setdefault('fontes', {}).pop('video_excerto', None)
    data.setdefault('fontes', {})['audio_proprio'] = entry
    data['fontes']['video_excerto_nao_utilizado'] = {
        'id_video': '[PREENCHER]',
        'intervalo': '00:01:00-00:04:00',
        'estado': 'descarregado, não analisado',
        'condicoes': 'uso autorizado pelo professor; data e meio: [PREENCHER]',
    }
    PROVENIENCIA.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')



def gravar_alinhamento() -> None:
    """Recomputa o alinhamento (substituições, eliminações, inserções)
    entre a referência normalizada e a hipótese normalizada, com os tempos
    aproximados das palavras da hipótese (via segmentos de transcrição)."""
    import csv as csvmod
    import difflib

    REF = extrair_referencia()
    HYP = TXT_TRANS.read_text(encoding='utf-8').strip()
    ref_norm = normalizar(REF)
    hyp_norm = normalizar(HYP)
    ref_words = ref_norm.split()
    hyp_words = hyp_norm.split()

    word_time = {}
    with CSV_TRANS.open(encoding='utf-8') as f:
        for r in csvmod.DictReader(f):
            st = float(r['start_sec'])
            en = float(r['end_sec'])
            for w in r['text'].split():
                if w not in word_time:
                    word_time[w] = (st, en)

    sm = difflib.SequenceMatcher(None, ref_words, hyp_words, autojunk=False)
    ops = sm.get_opcodes()
    rows = []
    for tag, i1, i2, j1, j2 in ops:
        if tag == 'replace':
            n = max(i2 - i1, j2 - j1)
            for k in range(n):
                rw = ref_words[i1 + k] if i1 + k < i2 else None
                hw = hyp_words[j1 + k] if j1 + k < j2 else None
                if rw is not None and hw is not None:
                    t = word_time.get(hw)
                    rows.append(('substituicao', rw, hw, (round(t[0], 2), round(t[1], 2)) if t else None))
                elif rw is not None:
                    rows.append(('eliminacao', rw, None, None))
                else:
                    t = word_time.get(hw)
                    rows.append(('insercao', None, hw, (round(t[0], 2), round(t[1], 2)) if t else None))
        elif tag == 'delete':
            for w in ref_words[i1:i2]:
                rows.append(('eliminacao', w, None, None))
        elif tag == 'insert':
            for w in hyp_words[j1:j2]:
                t = word_time.get(w)
                rows.append(('insercao', None, w, (round(t[0], 2), round(t[1], 2)) if t else None))

    with ALINHAMENTO_WER.open('w', encoding='utf-8', newline='') as f:
        f.write('tipo\tref\thyp\ttempo_hyp\n')
        for r in rows:
            f.write('%s\t%s\t%s\t%s\n' % (
                r[0],
                r[1] if r[1] is not None else '',
                r[2] if r[2] is not None else '',
                r[3] if r[3] is not None else '',
            ))


def processar() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    rows, meta = transcrever()
    gravar_transcricao(rows, meta)
    verificar_anotacao()
    resumo = calcular_wer()
    gravar_wer(resumo)
    gravar_alinhamento()
    gerar_amostra()
    atualizar_proveniencia()
    print('Ex. 5 concluído. Ficheiros em data/processed e data/raw/amostra_revisao_manual.md')


if __name__ == '__main__':
    processar()

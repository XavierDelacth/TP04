"""Auditoria, limpeza, análise textual e modelação dos Exercícios 7, 9 e 10."""
from pathlib import Path
import json
import re
import unicodedata
from collections import Counter

import pandas as pd
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import train_test_split
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB

RAIZ = Path(__file__).resolve().parent.parent
RAW = RAIZ / "data" / "raw"
PROCESSED = RAIZ / "data" / "processed"
EXPORTS = RAIZ / "data" / "exports"
PROCESSED.mkdir(parents=True, exist_ok=True)
EXPORTS.mkdir(parents=True, exist_ok=True)

STOPWORDS = set("""a ao aos aquela aquelas aquele aqueles aquilo as até com como da das de dela delas dele deles depois do dos e em entre era eram esse essa esses essas esta estas este estes eu ela elas ele eles era foram foi for foram minha minhas mesmo muito na nas no nos não numa num o os ou para pela pelas pelo pelos por qual quando que quem se sem sua suas só tal também tem tiver toda todas todo todos um uma umas uns você vocês vos yango yango yango itu luanda angola""".split())


def ler_jsonl(caminho):
    rows = []
    if caminho.exists():
        for line in caminho.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
    return rows


def normalizar(texto):
    texto = unicodedata.normalize("NFKC", str(texto or ""))
    texto = texto.lower()
    texto = re.sub(r"https?://\S+|www\.\S+", " ", texto)
    texto = re.sub(r"[^\w\s]", " ", texto, flags=re.UNICODE)
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto

def app_da_texto(texto, grupo=""):
    t = normalizar(texto)
    if grupo.startswith("yango"):
        return "yango"
    if grupo == "heetch":
        return "heetch"
    if grupo == "contexto_taxi_angola":
        return "contexto"
    tem_yango = "yango" in t
    tem_heetch = "heetch" in t
    if tem_yango and tem_heetch:
        return "ambas"
    if tem_yango:
        return "yango"
    if tem_heetch:
        return "heetch"
    return "contexto"

registos = []
for r in ler_jsonl(RAW / "web_raw.jsonl"):
    if r.get("included", False):
        texto = r.get("text", "")
        registos.append({
            "source": "web", "record_type": "institutional_text", "source_id": r.get("url", ""),
            "date": r.get("date", ""), "text": texto,
            "text_normalized": normalizar(texto), "app": app_da_texto(texto),
            "location": "Luanda/Angola" if re.search(r"luanda|angola", normalizar(texto)) else "Angola/contexto",
            "is_reply": False, "is_leitura_roteiro": False,
        })
for r in ler_jsonl(RAW / "youtube_comments_raw.jsonl"):
    texto = r.get("text", "")
    grupo = r.get("video_group", "")
    registos.append({
        "source": "youtube_comment", "record_type": "reply" if r.get("parent_id") else "comment",
        "source_id": r.get("comment_id", ""), "date": r.get("published_at", ""), "text": texto,
        "text_normalized": normalizar(texto), "app": app_da_texto(texto, grupo),
        "location": "Luanda/Angola" if re.search(r"luanda|angola", normalizar(texto)) else "não explícita",
        "is_reply": bool(r.get("parent_id")), "is_leitura_roteiro": False,
    })
audio_csv = PROCESSED / "transcricao_audio_proprio.csv"
if audio_csv.exists():
    audio = pd.read_csv(audio_csv)
    for _, r in audio.iterrows():
        texto = str(r.get("text", ""))
        registos.append({
            "source": "audio_transcript", "record_type": "transcript_segment",
            "source_id": f"audio_proprio:{r.get('segmento_id', '')}", "date": "", "text": texto,
            "text_normalized": normalizar(texto), "app": app_da_texto(texto),
            "location": "Luanda/Angola", "is_reply": False, "is_leitura_roteiro": True,
        })
corpus = pd.DataFrame(registos)
corpus.to_csv(PROCESSED / "corpus_multimodal.csv", index=False, encoding="utf-8")
with (PROCESSED / "corpus_multimodal.jsonl").open("w", encoding="utf-8") as f:
    for r in corpus.where(pd.notna(corpus), None).to_dict(orient="records"):
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

corpus["text_raw"] = corpus["text"].fillna("").astype(str)
corpus["text_clean"] = corpus["text_raw"].map(normalizar)
corpus["text_len"] = corpus["text_clean"].str.len()
corpus["tem_texto_curto"] = corpus["text_len"] < 20

# Auditoria de qualidade
exatos = int(corpus.duplicated(subset=["source", "text_clean"]).sum())
curtos = int(corpus["tem_texto_curto"].sum())
quality = pd.DataFrame([{
    "n_registos": len(corpus),
    "nulos_source": int(corpus["source"].isna().sum()),
    "nulos_texto": int(corpus["text_raw"].eq("").sum()),
    "registos_texto_curto": curtos,
    "duplicados_exactos_source_texto": exatos,
    "linguagens_presentes": "pt",
}])
quality.to_csv(PROCESSED / "ex7_auditoria_qualidade.csv", index=False)

comments = corpus[corpus["source"] == "youtube_comment"].copy()
near_groups = []
if len(comments) >= 2:
    vec = TfidfVectorizer(max_features=3000, ngram_range=(1, 2), min_df=2)
    X = vec.fit_transform(comments["text_clean"])
    sim = cosine_similarity(X)
    seen = set()
    for i in range(len(comments)):
        for j in range(i + 1, len(comments)):
            score = float(sim[i, j])
            if score >= 0.85:
                pair = tuple(sorted((i, j)))
                if pair not in seen:
                    seen.add(pair)
                    near_groups.append({
                        "indice_a": i,
                        "indice_b": j,
                        "similaridade_cosseno": round(score, 4),
                        "texto_a": str(comments.iloc[i]["text_raw"][:500]),
                        "texto_b": str(comments.iloc[j]["text_raw"][:500]),
                    })
pd.DataFrame(near_groups).to_csv(PROCESSED / "ex7_quase_duplicados.csv", index=False)

# Exercício 9: termos, bigramas, TF-IDF e coocorrência
analitico = corpus[corpus["source"] != "audio_transcript"].copy()
texts = analitico["text_clean"][analitico["text_clean"].str.strip().ne("")]
count = CountVectorizer(stop_words=sorted(STOPWORDS), ngram_range=(1, 1), max_features=3000)
X_count = count.fit_transform(texts)
terms = count.get_feature_names_out()
term_freq = X_count.sum(axis=0).A1
term20 = pd.DataFrame(sorted(zip(terms, term_freq), key=lambda x: x[1], reverse=True)[:20], columns=["termo", "frequencia"])
term20.to_csv(PROCESSED / "ex9_20_termos.csv", index=False)

bi = CountVectorizer(stop_words=sorted(STOPWORDS), ngram_range=(2, 2), max_features=3000)
X_bi = bi.fit_transform(texts)
bigrams = bi.get_feature_names_out()
bi_freq = X_bi.sum(axis=0).A1
big15 = pd.DataFrame(sorted(zip(bigrams, bi_freq), key=lambda x: x[1], reverse=True)[:15], columns=["bigrama", "frequencia"])
big15.to_csv(PROCESSED / "ex9_15_bigramas.csv", index=False)

# Exercício 10: baseline, Regressão Logística e Naive Bayes
comentarios = corpus[(corpus["source"] == "youtube_comment") & corpus["text_clean"].str.strip().ne("")].copy()
comentarios = comentarios[comentarios["app"].isin(["yango", "heetch", "contexto"])]
X = comentarios["text_clean"]
y = comentarios["app"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
labels = sorted(y.unique())

vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2), min_df=2)
X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)

models = {
    "baseline_moda": DummyClassifier(strategy="most_frequent", random_state=42),
    "naive_bayes": MultinomialNB(),
    "regressao_logistica": LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42),
}
metricas = []
comparacao_cmf = {}
for nome, model in models.items():
    model.fit(X_train_tfidf, y_train)
    pred = model.predict(X_test_tfidf)
    report = classification_report(y_test, pred, labels=labels, zero_division=0, output_dict=True)
    metricas.append({
        "modelo": nome,
        "accuracy": report["accuracy"],
        "macro_f1": report["macro avg"]["f1-score"],
        "weighted_f1": report["weighted avg"]["f1-score"],
    })
    cm = confusion_matrix(y_test, pred, labels=labels)
    pd.DataFrame(cm, index=labels, columns=labels).to_csv(PROCESSED / f"ex10_matriz_{nome}.csv")
    comparacao_cmf[nome] = cm

pd.DataFrame(metricas).to_csv(PROCESSED / "ex10_comparacao_modelos.csv", index=False)

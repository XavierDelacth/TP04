"""Utilitários YouTube Data API v3 para o TP02 (Mineração de Dados, ISPTEC).

Funções para pesquisa de vídeos e obtenção de metadados.
A chave é lida de .env (YOUTUBE_API_KEY) via python-dotenv.
NUNCA imprimir, registar ou escrever a chave.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv


def carregar_chave_api(env_path: str | Path | None = None) -> str:
    """Lê YOUTUBE_API_KEY do .env. Levanta erro se estiver em falta.

    A chave NÃO deve ser impressa nem escrita em ficheiros/logs.
    """
    if env_path is not None:
        load_dotenv(dotenv_path=env_path, override=False)
    else:
        # procura .env a partir da raiz do projecto/cwd
        load_dotenv(override=False)
    chave = os.getenv("YOUTUBE_API_KEY", "").strip()
    if not chave:
        raise RuntimeError(
            "YOUTUBE_API_KEY em falta. Crie um ficheiro .env (não versionado) "
            "com YOUTUBE_API_KEY=<a_sua_chave>. Veja .env.example."
        )
    return chave


def get_youtube_service(chave: str | None = None):
    """Cria cliente YouTube Data API v3. Não expõe a chave."""
    from googleapiclient.discovery import build

    if chave is None:
        chave = carregar_chave_api()
    return build("youtube", "v3", developerKey=chave, cache_discovery=False)


def pesquisar_videos(
    youtube,
    *,
    query: str,
    published_after: str = "2022-04-01T00:00:00Z",
    published_before: str | None = None,
    region_code: str = "AO",
    relevance_language: str = "pt",
    max_results: int = 50,
    video_license: str | None = None,  # "creativeCommon" ou "youtube"
    order: str = "relevance",
) -> list[dict[str, Any]]:
    """Pesquisa vídeos (search.list). Devolve lista de itens (id/videoId + snippet).

    Cada chamada search.list tem custo de 100 unidades de quota.
    """
    params: dict[str, Any] = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": min(max_results, 50),
        "publishedAfter": published_after,
        "order": order,
        "safeSearch": "none",
    }
    if published_before:
        params["publishedBefore"] = published_before
    if region_code:
        params["regionCode"] = region_code
    if relevance_language:
        params["relevanceLanguage"] = relevance_language
    if video_license:
        params["videoLicense"] = video_license

    resp = youtube.search().list(**params).execute()
    return resp.get("items", [])


def obter_metadados_videos(youtube, video_ids: list[str]) -> list[dict[str, Any]]:
    """Obtém metadados em lote (videos.list). Até 50 IDs por chamada.

    part=snippet,contentDetails,statistics,status (1 unidade por chamada).
    """
    itens: list[dict[str, Any]] = []
    # remover duplicados preservando ordem
    vistos: set[str] = set()
    ids_unicos: list[str] = []
    for vid in video_ids:
        if vid and vid not in vistos:
            vistos.add(vid)
            ids_unicos.append(vid)

    for i in range(0, len(ids_unicos), 50):
        lote = ids_unicos[i:i + 50]
        resp = youtube.videos().list(
            part="snippet,contentDetails,statistics,status",
            id=",".join(lote),
            maxResults=50,
        ).execute()
        itens.extend(resp.get("items", []))
    return itens


def parse_duracao_iso8601(duracao: str | None) -> int | None:
    """Converte duração ISO 8601 (PT#M#S) para segundos. None se inválida."""
    if not duracao:
        return None
    import re
    m = re.match(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$", duracao)
    if not m:
        return None
    h = int(m.group(1) or 0)
    mi = int(m.group(2) or 0)
    s = int(m.group(3) or 0)
    return h * 3600 + mi * 60 + s


def extrair_campos_video(item: dict[str, Any], *, consulta_origem: str = "", data_da_consulta: str = "") -> dict[str, Any]:
    """Normaliza um item de videos.list para o esquema de candidatos."""
    snippet = item.get("snippet", {}) or {}
    stats = item.get("statistics", {}) or {}
    content = item.get("contentDetails", {}) or {}
    status = item.get("status", {}) or {}

    vid = item.get("id")
    comment_count = stats.get("commentCount")
    comments_disabled = comment_count is None  # videos.list omite commentCount quando desactivados
    try:
        comment_count_int = int(comment_count) if comment_count is not None else None
    except (TypeError, ValueError):
        comment_count_int = None

    dur = content.get("duration")
    return {
        "video_id": vid,
        "url": f"https://www.youtube.com/watch?v={vid}" if vid else None,
        "titulo": snippet.get("title"),
        "canal": snippet.get("channelTitle"),
        "data_publicacao": snippet.get("publishedAt"),
        "duracao_iso": dur,
        "duracao_segundos": parse_duracao_iso8601(dur),
        "visualizacoes": int(stats["viewCount"]) if "viewCount" in stats else None,
        "num_comentarios": comment_count_int,
        "comentarios_desactivados": "sim" if comments_disabled else "não",
        "licenca": status.get("license"),
        "idioma_declarado": snippet.get("defaultAudioLanguage") or snippet.get("defaultLanguage"),
        "descricao": snippet.get("description"),
        "etiquetas": "|".join(snippet.get("tags", [])[:30]) if snippet.get("tags") else "",
        "app_sugerida": "",  # a preencher por regra/triagem
        "consulta_origem": consulta_origem,
        "data_da_consulta": data_da_consulta,
    }

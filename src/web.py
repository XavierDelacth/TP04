"""Utilitários de recolha web para o TP02 (Mineração de Dados, ISPTEC).

Funções reutilizáveis para obter HTML, extrair conteúdo principal e tabelas.
Respeita boas práticas: User-Agent identificado, timeout, pausa entre pedidos.
"""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import requests
import trafilatura
from bs4 import BeautifulSoup

USER_AGENT = "TP02-MineracaoDados/1.0 (contacto académico)"
DEFAULT_TIMEOUT = 20


def obter_html(url: str, *, timeout: int = DEFAULT_TIMEOUT, pausa: float = 1.0) -> requests.Response:
    """Obtém o HTML de uma URL com User-Agent identificado.

    Levanta requests.HTTPError em caso de resposta não OK.
    Faz uma pausa (segundos) antes do pedido para evitar sobrecarga.
    """
    if pausa > 0:
        time.sleep(pausa)
    headers = {"User-Agent": USER_AGENT, "Accept-Language": "pt-PT,pt;q=0.9,en;q=0.5"}
    resp = requests.get(url, headers=headers, timeout=timeout)
    resp.raise_for_status()
    resp.encoding = resp.apparent_encoding or resp.encoding
    return resp


def extrair_conteudo(html: str, url: str) -> dict[str, Any]:
    """Extrai título, data, texto principal e URL de uma página HTML.

    Usa trafilatura para o texto principal; BeautifulSoup como complemento
    para o título e metadados.
    """
    soup = BeautifulSoup(html, "lxml")

    # Título: <h1> ou <title> ou meta og:title
    titulo = None
    h1 = soup.find("h1")
    if h1 and h1.get_text(strip=True):
        titulo = h1.get_text(" ", strip=True)
    if not titulo and soup.title and soup.title.get_text(strip=True):
        titulo = soup.title.get_text(" ", strip=True)
    og = soup.find("meta", property="og:title")
    if not titulo and og and og.get("content"):
        titulo = og["content"].strip()

    # Data: trafilatura metadata, depois meta tags comuns
    data = None
    meta = trafilatura.extract_metadata(html, default_url=url)
    if meta and getattr(meta, "date", None):
        data = meta.date
    if not data:
        for attr, val in [("property", "article:published_time"), ("name", "pubdate"),
                          ("name", "date"), ("itemprop", "datePublished")]:
            tag = soup.find("meta", attrs={attr: val})
            if tag and tag.get("content"):
                data = tag["content"].strip()
                break
    if not data:
        t = soup.find("time")
        if t and (t.get("datetime") or t.get_text(strip=True)):
            data = (t.get("datetime") or t.get_text(strip=True)).strip()

    # Texto principal via trafilatura
    texto = trafilatura.extract(
        html,
        url=url,
        include_comments=False,
        include_tables=True,
        favor_precision=True,
    ) or ""

    return {
        "url": url,
        "title": titulo,
        "date": data,
        "text": texto,
    }


def extrair_tabelas(html: str) -> list[pd.DataFrame]:
    """Extrai tabelas HTML com pandas.read_html. Devolve lista (pode ser vazia)."""
    try:
        tabelas = pd.read_html(html)
        return tabelas
    except ValueError:
        return []
    except Exception:
        return []


def guardar_html(html: str, url: str, pasta: Path) -> Path:
    """Guarda o HTML bruto num ficheiro, nome derivado da URL."""
    pasta.mkdir(parents=True, exist_ok=True)
    # nome seguro baseado na URL
    import re, hashlib
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", url).strip("_")[:80]
    h = hashlib.sha1(url.encode("utf-8")).hexdigest()[:8]
    caminho = pasta / f"{slug}_{h}.html"
    caminho.write_text(html, encoding="utf-8")
    return caminho


def guardar_jsonl(registos: list[dict], caminho: Path) -> int:
    """Acrescenta registos a um JSONL sem duplicar a mesma URL.

    Devolve o número de registos novos escritos.
    """
    caminho.parent.mkdir(parents=True, exist_ok=True)
    urls_existentes: set[str] = set()
    if caminho.exists():
        with caminho.open("r", encoding="utf-8") as f:
            for linha in f:
                linha = linha.strip()
                if not linha:
                    continue
                try:
                    obj = json.loads(linha)
                    if obj.get("url"):
                        urls_existentes.add(obj["url"])
                except json.JSONDecodeError:
                    continue
    novos = [r for r in registos if r.get("url") not in urls_existentes]
    if novos:
        with caminho.open("a", encoding="utf-8") as f:
            for r in novos:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return len(novos)


def agora_utc_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

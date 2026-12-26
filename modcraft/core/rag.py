"""Hybrid BM25 + TF-IDF Local Knowledge RAG over Minecraft Mod Databases."""

from __future__ import annotations

from collections import Counter
import json
import math
from pathlib import Path
import re
from typing import Any, Dict, List, Optional
from html.parser import HTMLParser

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None  # type: ignore


class _StdHTMLStripper(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._parts: List[str] = []

    def handle_data(self, data: str) -> None:
        self._parts.append(data)

    def get_text(self) -> str:
        return " ".join(self._parts)


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[\w\u0600-\u06FF]+", text.lower())


def _clean_html(html: str) -> str:
    if BeautifulSoup is not None:
        soup = BeautifulSoup(html, "html.parser")
        return re.sub(r"\s+", " ", soup.get_text(separator="\n")).strip()
    stripper = _StdHTMLStripper()
    stripper.feed(html)
    return re.sub(r"\s+", " ", stripper.get_text()).strip()


class HybridModRAG:
    """Zero-external-database Hybrid BM25 retriever for HTML, Markdown, and Modrinth project.json corpora."""

    def __init__(self, base_dir: str | Path, k1: float = 1.5, b: float = 0.75) -> None:
        self.base = Path(base_dir)
        self.k1 = k1
        self.b = b
        self.docs: List[Dict[str, Any]] = []
        self._doc_tfs: List[Counter] = []
        self._doc_lens: List[int] = []
        self._df: Counter = Counter()
        self._avgdl: float = 0.0

    def build(self, max_docs: int = 2000) -> int:
        self.docs, self._doc_tfs, self._doc_lens = [], [], []
        self._df = Counter()
        if not self.base.exists():
            return 0

        # Prioritize structured project.json & description.html folders
        seen_dirs = set()
        for pj in sorted(self.base.rglob("project.json")):
            if len(self.docs) >= max_docs:
                break
            try:
                data = json.loads(pj.read_text(encoding="utf-8", errors="ignore"))
                title = data.get("title", pj.parent.name)
                desc = data.get("description", "")
                body = data.get("body", "")
                versions = data.get("game_versions", [])
                cats = data.get("categories", [])
                text = f"{title}\n{desc}\nCategories: {', '.join(cats)}\nVersions: {', '.join(versions)}\n{body}"[:25_000]
                self._add_doc(str(pj), title, text, versions=versions, categories=cats)
                seen_dirs.add(pj.parent)
            except Exception:
                continue

        for ext in ("*.html", "*.htm", "*.md", "*.txt"):
            for p in sorted(self.base.rglob(ext)):
                if len(self.docs) >= max_docs:
                    break
                if p.parent in seen_dirs and p.name in ("description.html", "urls.txt", "gallery.txt"):
                    continue
                try:
                    raw = p.read_text(encoding="utf-8", errors="ignore")
                    text = _clean_html(raw) if p.suffix.lower() in (".html", ".htm") else raw
                    self._add_doc(str(p), p.stem, text[:25_000])
                except Exception:
                    continue

        self._avgdl = sum(self._doc_lens) / max(1, len(self._doc_lens))
        return len(self.docs)

    def _add_doc(
        self,
        path: str,
        title: str,
        text: str,
        versions: Optional[List[str]] = None,
        categories: Optional[List[str]] = None,
    ) -> None:
        toks = _tokenize(text)
        tf = Counter(toks)
        self.docs.append({
            "path": path,
            "title": title,
            "text": text,
            "versions": versions or [],
            "categories": categories or [],
        })
        self._doc_tfs.append(tf)
        self._doc_lens.append(len(toks))
        for term in tf.keys():
            self._df[term] += 1

    def query(self, q: str, k: int = 5, mc_version: Optional[str] = None) -> List[Dict[str, Any]]:
        if not self.docs:
            return []
        q_toks = _tokenize(q)
        n_docs = len(self.docs)
        scored = []
        for idx, doc in enumerate(self.docs):
            if mc_version and doc["versions"] and mc_version not in doc["versions"]:
                continue
            tf = self._doc_tfs[idx]
            dl = self._doc_lens[idx]
            score = 0.0
            for term in q_toks:
                f = tf.get(term, 0)
                if f == 0:
                    continue
                df = self._df.get(term, 0)
                idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
                denom = f + self.k1 * (1.0 - self.b + self.b * (dl / max(1.0, self._avgdl)))
                score += idf * (f * (self.k1 + 1.0) / denom)
            if score > 0:
                scored.append((score, idx))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [
            {
                "path": self.docs[i]["path"],
                "title": self.docs[i]["title"],
                "score": round(s, 4),
                "versions": self.docs[i]["versions"][:8],
                "categories": self.docs[i]["categories"][:6],
                "snippet": self.docs[i]["text"][:1600],
            }
            for s, i in scored[:k]
        ]

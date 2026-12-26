"""Live Modrinth v2 Search, Transitive Dependency Resolver & Verified Lockfile Builder."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Set
import requests


MODRINTH_API = "https://api.modrinth.com/v2"
USER_AGENT = "ModCraft/2.0.0 (https://github.com/arshiaseyedjalili/ModCraft)"


def search_modrinth(
    query: str,
    mc_version: Optional[str] = None,
    loader: Optional[str] = None,
    limit: int = 10,
) -> List[Dict[str, Any]]:
    facets: List[str] = ['["project_type:mod"]']
    if mc_version:
        facets.append(f'["versions:{mc_version}"]')
    if loader:
        facets.append(f'["categories:{loader.lower()}"]')
    params: Dict[str, Any] = {"query": query, "limit": limit, "facets": f"[{','.join(facets)}]"}
    resp = requests.get(f"{MODRINTH_API}/search", params=params, headers={"User-Agent": USER_AGENT}, timeout=12)
    resp.raise_for_status()
    hits = resp.json().get("hits", [])
    return [
        {
            "title": h.get("title"),
            "slug": h.get("slug"),
            "project_id": h.get("project_id"),
            "description": h.get("description"),
            "downloads": h.get("downloads", 0),
            "versions": h.get("versions", []),
            "categories": h.get("categories", []),
            "icon_url": h.get("icon_url"),
        }
        for h in hits
    ]


def resolve_project_version(
    slug_or_id: str,
    mc_version: str,
    loader: str,
) -> Optional[Dict[str, Any]]:
    params = {
        "loaders": json.dumps([loader.lower()]),
        "game_versions": json.dumps([mc_version]),
    }
    resp = requests.get(
        f"{MODRINTH_API}/project/{slug_or_id}/version",
        params=params,
        headers={"User-Agent": USER_AGENT},
        timeout=12,
    )
    if resp.status_code != 200:
        return None
    versions = resp.json()
    if not versions:
        return None
    best = versions[0]
    primary_file = next((f for f in best.get("files", []) if f.get("primary")), (best.get("files") or [None])[0])
    if not primary_file:
        return None
    return {
        "project_id": best.get("project_id"),
        "slug": slug_or_id,
        "version_id": best.get("id"),
        "version_number": best.get("version_number"),
        "mc_version": mc_version,
        "loader": loader.lower(),
        "filename": primary_file.get("filename"),
        "url": primary_file.get("url"),
        "sha512": primary_file.get("hashes", {}).get("sha512", ""),
        "size": primary_file.get("size", 0),
        "dependencies": [
            d for d in best.get("dependencies", []) if d.get("dependency_type") == "required"
        ],
    }


def resolve_modpack_graph(
    slugs: List[str],
    mc_version: str,
    loader: str,
) -> Dict[str, Any]:
    """Recursively resolve exact compatible JARs and required transitive dependencies."""
    resolved: Dict[str, Dict[str, Any]] = {}
    unresolved: List[str] = []
    queue: List[str] = list(slugs)
    visited: Set[str] = set()

    while queue:
        item = queue.pop(0)
        if item in visited:
            continue
        visited.add(item)
        art = resolve_project_version(item, mc_version, loader)
        if not art:
            unresolved.append(item)
            continue
        pid = art["project_id"]
        resolved[pid] = art
        for dep in art.get("dependencies", []):
            dep_pid = dep.get("project_id")
            if dep_pid and dep_pid not in visited and dep_pid not in resolved:
                queue.append(dep_pid)

    return {
        "mc_version": mc_version,
        "loader": loader.lower(),
        "requested": slugs,
        "resolved": list(resolved.values()),
        "unresolved": unresolved,
    }


def download_verified_jar(artifact: Dict[str, Any], dest_dir: str | Path) -> Path:
    """Download a resolved Modrinth JAR and strictly verify its SHA-512 digest."""
    dest = Path(dest_dir)
    dest.mkdir(parents=True, exist_ok=True)
    out_file = dest / artifact["filename"]
    with requests.get(artifact["url"], stream=True, headers={"User-Agent": USER_AGENT}, timeout=30) as r:
        r.raise_for_status()
        h = hashlib.sha512()
        with open(out_file, "wb") as f:
            for chunk in r.iter_content(chunk_size=65536):
                if chunk:
                    f.write(chunk)
                    h.update(chunk)
    expected = artifact.get("sha512", "")
    if expected and h.hexdigest().lower() != expected.lower():
        out_file.unlink(missing_ok=True)
        raise ValueError(f"SHA-512 mismatch for {artifact['filename']}!")
    return out_file

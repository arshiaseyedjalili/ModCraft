"""ModCraft v2.0 FastAPI Backend — Powers the Next.js Studio UI & REST integrations."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List, Optional
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import __version__
from .core.analyzer import analyze_modpack, analyze_port_plan, scan_mods_directory
from .core.blueprint import BlockSpec, CommandSpec, ItemSpec, MixinSpec, ModBlueprint, RecipeSpec, build_starter_blueprint
from .core.modrinth import resolve_modpack_graph, search_modrinth
from .core.rag import HybridModRAG
from .core.scaffolder import scaffold_mod
from .core.versions import diff_version_migration, list_supported_versions, resolve_version_spec

load_dotenv()

app = FastAPI(
    title="ModCraft v2.0 Universal Minecraft Mod Engine API",
    version=__version__,
    description="Multi-Version Mod Scaffolding, SemVer/Mixin JAR Auditing, Modrinth Graph Resolution & Hybrid Local RAG",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CONTENT_DIR = os.getenv("MODCRAFT_CONTENT_DIR", "./database")
MODS_DIR = os.getenv("MODCRAFT_MODS_DIR", "./mods")
OUTPUT_BASE = Path(os.getenv("MODCRAFT_OUTPUT_DIR", "./outputs")).resolve()

_RAG = HybridModRAG(CONTENT_DIR)
if Path(CONTENT_DIR).exists():
    _RAG.build()


class ScaffoldRequest(BaseModel):
    mod_id: str = Field(..., min_length=2, max_length=64)
    name: str
    mc_version: str = "1.21.4"
    loader: str = "fabric"
    version: str = "1.0.0"
    group: str = "com.arshiaai"
    author: str = "Arshia Seyedjalili (ArshiaAi)"
    description: str = "Generated with ModCraft v2.0"
    items: List[Dict[str, Any]] = Field(default_factory=list)
    blocks: List[Dict[str, Any]] = Field(default_factory=list)
    recipes: List[Dict[str, Any]] = Field(default_factory=list)
    commands: List[Dict[str, Any]] = Field(default_factory=list)
    mixins: List[Dict[str, Any]] = Field(default_factory=list)


class PortRequest(BaseModel):
    from_mc: str
    to_mc: str
    from_loader: str
    to_loader: str
    source_path: Optional[str] = None


class ScanRequest(BaseModel):
    mods_dir: Optional[str] = None
    target_mc: Optional[str] = None
    target_loader: Optional[str] = None


class ResolveRequest(BaseModel):
    slugs: List[str]
    mc_version: str = "1.21.4"
    loader: str = "fabric"


class ChatRequest(BaseModel):
    message: str
    mc_version: Optional[str] = None
    use_gemini: bool = False


@app.get("/api/health")
async def health() -> Dict[str, Any]:
    return {
        "status": "ok",
        "service": "ModCraft v2.0",
        "version": __version__,
        "rag_indexed_docs": len(_RAG.docs),
        "gemini_configured": bool(os.getenv("GEMINI_API_KEY")),
    }


@app.get("/api/versions")
async def api_versions() -> Dict[str, Any]:
    specs = list_supported_versions()
    return {
        "count": len(specs),
        "versions": [
            {
                "mc_version": s.mc_version,
                "java_version": s.java_version,
                "gradle_version": s.gradle_version,
                "resource_pack_format": s.resource_pack_format,
                "data_pack_format": s.data_pack_format,
                "loaders": list(s.loaders.keys()),
                "api_era": {
                    "data_components": s.uses_data_components,
                    "singular_data_folders": s.uses_singular_data_folders,
                    "identifier_factory": s.uses_identifier_factory,
                    "item_model_definition": s.uses_item_model_definition,
                    "registry_key_settings": s.uses_registry_key_settings,
                    "neoforge_toml": s.uses_neoforge_toml,
                },
            }
            for s in specs
        ],
    }


@app.post("/api/scaffold")
async def api_scaffold(req: ScaffoldRequest) -> Dict[str, Any]:
    try:
        if not (req.items or req.blocks or req.recipes or req.commands or req.mixins):
            bp = build_starter_blueprint(
                mod_id=req.mod_id,
                name=req.name,
                mc_version=req.mc_version,
                loader=req.loader,
                author=req.author,
            )
            bp.description = req.description
            bp.group = req.group
            bp.version = req.version
        else:
            bp = ModBlueprint(
                mod_id=req.mod_id,
                name=req.name,
                mc_version=req.mc_version,
                loader=req.loader,
                version=req.version,
                group=req.group,
                author=req.author,
                description=req.description,
                items=[ItemSpec(**x) for x in req.items],
                blocks=[BlockSpec(**x) for x in req.blocks],
                recipes=[RecipeSpec(**x) for x in req.recipes],
                commands=[CommandSpec(**x) for x in req.commands],
                mixins=[MixinSpec(**x) for x in req.mixins],
            )
        out_dir = OUTPUT_BASE / f"{bp.mod_id}-{bp.mc_version}-{bp.loader}"
        res = scaffold_mod(bp, out_dir)
        return {
            "status": "generated",
            "output_dir": str(res.output_dir),
            "mc_version": res.mc_version,
            "loader": res.loader,
            "java_version": res.java_version,
            "files_count": len(res.files_created),
            "files": res.files_created,
            "api_era_flags": res.api_era_flags,
        }
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/port")
async def api_port(req: PortRequest) -> Dict[str, Any]:
    try:
        if req.source_path and Path(req.source_path).exists():
            return analyze_port_plan(req.source_path, req.to_mc, req.to_loader, req.from_mc, req.from_loader)
        migrations = diff_version_migration(req.from_mc, req.to_mc, req.from_loader, req.to_loader)
        return {
            "from_mc": req.from_mc,
            "to_mc": req.to_mc,
            "from_loader": req.from_loader,
            "to_loader": req.to_loader,
            "breaking_changes_count": len(migrations),
            "migrations": migrations,
        }
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/scan")
async def api_scan(req: ScanRequest) -> Dict[str, Any]:
    target_dir = req.mods_dir or MODS_DIR
    mods = scan_mods_directory(target_dir)
    report = analyze_modpack(mods, target_mc=req.target_mc, target_loader=req.target_loader)
    return {"mods_dir": target_dir, "mods": mods, "report": report}


@app.get("/api/modrinth/search")
async def api_modrinth_search(q: str, mc: Optional[str] = None, loader: Optional[str] = None, limit: int = 8):
    try:
        return {"hits": search_modrinth(q, mc_version=mc, loader=loader, limit=limit)}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Modrinth API error: {exc}") from exc


@app.post("/api/modrinth/resolve")
async def api_modrinth_resolve(req: ResolveRequest):
    try:
        return resolve_modpack_graph(req.slugs, req.mc_version, req.loader)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Modrinth resolution error: {exc}") from exc


@app.post("/api/chat")
async def api_chat(req: ChatRequest) -> Dict[str, Any]:
    docs = _RAG.query(req.message, k=5, mc_version=req.mc_version)
    api_key = os.getenv("GEMINI_API_KEY")
    if req.use_gemini and api_key:
        try:
            from google import genai
            client = genai.Client(api_key=api_key)
            ctx_text = "\n\n".join(f"[{i+1}] {d['title']}: {d['snippet'][:700]}" for i, d in enumerate(docs))
            prompt = (
                "You are ModCraft v2.0, an expert Minecraft multi-version modding engineer. "
                "Answer precisely using the provided local RAG context.\n\n"
                f"Context:\n{ctx_text or 'No local documents matched.'}\n\nQuestion:\n{req.message}"
            )
            resp = client.models.generate_content(
                model=os.getenv("MODCRAFT_GEMINI_MODEL", "gemini-2.5-flash"),
                contents=prompt,
            )
            return {"mode": "gemini+rag", "answer": getattr(resp, "text", ""), "sources": docs}
        except Exception as exc:
            return {"mode": "rag-fallback", "answer": f"Gemini unavailable ({exc}); returning local BM25 matches.", "sources": docs}

    spec_hint = ""
    if req.mc_version:
        sp = resolve_version_spec(req.mc_version)
        spec_hint = f"Target MC {sp.mc_version} uses Java {sp.java_version}, pack_format {sp.resource_pack_format}/{sp.data_pack_format}, recipe dir '{sp.recipe_dir}'."
    summary = (
        f"Found {len(docs)} relevant mod documents in local BM25 index. {spec_hint}"
        if docs
        else f"No local docs matched '{req.message}'. {spec_hint} Configure GEMINI_API_KEY in .env for generative synthesis."
    )
    return {"mode": "local-bm25", "answer": summary, "sources": docs}

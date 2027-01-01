<div align="center">

<!-- WATCHTOWER_2026_LOGO -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/modcraft-logo-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/modcraft-logo-light.svg" />
  <img alt="ModCraft v2.0 — 2026 Semantic Architectural Logotype" src="./assets/modcraft-logo-dark.svg" width="540" />
</picture>
<br />


<img src="./assets/modcraft-hero-banner.png" width="100%" alt="ModCraft v2.0 — Universal Multi-Version Minecraft Mod Engineering, Porting & AI Platform" />

<br />

<p>
  <a href="README.md"><img src="https://img.shields.io/badge/LANG-ENGLISH-00FFCC?style=for-the-badge&labelColor=161B22" alt="English Documentation" /></a>
  <a href="README.fa.md"><img src="https://img.shields.io/badge/مستندات_فارسی-PERSIAN_DOCS-FFB84D?style=for-the-badge&labelColor=161B22" alt="مستندات فارسی ModCraft" /></a>
  <a href="assets/video/modcraft-intro.mp4"><img src="https://img.shields.io/badge/HD_VIDEO-WATCH_MP4-38BDF8?style=for-the-badge&labelColor=161B22" alt="Watch Full HD Intro Video" /></a>
  <a href="#nextjs-15-industrial-forge-ide"><img src="https://img.shields.io/badge/WEB_STUDIO-NEXT.JS_15-10B981?style=for-the-badge&logo=nextdotjs&logoColor=10B981&labelColor=161B22" alt="Next.js 15 Studio" /></a>
</p>

<!-- VERSION ERA MATRIX BANNER -->
<p>
  <img src="assets/diagrams/modcraft-version-matrix.svg" width="100%" alt="Universal Minecraft API Era Matrix — 1.12.2 to 1.21.5+" />
</p>

<!-- INLINE AUTOPLAYING VIDEO SHOWCASE -->
<a href="assets/video/modcraft-intro.mp4" title="Click to Watch Full HD 1280×720 Intro Video with Audio">
  <img src="assets/video/modcraft-preview.webp" width="100%" alt="ModCraft v2.0 Platform Animated Video Showcase" />
</a>

<p>
  <sub>▲ <strong>Live Preview Loop</strong> — <a href="assets/video/modcraft-intro.mp4"><strong>Watch / Download Full HD 1280×720 MP4 (with Audio) ↗</strong></a> &nbsp;·&nbsp; <a href="README.fa.md"><strong>مطالعه مستندات کامل فارسی ↗</strong></a></sub>
</p>

<p>
  <img src="https://img.shields.io/badge/Minecraft-1.12.2_→_1.21.5%2B-10B981?style=flat-square&labelColor=161B22" alt="Minecraft 1.12.2 to 1.21.5+" />
  <img src="https://img.shields.io/badge/Loaders-Fabric_·_NeoForge_·_Forge_·_Quilt-00FFCC?style=flat-square&labelColor=161B22" alt="4 Native Mod Loaders" />
  <img src="https://img.shields.io/badge/Stack-Python_·_FastAPI_·_Next.js_15-38BDF8?style=flat-square&labelColor=161B22" alt="Full-Stack Engineering Platform" />
  <img src="https://img.shields.io/badge/Tests-15%2F15_Passing-34D399?style=flat-square&labelColor=161B22" alt="15/15 Tests Passing" />
  <img src="https://img.shields.io/badge/License-MIT-FFB84D?style=flat-square&labelColor=161B22" alt="MIT License" />
</p>

<p>
  <strong><code>DEV BY: ARSHIAAI</code></strong> &nbsp;·&nbsp;
  <a href="https://github.com/arshiaseyedjalili"><strong>Arshia Seyedjalili ↗</strong></a> &nbsp;·&nbsp;
  <a href="https://arshiaseyedjalili.github.io/"><strong>3D AI Portfolio ↗</strong></a> &nbsp;·&nbsp;
  <a href="mailto:seyedjalili.ai@gmail.com"><strong>Contact</strong></a>
</p>

</div>

---

## Executive Overview

**ModCraft v2.0** is a deterministic, full-stack **Universal Multi-Version Minecraft Mod Engineering, Porting, Dependency SAT Resolution & AI RAG Platform**.


---

## Contributing

Contributions are welcome! Start with a [good first issue](https://github.com/arshiaseyedjalili/ModCraft/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22), read [CONTRIBUTING.md](CONTRIBUTING.md), and join [Discussions](https://github.com/arshiaseyedjalili/ModCraft/discussions). Comment on an issue to claim it before opening a pull request.

Minecraft modding breaks relentlessly across versions: Java jumped from `JDK 8` → `JDK 17` → `JDK 21`; descriptors fractured across `mcmod.info`, `fabric.mod.json`, `quilt.mod.json`, `META-INF/mods.toml`, and `META-INF/neoforge.mods.toml`; `1.20.5+` replaced NBT `CompoundTag` with `DataComponentTypes` and `result.item` with `result.id`; `1.21+` singularized data directories (`recipes/` → `recipe/`, `loot_tables/` → `loot_table/`) and replaced `new Identifier(...)` with `Identifier.of(...)`; `1.21.2+` mandated `RegistryKey` item/block settings; and `1.21.4+` introduced required `assets/<id>/items/<item>.json` client item model definitions.

**ModCraft v2.0 encodes every Mojang API era directly into its compiler and UI**, letting you implement **any mod accurately on any Minecraft version** (`1.12.2` through `1.21.5+`, plus forward-compatible dynamic semantic resolution for future releases).

---

## System Architecture

<div align="center">
  <img src="assets/diagrams/modcraft-architecture.svg" width="100%" alt="ModCraft v2.0 System Architecture" />
</div>

| Engineering Layer | Module | Technical Capability |
| :--- | :--- | :--- |
| **Universal Version Compiler** | `modcraft/core/versions.py` | Complete registry (`1.12.2`–`1.21.5`) + dynamic resolver for any future MC release (`JDK 8/17/21`, exact `pack_format`, all 9 API-era flags). |
| **Declarative Blueprint DSL** | `modcraft/core/blueprint.py` | Typed JSON/YAML specification for custom Items, Blocks, Shaped/Shapeless/Smelting Recipes, Brigadier Commands, Mixins & bilingual `en_us`/`fa_ir` lang keys. |
| **Multi-Version Scaffolder** | `modcraft/core/scaffolder.py` | Emits compilable Gradle projects, exact loader descriptors, version-adapted Java source, Mixin configs, loot tables, recipes, and **procedural 16×16 RGBA PNG textures**. |
| **SemVer SAT & Mixin Auditor** | `modcraft/core/analyzer.py` | Real `tomllib`/JSON JAR inspection, Fabric SemVer & Maven interval (`[1.20.1,1.21)`) range solver, missing dependency & `breaks` checks, Mixin class collision detection, and Cross-Version Porter (`diff_version_migration`). |
| **Modrinth Graph Resolver** | `modcraft/core/modrinth.py` | Live Modrinth v2 transitive dependency resolver with **SHA-512 cryptographic JAR verification** and reproducible `modpack.lock.json` export. |
| **Hybrid BM25 Local RAG** | `modcraft/core/rag.py` | Zero-external-database BM25 retriever across HTML, Markdown & Modrinth `project.json` corpora + optional Gemini grounded synthesis via `.env`. |
| **Next.js 15 Obsidian Studio** | `web/` + `modcraft/api.py` | Bilingual (`EN`/`FA`) interactive workstation for live Blueprint editing, real-time Java/TOML/JSON preview, Cross-Version Porting, JAR Auditing & RAG Chat. |

---

## In-Game Transformation — Vanilla vs. ModCraft `Obsidian Forge`

<div align="center">
  <img src="assets/modcraft-before-after.png" width="100%" alt="Before Vanilla Minecraft vs After ModCraft Obsidian Forge Mod Gameplay" />
  <p><sub>▲ Side-by-side gameplay showcase: <strong>Before (Vanilla Minecraft)</strong> vs. <strong>After (ModCraft-engineered <code>Obsidian Forge</code> on MC 1.21.4)</strong> — complete with glowing custom blocks, procedural 16×16 textures, 1.21.4 client item definitions &amp; Brigadier commands.</sub></p>
</div>

---

## Next.js 15 Industrial Forge IDE

<div align="center">
  <img src="assets/modcraft-studio-ui.png" width="100%" alt="ModCraft v2.0 Live Next.js 15 Industrial Forge IDE Screenshot" />
  <p><sub>▲ Live capture of <strong>ModCraft v2.0 Next.js 15 Forge IDE</strong> — matte carbon + acid-lime multi-pane IDE shell featuring a live Gradle Project Explorer, 16×16 procedural Voxel Pixel Forge, line-numbered Java/TOML/JSON code inspector, docked Integrated Shell, and real-time Mojang API-Era Telemetry.</sub></p>
</div>

---

## Universal Minecraft API-Era Matrix

| MC Era | JDK | Pack (Res / Data) | Loaders | Descriptor | Key Mojang API Rules Handled Automatically |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **1.12.2** | 8 | `3 / 3` | Forge | `mcmod.info` | Legacy `@Mod`, MCP mappings, plural `recipes/` |
| **1.16.5** | 8 | `6 / 6` | Fabric, Forge | `fabric.mod.json` / `mods.toml` | Modern Gradle Forge 36 / Fabric Loom |
| **1.18.2 – 1.20.4** | 17 | `8–22 / 9–26` | Fabric, NeoForge, Forge, Quilt | `fabric.mod.json` / `mods.toml` | `new Identifier()`, NBT `CompoundTag`, `result.item` |
| **1.20.6** | 21 | `32 / 41` | Fabric, NeoForge, Forge | `neoforge.mods.toml` | `DataComponentTypes`, `CustomPacketPayload`, `result.id` |
| **1.21 – 1.21.1** | 21 | `34 / 48` | Fabric, NeoForge, Forge, Quilt | `neoforge.mods.toml` | Singular `recipe/`, `loot_table/`, `Identifier.of()` |
| **1.21.3** | 21 | `42 / 57` | Fabric, NeoForge, Forge | `neoforge.mods.toml` | Mandatory `Item.Settings().registryKey(...)` |
| **1.21.4 – 1.21.5+** | 21 | `46–55 / 61–71` | Fabric, NeoForge, Forge, Quilt | `neoforge.mods.toml` | Mandatory `assets/<id>/items/<item>.json` client item definitions |

---

## Quickstart — CLI & Full-Stack Studio

### 1. Install the Python Core & CLI

```bash
git clone https://github.com/arshiaseyedjalili/ModCraft.git
cd ModCraft
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[all,dev]"
```

### 2. Core CLI Commands

```bash
# Inspect the full multi-version matrix or any specific MC version (even 1.22.0)
modcraft versions
modcraft versions --mc 1.21.4

# Scaffold a complete, compilable mod project with items, blocks, recipes, commands, mixins & 16x16 PNGs
modcraft init obsidian_forge --name "Obsidian Forge" --mc 1.21.4 --loader fabric --out ./out/obsidian_forge

# Compile a declarative Blueprint JSON/YAML to ANY target MC version & loader
modcraft blueprint --spec examples/obsidian_forge.blueprint.json --mc 1.21.5 --loader neoforge --out ./out/neoforge_1215

# Generate an exact Cross-Version Porting Plan (JVM, descriptors, NBT->DataComponents, paths)
modcraft port ./out/obsidian_forge --to-mc 1.21.5 --to-loader neoforge --json-out port_report.json

# Deep-audit a mods/ directory (SemVer/Maven range solver + missing deps + Mixin collisions)
modcraft scan ./mods --mc 1.21.4 --loader fabric

# Resolve & SHA-512 verify Modrinth transitive dependencies into modpack.lock.json
modcraft resolve fabric-api sodium lithium --mc 1.21.4 --loader fabric --download ./mods

# Query your local BM25 ModCraft knowledge base
modcraft ask "jewelry rpg spell power requirements" --db ./database --mc 1.21.1
```

### 3. Launch the Next.js 15 Studio + FastAPI Backend

```bash
# Terminal 1 — FastAPI Backend (port 8080)
cp .env.example .env   # Optional: set GEMINI_API_KEY locally (never committed)
modcraft serve --port 8080

# Terminal 2 — Next.js 15 Obsidian Studio (port 3010)
cd web
npm install
npm run dev
# Open http://localhost:3010
```

---

## Verification & Testing

```bash
pytest -v
# 15 passed in 0.09s — verifying 9 parametrized MC/loader builds (1.12.2 → 1.21.5),
# SemVer/Maven ranges, Mixin collisions, Cross-Version Porting, BM25 RAG & CLI!
```

```bash
cd web && npm run build
# ✓ Compiled successfully · Zero TypeScript or lint errors
```

---

## Author & Attribution

Engineered by **[Arshia Seyedjalili (`ArshiaAi`)](https://github.com/arshiaseyedjalili)** — AI Engineer & Researcher · *Iran's AI Boy (پسر هوش مصنوعی ایران)*.  
Licensed under the [MIT License](LICENSE).

### Check example translations

Run `python -m pytest -v tests/test_modcraft.py::test_example_language_keys_match`
from the repository root. The test generates Obsidian Forge in a temporary
directory and lists missing keys by language. It compares the keys only, so
translated text can differ.

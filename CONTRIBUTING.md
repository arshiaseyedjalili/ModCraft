# Contributing to ModCraft v2.0 (مشارکت در ModCraft)

Thank you for contributing to **ModCraft v2.0** — the Universal Multi-Version Minecraft Mod Engineering, Porting & AI Platform!

## High-Impact Areas to Contribute

1. **Minecraft Version Era Specs (`modcraft/core/versions.py`)**
   - Add upcoming Minecraft releases, verify `pack_format` numbers, or refine Mojang API era flags (`uses_data_components`, `uses_singular_data_dirs`, `requires_client_item_defs`, etc.).
2. **Multi-Loader Scaffolder & Blueprint DSL (`modcraft/core/scaffolder.py`, `modcraft/core/blueprint.py`)**
   - Extend Gradle/Java templates for Fabric, NeoForge, Forge, Quilt, or multi-loader Architectury setups; add new Blueprint primitives (Custom Creative Tabs, Entities, Enchantments, Worldgen).
3. **SemVer SAT & Mixin Auditor (`modcraft/core/analyzer.py`)**
   - Improve dependency range solving, Mixin target inspection, or automated cross-version migration rules.
4. **Next.js 15 Industrial Forge IDE (`web/`)**
   - Enhance the live Blueprint editor, 16×16 Pixel Forge canvas, or cross-version porting visualizer.
5. **Ideas & Community Feedback**
   - Start a thread in [GitHub Discussions](https://github.com/arshiaseyedjalili/ModCraft/discussions) or claim any open issue labeled `good first issue`.

## Local Development Setup

```bash
git clone https://github.com/arshiaseyedjalili/ModCraft.git
cd ModCraft
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[all,dev]"
pytest -v
```

For the Next.js 15 Forge IDE:

```bash
cd web && npm install && npm run build
```

## Pull Request Checklist

- [ ] All Python unit & matrix tests pass (`pytest -v`).
- [ ] Next.js 15 Studio builds cleanly (`cd web && npm run build`) if UI files changed.
- [ ] Zero API keys, tokens, `.env` files, or downloaded `.jar` binaries are included in the diff.
- [ ] New version-era rules include test coverage in `tests/`.

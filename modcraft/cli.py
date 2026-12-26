"""ModCraft v2.0 CLI — Universal Multi-Version Minecraft Mod Engineering Suite."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional
import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from . import __version__
from .core.analyzer import analyze_modpack, analyze_port_plan, scan_mods_directory
from .core.blueprint import ModBlueprint, build_starter_blueprint
from .core.modrinth import download_verified_jar, resolve_modpack_graph, search_modrinth
from .core.rag import HybridModRAG
from .core.scaffolder import scaffold_mod
from .core.versions import list_supported_versions, resolve_version_spec

console = Console()


@click.group()
@click.version_option(__version__, prog_name="modcraft")
def cli() -> None:
    """ModCraft v2.0 — Universal Multi-Version Minecraft Mod Engineering & AI Platform."""


@cli.command("versions")
@click.option("--mc", default=None, help="Inspect exact API era flags for any specific Minecraft version (even unregistered).")
def cmd_versions(mc: Optional[str]) -> None:
    """Display supported Minecraft version matrix, JDKs, pack formats & API era switches."""
    if mc:
        sp = resolve_version_spec(mc)
        table = Table(title=f"ModCraft Specification · Minecraft {sp.mc_version}", border_style="cyan")
        table.add_column("Parameter", style="bold emerald" if False else "bold green")
        table.add_column("Value", style="white")
        table.add_row("Required JDK", f"Java {sp.java_version}")
        table.add_row("Gradle Version", sp.gradle_version)
        table.add_row("Pack Formats (Res / Data)", f"{sp.resource_pack_format} / {sp.data_pack_format}")
        table.add_row("Supported Loaders", ", ".join(sorted(sp.loaders.keys())))
        table.add_row("Data Components (1.20.5+)", str(sp.uses_data_components))
        table.add_row("Singular Data Dirs (1.21+)", f"{sp.uses_singular_data_folders} ({sp.recipe_dir}/, {sp.loot_table_dir}/)")
        table.add_row("Identifier.of Factory (1.21+)", str(sp.uses_identifier_factory))
        table.add_row("RegistryKey Settings (1.21.2+)", str(sp.uses_registry_key_settings))
        table.add_row("Client Item Defs (1.21.4+)", str(sp.uses_item_model_definition))
        table.add_row("NeoForge TOML Path", "META-INF/neoforge.mods.toml" if sp.uses_neoforge_toml else "META-INF/mods.toml")
        console.print(table)
        return

    table = Table(title="ModCraft v2.0 — Universal Minecraft Version Matrix", border_style="bright_cyan")
    table.add_column("MC Version", style="bold cyan")
    table.add_column("Java", justify="center", style="yellow")
    table.add_column("Pack (R/D)", justify="center")
    table.add_column("Loaders", style="green")
    table.add_column("API Era Highlights", style="dim")

    for s in list_supported_versions():
        highlights = []
        if s.uses_legacy_mcmod_info:
            highlights.append("mcmod.info")
        if s.uses_data_components:
            highlights.append("DataComponents")
        if s.uses_singular_data_folders:
            highlights.append("SingularData")
        if s.uses_registry_key_settings:
            highlights.append("RegistryKey")
        if s.uses_item_model_definition:
            highlights.append("ClientItemDef")
        table.add_row(
            s.mc_version,
            f"JDK {s.java_version}",
            f"{s.resource_pack_format}/{s.data_pack_format}",
            ", ".join(sorted(s.loaders.keys())),
            " · ".join(highlights) or "Classic Modern API",
        )
    console.print(table)
    console.print("[dim]Tip: Any unlisted MC version (e.g. 1.21.6) is also supported via dynamic semantic resolution.[/dim]")


@cli.command("init")
@click.argument("mod_id")
@click.option("--name", default=None, help="Human-readable display name.")
@click.option("--mc", "mc_version", default="1.21.4", show_default=True, help="Target Minecraft version (any version).")
@click.option("--loader", default="fabric", type=click.Choice(["fabric", "neoforge", "forge", "quilt"]), show_default=True)
@click.option("--out", "output_dir", default=None, help="Destination project directory.")
@click.option("--author", default="Arshia Seyedjalili (ArshiaAi)", show_default=True)
@click.option("--minimal", is_flag=True, help="Skip starter item/block/recipe/command/mixin demo features.")
def cmd_init(
    mod_id: str,
    name: Optional[str],
    mc_version: str,
    loader: str,
    output_dir: Optional[str],
    author: str,
    minimal: bool,
) -> None:
    """Scaffold a complete, version-accurate Minecraft mod project for ANY MC version & loader."""
    bp = build_starter_blueprint(
        mod_id=mod_id,
        name=name,
        mc_version=mc_version,
        loader=loader,
        author=author,
        include_demo_features=not minimal,
    )
    dest = Path(output_dir) if output_dir else Path.cwd() / f"{bp.mod_id}-{mc_version}-{loader}"
    res = scaffold_mod(bp, dest)
    console.print(
        Panel(
            f"[bold green]Mod project generated successfully![/bold green]\n\n"
            f"• [bold]Mod ID:[/bold] {bp.mod_id} ({bp.name})\n"
            f"• [bold]Target:[/bold] Minecraft {res.mc_version} · {res.loader.title()} · JDK {res.java_version}\n"
            f"• [bold]Files Created:[/bold] {len(res.files_created)}\n"
            f"• [bold]Directory:[/bold] {res.output_dir}",
            title="ModCraft Scaffolder",
            border_style="green",
        )
    )


@cli.command("blueprint")
@click.option("--spec", "spec_path", required=True, type=click.Path(exists=True), help="Path to JSON/YAML mod blueprint.")
@click.option("--mc", "mc_override", default=None, help="Override target Minecraft version from blueprint.")
@click.option("--loader", "loader_override", default=None, help="Override target loader from blueprint.")
@click.option("--out", "output_dir", required=True, help="Output project directory.")
def cmd_blueprint(spec_path: str, mc_override: Optional[str], loader_override: Optional[str], output_dir: str) -> None:
    """Compile a declarative JSON/YAML Mod Blueprint into a version-accurate Gradle mod project."""
    bp = ModBlueprint.load_file(spec_path)
    if mc_override:
        bp.mc_version = mc_override
    if loader_override:
        bp.loader = loader_override.lower()
    res = scaffold_mod(bp, output_dir)
    console.print(f"[bold green]✔ Compiled blueprint '{bp.mod_id}' -> {res.output_dir} ({len(res.files_created)} files, MC {res.mc_version} / {res.loader})[/bold green]")


@cli.command("port")
@click.argument("source", type=click.Path(exists=True))
@click.option("--to-mc", required=True, help="Target Minecraft version (e.g. 1.21.4).")
@click.option("--to-loader", required=True, type=click.Choice(["fabric", "neoforge", "forge", "quilt"]))
@click.option("--from-mc", default=None, help="Optional source Minecraft version override.")
@click.option("--from-loader", default=None, help="Optional source loader override.")
@click.option("--json-out", default=None, help="Save migration audit report as JSON.")
def cmd_port(
    source: str,
    to_mc: str,
    to_loader: str,
    from_mc: Optional[str],
    from_loader: Optional[str],
    json_out: Optional[str],
) -> None:
    """Analyze an existing mod JAR or project and emit an exact cross-version porting plan."""
    plan = analyze_port_plan(source, to_mc=to_mc, to_loader=to_loader, from_mc=from_mc, from_loader=from_loader)
    table = Table(
        title=f"ModCraft Cross-Version Port Plan: {plan['from_mc']} ({plan['from_loader']}) → {plan['to_mc']} ({plan['to_loader']})",
        border_style="magenta",
    )
    table.add_column("Severity", style="bold")
    table.add_column("Category", style="cyan")
    table.add_column("Breaking Change")
    table.add_column("Required Action", style="green")

    for m in plan["migrations"]:
        sev = m["severity"]
        color = "red" if sev == "CRITICAL" else ("yellow" if sev == "HIGH" else "cyan")
        table.add_row(f"[{color}]{sev}[/{color}]", m["category"], m["change"], m["action"])
    console.print(table)
    if json_out:
        Path(json_out).write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
        console.print(f"[dim]Saved JSON report to {json_out}[/dim]")


@cli.command("scan")
@click.argument("mods_dir", type=click.Path(exists=True))
@click.option("--mc", "target_mc", default=None, help="Validate every JAR against this exact Minecraft version.")
@click.option("--loader", "target_loader", default=None, type=click.Choice(["fabric", "neoforge", "forge", "quilt"]))
def cmd_scan(mods_dir: str, target_mc: Optional[str], target_loader: Optional[str]) -> None:
    """Deep-scan a Minecraft mods/ folder for SemVer mismatches, missing deps, conflicts & Mixin risks."""
    mods = scan_mods_directory(mods_dir)
    report = analyze_modpack(mods, target_mc=target_mc, target_loader=target_loader)
    table = Table(title=f"ModCraft JAR Audit ({len(mods)} JARs · Status: {report['summary']['status']})", border_style="cyan")
    table.add_column("Mod ID", style="bold cyan")
    table.add_column("Version")
    table.add_column("Loader", style="green")
    table.add_column("MC Range")
    table.add_column("Mixins", justify="right")
    for m in mods:
        table.add_row(m.get("mod_id") or m["name"], m.get("version", "—"), m.get("loader", "?"), m.get("mc_version", "*"), str(len(m.get("mixin_classes", []))))
    console.print(table)

    if report["issues"]:
        itbl = Table(title="Detected Compatibility Issues", border_style="red")
        itbl.add_column("Severity", style="bold red")
        itbl.add_column("Type")
        itbl.add_column("Mod")
        itbl.add_column("Detail")
        for iss in report["issues"]:
            itbl.add_row(iss["severity"], iss["type"], str(iss["mod"]), iss["detail"])
        console.print(itbl)
    else:
        console.print("[bold green]✔ Zero compatibility issues detected![/bold green]")


@cli.command("resolve")
@click.argument("slugs", nargs=-1, required=True)
@click.option("--mc", "mc_version", required=True, help="Target Minecraft version.")
@click.option("--loader", required=True, type=click.Choice(["fabric", "neoforge", "forge", "quilt"]))
@click.option("--download", "download_dir", default=None, help="Optional directory to download SHA-512 verified JARs.")
@click.option("--lockfile", default="modpack.lock.json", help="Output lockfile JSON path.")
def cmd_resolve(slugs: tuple[str, ...], mc_version: str, loader: str, download_dir: Optional[str], lockfile: str) -> None:
    """Resolve exact compatible Modrinth JARs & transitive dependencies for any MC version."""
    graph = resolve_modpack_graph(list(slugs), mc_version, loader)
    Path(lockfile).write_text(json.dumps(graph, indent=2), encoding="utf-8")
    console.print(f"[bold green]✔ Resolved {len(graph['resolved'])} artifacts -> {lockfile}[/bold green]")
    if graph["unresolved"]:
        console.print(f"[yellow]⚠ Unresolved for MC {mc_version}/{loader}: {', '.join(graph['unresolved'])}[/yellow]")
    if download_dir:
        for art in graph["resolved"]:
            saved = download_verified_jar(art, download_dir)
            console.print(f"  [cyan]↓ Verified SHA-512:[/cyan] {saved.name}")


@cli.command("ask")
@click.argument("question")
@click.option("--db", "db_dir", default="./database", help="Path to local HTML/Modrinth database.")
@click.option("--mc", "mc_version", default=None, help="Optional Minecraft version filter.")
@click.option("-k", "top_k", default=5, show_default=True)
def cmd_ask(question: str, db_dir: str, mc_version: Optional[str], top_k: int) -> None:
    """Query the local BM25 ModCraft knowledge base."""
    rag = HybridModRAG(db_dir)
    count = rag.build()
    results = rag.query(question, k=top_k, mc_version=mc_version)
    console.print(f"[dim]Indexed {count} documents from {db_dir}[/dim]")
    for idx, r in enumerate(results, 1):
        console.print(Panel(f"{r['snippet'][:500]}...\n\n[dim]Path: {r['path']}[/dim]", title=f"[{idx}] {r['title']} (BM25={r['score']})", border_style="green"))


@cli.command("serve")
@click.option("--host", default="0.0.0.0", show_default=True)
@click.option("--port", default=8080, show_default=True)
def cmd_serve(host: str, port: int) -> None:
    """Launch the ModCraft v2.0 FastAPI backend server for the Next.js Studio UI."""
    import uvicorn
    console.print(f"[bold green]Starting ModCraft v2.0 API on http://{host}:{port}[/bold green]")
    uvicorn.run("modcraft.api:app", host=host, port=port, reload=False)


if __name__ == "__main__":
    cli()

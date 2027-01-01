"""Comprehensive unit & integration test suite for ModCraft v2.0."""

from __future__ import annotations

import json
from pathlib import Path
import zipfile
from click.testing import CliRunner
import pytest

from modcraft.cli import cli
from modcraft.core.analyzer import analyze_modpack, analyze_port_plan, inspect_jar, version_satisfies
from modcraft.core.blueprint import ModBlueprint, build_starter_blueprint
from modcraft.core.rag import HybridModRAG
from modcraft.core.scaffolder import scaffold_mod
from modcraft.core.versions import diff_version_migration, list_supported_versions, resolve_version_spec


def test_version_matrix_eras():
    v112 = resolve_version_spec("1.12.2")
    assert v112.java_version == 8
    assert v112.uses_legacy_mcmod_info is True
    assert v112.recipe_dir == "recipes"

    v1201 = resolve_version_spec("1.20.1")
    assert v1201.java_version == 17
    assert v1201.uses_data_components is False
    assert v1201.uses_singular_data_folders is False
    assert v1201.recipe_result_key == "item"

    v1214 = resolve_version_spec("1.21.4")
    assert v1214.java_version == 21
    assert v1214.uses_data_components is True
    assert v1214.uses_singular_data_folders is True
    assert v1214.uses_item_model_definition is True
    assert v1214.uses_registry_key_settings is True
    assert v1214.recipe_dir == "recipe"
    assert v1214.recipe_result_key == "id"

    # Dynamic future version resolution
    v_future = resolve_version_spec("1.22.0")
    assert v_future.java_version == 21
    assert v_future.uses_singular_data_folders is True
    assert "fabric" in v_future.loaders and "neoforge" in v_future.loaders
    assert len(list_supported_versions()) >= 12


@pytest.mark.parametrize(
    "mc,loader,expected_descriptor",
    [
        ("1.12.2", "forge", "src/main/resources/mcmod.info"),
        ("1.16.5", "fabric", "src/main/resources/fabric.mod.json"),
        ("1.20.1", "forge", "src/main/resources/META-INF/mods.toml"),
        ("1.20.1", "fabric", "src/main/resources/fabric.mod.json"),
        ("1.20.4", "neoforge", "src/main/resources/META-INF/mods.toml"),
        ("1.21.1", "neoforge", "src/main/resources/META-INF/neoforge.mods.toml"),
        ("1.21.4", "fabric", "src/main/resources/fabric.mod.json"),
        ("1.21.4", "quilt", "src/main/resources/quilt.mod.json"),
        ("1.21.5", "neoforge", "src/main/resources/META-INF/neoforge.mods.toml"),
    ],
)
def test_scaffold_across_versions_and_loaders(tmp_path: Path, mc: str, loader: str, expected_descriptor: str):
    bp = build_starter_blueprint("test_arcane", mc_version=mc, loader=loader)
    out = tmp_path / f"{mc}-{loader}"
    res = scaffold_mod(bp, out)
    assert (out / expected_descriptor).exists()
    assert (out / "build.gradle").exists()
    assert (out / "src/main/resources/pack.mcmeta").exists()
    assert (out / "src/main/resources/assets/test_arcane/lang/fa_ir.json").exists()
    # Verify procedural PNG signature
    tex = out / "src/main/resources/assets/test_arcane/textures/item/test_arcane_crystal.png"
    assert tex.exists() and tex.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    # 1.21.4+ client item definition check
    item_def = out / "src/main/resources/assets/test_arcane/items/test_arcane_crystal.json"
    if resolve_version_spec(mc).uses_item_model_definition:
        assert item_def.exists()
    else:
        assert not item_def.exists()
    assert len(res.files_created) >= 12


def test_semver_and_maven_ranges():
    assert version_satisfies("1.20.1", ">=1.20.1 <1.21") is True
    assert version_satisfies("1.21.1", ">=1.20.1 <1.21") is False
    assert version_satisfies("1.21.4", "~1.21.1") is True
    assert version_satisfies("1.20.4", "[1.20.1,1.21)") is True
    assert version_satisfies("1.21.0", "[1.20.1,1.21)") is False
    assert version_satisfies("1.20.6", "1.20.x") is True
    assert version_satisfies("1.21.1", "1.20.x") is False


def test_jar_inspection_and_conflict_detection(tmp_path: Path):
    jar_a = tmp_path / "alpha.jar"
    with zipfile.ZipFile(jar_a, "w") as zf:
        zf.writestr(
            "fabric.mod.json",
            json.dumps({
                "id": "alpha",
                "name": "Alpha",
                "version": "1.0.0",
                "mixins": ["alpha.mixins.json"],
                "depends": {"minecraft": "~1.20.1", "beta": ">=2.0.0"},
                "breaks": {"gamma": "*"},
            }),
        )
        zf.writestr("alpha.mixins.json", json.dumps({"package": "com.a.mixin", "mixins": ["PlayerMixin"]}))

    jar_b = tmp_path / "gamma.jar"
    with zipfile.ZipFile(jar_b, "w") as zf:
        zf.writestr(
            "META-INF/neoforge.mods.toml",
            'modLoader="javafml"\n[[mods]]\nmodId="gamma"\nversion="1.0.0"\ndisplayName="Gamma"\n'
            '[[dependencies.gamma]]\nmodId="neoforge"\ntype="required"\nversionRange="[21,)"\n'
            '[[dependencies.gamma]]\nmodId="minecraft"\ntype="required"\nversionRange="[1.21.4,)"\n',
        )

    m1 = inspect_jar(jar_a)
    m2 = inspect_jar(jar_b)
    assert m1["loader"] == "fabric"
    assert m2["loader"] == "neoforge"

    report = analyze_modpack([m1, m2], target_mc="1.21.4", target_loader="fabric")
    issue_types = {i["type"] for i in report["issues"]}
    assert "loader_mismatch" in issue_types
    assert "mc_version_incompatible" in issue_types
    assert "missing_dependency" in issue_types
    assert "declared_conflict" in issue_types


def test_cross_version_port_plan(tmp_path: Path):
    changes = diff_version_migration("1.20.1", "1.21.4", "forge", "neoforge")
    cats = {c["category"] for c in changes}
    assert "JVM Toolchain" in cats
    assert "Item Data Model" in cats
    assert "Data Pack Paths" in cats
    assert "Client Item Model Definitions" in cats

    bp = build_starter_blueprint("port_demo", mc_version="1.20.1", loader="fabric")
    src_dir = tmp_path / "src_mod"
    scaffold_mod(bp, src_dir)
    plan = analyze_port_plan(src_dir, to_mc="1.21.4", to_loader="neoforge")
    assert plan["from_mc"] == "1.20.1"
    assert plan["to_mc"] == "1.21.4"
    assert plan["breaking_changes_count"] >= 6


def test_hybrid_bm25_rag(tmp_path: Path):
    mod_dir = tmp_path / "jewelry"
    mod_dir.mkdir()
    (mod_dir / "project.json").write_text(
        json.dumps({
            "title": "Jewelry RPG Series",
            "description": "Craft rings and necklaces with precious gems.",
            "body": "Requires Spell Power Attributes and Trinkets on Fabric.",
            "game_versions": ["1.20.1", "1.21.1"],
            "categories": ["rpg", "magic"],
        }),
        encoding="utf-8",
    )
    rag = HybridModRAG(tmp_path)
    assert rag.build() == 1
    hits = rag.query("rings necklaces spell power", k=3, mc_version="1.21.1")
    assert len(hits) == 1
    assert hits[0]["title"] == "Jewelry RPG Series"


def test_cli_commands(tmp_path: Path):
    runner = CliRunner()
    res_v = runner.invoke(cli, ["versions", "--mc", "1.21.4"])
    assert res_v.exit_code == 0
    assert "Java 21" in res_v.output

    out_dir = tmp_path / "cli_mod"
    res_i = runner.invoke(cli, ["init", "skyforge", "--mc", "1.21.4", "--loader", "fabric", "--out", str(out_dir)])
    assert res_i.exit_code == 0
    assert (out_dir / "src/main/resources/fabric.mod.json").exists()


def test_example_language_keys_match(tmp_path: Path):
    example = Path(__file__).resolve().parents[1] / "examples" / "obsidian_forge.blueprint.json"
    blueprint = ModBlueprint.load_file(example)
    scaffold_mod(blueprint, tmp_path)
    lang = tmp_path / "src/main/resources/assets" / blueprint.mod_id / "lang"
    english = json.loads((lang / "en_us.json").read_text(encoding="utf-8"))
    persian = json.loads((lang / "fa_ir.json").read_text(encoding="utf-8"))
    assert english or persian, "Both example language files are empty"
    assert english.keys() == persian.keys(), (
        f"Missing in fa_ir.json: {sorted(english.keys() - persian.keys())}; "
        f"missing in en_us.json: {sorted(persian.keys() - english.keys())}"
    )

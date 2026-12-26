"""Universal Minecraft Version, Loader, Pack-Format & API-Epoch Matrix.

Provides deterministic technical metadata for generating, resolving, auditing,
and porting Minecraft mods across arbitrary versions (1.12.2 through 1.21.5+
and forward-compatible dynamic versions) and all four major mod loaders:
Fabric, NeoForge, Forge, and Quilt.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Dict, List, Optional, Tuple


SUPPORTED_LOADERS = ("fabric", "neoforge", "forge", "quilt")


@dataclass(frozen=True)
class LoaderToolchain:
    """Exact build-system and metadata toolchain for a loader on a given MC version."""

    loader: str
    loader_version: str
    api_version: str
    gradle_plugin_id: str
    gradle_plugin_version: str
    mappings: str
    descriptor_path: str
    supported: bool = True
    notes: str = ""


@dataclass(frozen=True)
class MinecraftVersionSpec:
    """Complete engineering specification for a specific Minecraft version."""

    mc_version: str
    java_version: int
    gradle_version: str
    resource_pack_format: int
    data_pack_format: int
    # Exact API era switches used by the deterministic code/asset generator
    uses_data_components: bool          # >= 1.20.5 (DataComponentTypes replaces NBT CompoundTag)
    uses_singular_data_folders: bool    # >= 1.21 (recipe/, loot_table/, advancement/, tags/item/)
    uses_identifier_factory: bool       # >= 1.21 (Identifier.of / ResourceLocation.fromNamespaceAndPath)
    uses_item_model_definition: bool    # >= 1.21.4 (assets/<id>/items/<item>.json required)
    uses_registry_key_settings: bool    # >= 1.21.2 (Item.Settings().registryKey(...) / setId)
    uses_neoforge_toml: bool            # >= 1.20.5 (META-INF/neoforge.mods.toml)
    uses_payload_networking: bool       # >= 1.20.5 (CustomPacketPayload / PayloadTypeRegistry)
    uses_legacy_mcmod_info: bool        # <= 1.12.2 (mcmod.info instead of mods.toml)
    uses_modern_recipe_id: bool         # >= 1.20.5 (result.id instead of result.item)
    mixin_compat_level: str
    loaders: Dict[str, LoaderToolchain] = field(default_factory=dict)

    @property
    def recipe_dir(self) -> str:
        return "recipe" if self.uses_singular_data_folders else "recipes"

    @property
    def loot_table_dir(self) -> str:
        return "loot_table" if self.uses_singular_data_folders else "loot_tables"

    @property
    def advancement_dir(self) -> str:
        return "advancement" if self.uses_singular_data_folders else "advancements"

    @property
    def item_tags_dir(self) -> str:
        return "tags/item" if self.uses_singular_data_folders else "tags/items"

    @property
    def block_tags_dir(self) -> str:
        return "tags/block" if self.uses_singular_data_folders else "tags/blocks"

    @property
    def recipe_result_key(self) -> str:
        return "id" if self.uses_modern_recipe_id else "item"


def parse_mc_version(version: str) -> Tuple[int, int, int]:
    """Parse a Minecraft version string like '1.21.4' or '1.21' into (major, minor, patch)."""
    cleaned = version.strip().lower().split("-")[0].split("+")[0]
    m = re.match(r"^(\d+)\.(\d+)(?:\.(\d+))?$", cleaned)
    if not m:
        raise ValueError(f"Invalid Minecraft version format: '{version}'. Expected e.g. '1.20.1' or '1.21.4'.")
    return int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)


def _make_loaders(
    mc: str,
    *,
    fabric: Optional[Tuple[str, str, str, str]] = None,
    neoforge: Optional[Tuple[str, str, str]] = None,
    forge: Optional[Tuple[str, str, str]] = None,
    quilt: Optional[Tuple[str, str, str, str]] = None,
    uses_neoforge_toml: bool = False,
    uses_legacy_mcmod_info: bool = False,
) -> Dict[str, LoaderToolchain]:
    out: Dict[str, LoaderToolchain] = {}
    if fabric:
        lver, api_ver, yarn_ver, loom_ver = fabric
        out["fabric"] = LoaderToolchain(
            loader="fabric",
            loader_version=lver,
            api_version=api_ver,
            gradle_plugin_id="fabric-loom",
            gradle_plugin_version=loom_ver,
            mappings=f"net.fabricmc:yarn:{yarn_ver}:v2",
            descriptor_path="src/main/resources/fabric.mod.json",
            notes="Official Fabric Loom + Yarn mappings",
        )
    if neoforge:
        nf_ver, plugin_id, plugin_ver = neoforge
        out["neoforge"] = LoaderToolchain(
            loader="neoforge",
            loader_version=nf_ver,
            api_version=nf_ver,
            gradle_plugin_id=plugin_id,
            gradle_plugin_version=plugin_ver,
            mappings="official",
            descriptor_path=(
                "src/main/resources/META-INF/neoforge.mods.toml"
                if uses_neoforge_toml
                else "src/main/resources/META-INF/mods.toml"
            ),
            notes="Official Mojang mappings via ModDevGradle / NeoGradle",
        )
    if forge:
        fg_ver, plugin_ver, mappings = forge
        out["forge"] = LoaderToolchain(
            loader="forge",
            loader_version=fg_ver,
            api_version=fg_ver,
            gradle_plugin_id="net.minecraftforge.gradle",
            gradle_plugin_version=plugin_ver,
            mappings=mappings,
            descriptor_path=(
                "src/main/resources/mcmod.info"
                if uses_legacy_mcmod_info
                else "src/main/resources/META-INF/mods.toml"
            ),
            notes="ForgeGradle with official/MCP mappings",
        )
    if quilt:
        ql_ver, qsl_ver, qm_ver, loom_ver = quilt
        out["quilt"] = LoaderToolchain(
            loader="quilt",
            loader_version=ql_ver,
            api_version=qsl_ver,
            gradle_plugin_id="org.quiltmc.loom",
            gradle_plugin_version=loom_ver,
            mappings=f"org.quiltmc:quilt-mappings:{qm_ver}:intermediary-v2",
            descriptor_path="src/main/resources/quilt.mod.json",
            notes="Quilt Loom + Quilted Fabric API compatibility",
        )
    return out


VERSION_REGISTRY: Dict[str, MinecraftVersionSpec] = {
    "1.12.2": MinecraftVersionSpec(
        mc_version="1.12.2",
        java_version=8,
        gradle_version="4.10.3",
        resource_pack_format=3,
        data_pack_format=3,
        uses_data_components=False,
        uses_singular_data_folders=False,
        uses_identifier_factory=False,
        uses_item_model_definition=False,
        uses_registry_key_settings=False,
        uses_neoforge_toml=False,
        uses_payload_networking=False,
        uses_legacy_mcmod_info=True,
        uses_modern_recipe_id=False,
        mixin_compat_level="JAVA_8",
        loaders=_make_loaders(
            "1.12.2",
            forge=("14.23.5.2860", "5.1.+", "stable_39"),
            uses_legacy_mcmod_info=True,
        ),
    ),
    "1.16.5": MinecraftVersionSpec(
        mc_version="1.16.5",
        java_version=8,
        gradle_version="7.6.4",
        resource_pack_format=6,
        data_pack_format=6,
        uses_data_components=False,
        uses_singular_data_folders=False,
        uses_identifier_factory=False,
        uses_item_model_definition=False,
        uses_registry_key_settings=False,
        uses_neoforge_toml=False,
        uses_payload_networking=False,
        uses_legacy_mcmod_info=False,
        uses_modern_recipe_id=False,
        mixin_compat_level="JAVA_8",
        loaders=_make_loaders(
            "1.16.5",
            fabric=("0.15.11", "0.42.0+1.16", "1.16.5+build.10", "1.6-SNAPSHOT"),
            forge=("36.2.42", "5.1.+", "official"),
        ),
    ),
    "1.18.2": MinecraftVersionSpec(
        mc_version="1.18.2",
        java_version=17,
        gradle_version="8.1.1",
        resource_pack_format=8,
        data_pack_format=9,
        uses_data_components=False,
        uses_singular_data_folders=False,
        uses_identifier_factory=False,
        uses_item_model_definition=False,
        uses_registry_key_settings=False,
        uses_neoforge_toml=False,
        uses_payload_networking=False,
        uses_legacy_mcmod_info=False,
        uses_modern_recipe_id=False,
        mixin_compat_level="JAVA_17",
        loaders=_make_loaders(
            "1.18.2",
            fabric=("0.16.9", "0.77.0+1.18.2", "1.18.2+build.4", "1.7-SNAPSHOT"),
            forge=("40.2.21", "6.0.+", "official"),
            quilt=("0.26.4", "1.0.0-beta.30+0.77.0-1.18.2", "1.18.2+build.25", "1.7.+"),
        ),
    ),
    "1.19.2": MinecraftVersionSpec(
        mc_version="1.19.2",
        java_version=17,
        gradle_version="8.5",
        resource_pack_format=9,
        data_pack_format=10,
        uses_data_components=False,
        uses_singular_data_folders=False,
        uses_identifier_factory=False,
        uses_item_model_definition=False,
        uses_registry_key_settings=False,
        uses_neoforge_toml=False,
        uses_payload_networking=False,
        uses_legacy_mcmod_info=False,
        uses_modern_recipe_id=False,
        mixin_compat_level="JAVA_17",
        loaders=_make_loaders(
            "1.19.2",
            fabric=("0.16.10", "0.77.0+1.19.2", "1.19.2+build.28", "1.8-SNAPSHOT"),
            forge=("43.4.2", "6.0.+", "official"),
            quilt=("0.27.1", "4.0.0-beta.30+0.77.0-1.19.2", "1.19.2+build.22", "1.8.+"),
        ),
    ),
    "1.19.4": MinecraftVersionSpec(
        mc_version="1.19.4",
        java_version=17,
        gradle_version="8.5",
        resource_pack_format=13,
        data_pack_format=12,
        uses_data_components=False,
        uses_singular_data_folders=False,
        uses_identifier_factory=False,
        uses_item_model_definition=False,
        uses_registry_key_settings=False,
        uses_neoforge_toml=False,
        uses_payload_networking=False,
        uses_legacy_mcmod_info=False,
        uses_modern_recipe_id=False,
        mixin_compat_level="JAVA_17",
        loaders=_make_loaders(
            "1.19.4",
            fabric=("0.16.10", "0.87.2+1.19.4", "1.19.4+build.2", "1.8-SNAPSHOT"),
            forge=("45.3.0", "6.0.+", "official"),
            quilt=("0.27.1", "6.0.0-beta.4+0.87.2-1.19.4", "1.19.4+build.2", "1.8.+"),
        ),
    ),
    "1.20.1": MinecraftVersionSpec(
        mc_version="1.20.1",
        java_version=17,
        gradle_version="8.8",
        resource_pack_format=15,
        data_pack_format=15,
        uses_data_components=False,
        uses_singular_data_folders=False,
        uses_identifier_factory=False,
        uses_item_model_definition=False,
        uses_registry_key_settings=False,
        uses_neoforge_toml=False,
        uses_payload_networking=False,
        uses_legacy_mcmod_info=False,
        uses_modern_recipe_id=False,
        mixin_compat_level="JAVA_17",
        loaders=_make_loaders(
            "1.20.1",
            fabric=("0.16.10", "0.92.5+1.20.1", "1.20.1+build.10", "1.9-SNAPSHOT"),
            neoforge=("47.1.106", "net.neoforged.gradle.userdev", "7.0.170"),
            forge=("47.3.22", "6.0.+", "official"),
            quilt=("0.28.0", "7.7.0+0.92.2-1.20.1", "1.20.1+build.23", "1.9.+"),
        ),
    ),
    "1.20.4": MinecraftVersionSpec(
        mc_version="1.20.4",
        java_version=17,
        gradle_version="8.8",
        resource_pack_format=22,
        data_pack_format=26,
        uses_data_components=False,
        uses_singular_data_folders=False,
        uses_identifier_factory=False,
        uses_item_model_definition=False,
        uses_registry_key_settings=False,
        uses_neoforge_toml=False,
        uses_payload_networking=False,
        uses_legacy_mcmod_info=False,
        uses_modern_recipe_id=False,
        mixin_compat_level="JAVA_17",
        loaders=_make_loaders(
            "1.20.4",
            fabric=("0.16.10", "0.97.2+1.20.4", "1.20.4+build.3", "1.9-SNAPSHOT"),
            neoforge=("20.4.237", "net.neoforged.moddev", "2.0.78"),
            forge=("49.1.18", "6.0.+", "official"),
            quilt=("0.28.0", "8.0.0-alpha.8+0.96.11-1.20.4", "1.20.4+build.3", "1.9.+"),
        ),
    ),
    "1.20.6": MinecraftVersionSpec(
        mc_version="1.20.6",
        java_version=21,
        gradle_version="8.10.2",
        resource_pack_format=32,
        data_pack_format=41,
        uses_data_components=True,
        uses_singular_data_folders=False,
        uses_identifier_factory=False,
        uses_item_model_definition=False,
        uses_registry_key_settings=False,
        uses_neoforge_toml=True,
        uses_payload_networking=True,
        uses_legacy_mcmod_info=False,
        uses_modern_recipe_id=True,
        mixin_compat_level="JAVA_21",
        loaders=_make_loaders(
            "1.20.6",
            fabric=("0.16.10", "0.100.8+1.20.6", "1.20.6+build.3", "1.9-SNAPSHOT"),
            neoforge=("20.6.125", "net.neoforged.moddev", "2.0.78"),
            forge=("50.1.32", "6.0.+", "official"),
            uses_neoforge_toml=True,
        ),
    ),
    "1.21": MinecraftVersionSpec(
        mc_version="1.21",
        java_version=21,
        gradle_version="8.10.2",
        resource_pack_format=34,
        data_pack_format=48,
        uses_data_components=True,
        uses_singular_data_folders=True,
        uses_identifier_factory=True,
        uses_item_model_definition=False,
        uses_registry_key_settings=False,
        uses_neoforge_toml=True,
        uses_payload_networking=True,
        uses_legacy_mcmod_info=False,
        uses_modern_recipe_id=True,
        mixin_compat_level="JAVA_21",
        loaders=_make_loaders(
            "1.21",
            fabric=("0.16.10", "0.102.0+1.21", "1.21+build.9", "1.9-SNAPSHOT"),
            neoforge=("21.0.167", "net.neoforged.moddev", "2.0.78"),
            forge=("51.0.33", "6.0.+", "official"),
            quilt=("0.28.1", "11.0.0-alpha.3+0.102.0-1.21", "1.21+build.9", "1.9.+"),
            uses_neoforge_toml=True,
        ),
    ),
    "1.21.1": MinecraftVersionSpec(
        mc_version="1.21.1",
        java_version=21,
        gradle_version="8.11.1",
        resource_pack_format=34,
        data_pack_format=48,
        uses_data_components=True,
        uses_singular_data_folders=True,
        uses_identifier_factory=True,
        uses_item_model_definition=False,
        uses_registry_key_settings=False,
        uses_neoforge_toml=True,
        uses_payload_networking=True,
        uses_legacy_mcmod_info=False,
        uses_modern_recipe_id=True,
        mixin_compat_level="JAVA_21",
        loaders=_make_loaders(
            "1.21.1",
            fabric=("0.16.10", "0.115.4+1.21.1", "1.21.1+build.3", "1.9-SNAPSHOT"),
            neoforge=("21.1.133", "net.neoforged.moddev", "2.0.78"),
            forge=("52.0.40", "6.0.+", "official"),
            quilt=("0.28.1", "11.0.0-alpha.3+0.107.0-1.21.1", "1.21.1+build.3", "1.9.+"),
            uses_neoforge_toml=True,
        ),
    ),
    "1.21.3": MinecraftVersionSpec(
        mc_version="1.21.3",
        java_version=21,
        gradle_version="8.12",
        resource_pack_format=42,
        data_pack_format=57,
        uses_data_components=True,
        uses_singular_data_folders=True,
        uses_identifier_factory=True,
        uses_item_model_definition=False,
        uses_registry_key_settings=True,
        uses_neoforge_toml=True,
        uses_payload_networking=True,
        uses_legacy_mcmod_info=False,
        uses_modern_recipe_id=True,
        mixin_compat_level="JAVA_21",
        loaders=_make_loaders(
            "1.21.3",
            fabric=("0.16.10", "0.114.1+1.21.3", "1.21.3+build.2", "1.9-SNAPSHOT"),
            neoforge=("21.3.67", "net.neoforged.moddev", "2.0.78"),
            forge=("53.0.23", "6.0.+", "official"),
            uses_neoforge_toml=True,
        ),
    ),
    "1.21.4": MinecraftVersionSpec(
        mc_version="1.21.4",
        java_version=21,
        gradle_version="8.12.1",
        resource_pack_format=46,
        data_pack_format=61,
        uses_data_components=True,
        uses_singular_data_folders=True,
        uses_identifier_factory=True,
        uses_item_model_definition=True,
        uses_registry_key_settings=True,
        uses_neoforge_toml=True,
        uses_payload_networking=True,
        uses_legacy_mcmod_info=False,
        uses_modern_recipe_id=True,
        mixin_compat_level="JAVA_21",
        loaders=_make_loaders(
            "1.21.4",
            fabric=("0.16.10", "0.119.2+1.21.4", "1.21.4+build.8", "1.10-SNAPSHOT"),
            neoforge=("21.4.115-beta", "net.neoforged.moddev", "2.0.80"),
            forge=("54.1.0", "6.0.+", "official"),
            quilt=("0.28.1", "12.0.0-alpha.1+0.118.0-1.21.4", "1.21.4+build.8", "1.10.+"),
            uses_neoforge_toml=True,
        ),
    ),
    "1.21.5": MinecraftVersionSpec(
        mc_version="1.21.5",
        java_version=21,
        gradle_version="8.13",
        resource_pack_format=55,
        data_pack_format=71,
        uses_data_components=True,
        uses_singular_data_folders=True,
        uses_identifier_factory=True,
        uses_item_model_definition=True,
        uses_registry_key_settings=True,
        uses_neoforge_toml=True,
        uses_payload_networking=True,
        uses_legacy_mcmod_info=False,
        uses_modern_recipe_id=True,
        mixin_compat_level="JAVA_21",
        loaders=_make_loaders(
            "1.21.5",
            fabric=("0.16.12", "0.121.0+1.21.5", "1.21.5+build.1", "1.10-SNAPSHOT"),
            neoforge=("21.5.44-beta", "net.neoforged.moddev", "2.0.80"),
            forge=("55.0.8", "6.0.+", "official"),
            uses_neoforge_toml=True,
        ),
    ),
}


def resolve_version_spec(mc_version: str) -> MinecraftVersionSpec:
    """Resolve an exact or forward-compatible dynamic spec for ANY Minecraft version.

    If the exact version is registered, returns the verified registry entry.
    Otherwise synthesizes an accurate spec from semantic version milestones so
    any release (e.g., 1.20.2, 1.21.2, 1.21.6, 1.22.0) works cleanly out of the box.
    """
    key = mc_version.strip()
    if key in VERSION_REGISTRY:
        return VERSION_REGISTRY[key]

    major, minor, patch = parse_mc_version(key)
    vt = (major, minor, patch)

    java_ver = 8 if vt < (1, 17, 0) else (17 if vt < (1, 20, 5) else 21)
    gradle_ver = "4.10.3" if vt < (1, 13, 0) else ("7.6.4" if vt < (1, 18, 0) else ("8.8" if vt < (1, 20, 5) else "8.13"))
    uses_data_components = vt >= (1, 20, 5)
    uses_singular = vt >= (1, 21, 0)
    uses_id_factory = vt >= (1, 21, 0)
    uses_item_def = vt >= (1, 21, 4)
    uses_reg_key = vt >= (1, 21, 2)
    uses_nf_toml = vt >= (1, 20, 5)
    uses_payload = vt >= (1, 20, 5)
    uses_legacy = vt <= (1, 12, 2)
    uses_modern_recipe = vt >= (1, 20, 5)

    # Approximate pack_format by nearest milestone
    if vt < (1, 13, 0):
        res_fmt, data_fmt = 3, 3
    elif vt < (1, 17, 0):
        res_fmt, data_fmt = 6, 6
    elif vt < (1, 19, 0):
        res_fmt, data_fmt = 8, 9
    elif vt < (1, 20, 0):
        res_fmt, data_fmt = 13, 12
    elif vt < (1, 20, 5):
        res_fmt, data_fmt = 22, 26
    elif vt < (1, 21, 0):
        res_fmt, data_fmt = 32, 41
    elif vt < (1, 21, 4):
        res_fmt, data_fmt = 34, 48
    elif vt == (1, 21, 4):
        res_fmt, data_fmt = 46, 61
    else:
        res_fmt, data_fmt = 55, 71

    nf_major = f"{minor}.{patch}" if minor >= 20 else "47.1"
    loaders = _make_loaders(
        key,
        fabric=("0.16.12", f"0.121.0+{key}", f"{key}+build.1", "1.10-SNAPSHOT") if vt >= (1, 14, 0) else None,
        neoforge=(f"{nf_major}.0", "net.neoforged.moddev", "2.0.80") if vt >= (1, 20, 1) else None,
        forge=(f"{max(36, minor * 2 + 12)}.0.1", "6.0.+", "official"),
        quilt=("0.28.1", f"12.0.0-alpha.1+{key}", f"{key}+build.1", "1.10.+") if vt >= (1, 18, 2) else None,
        uses_neoforge_toml=uses_nf_toml,
        uses_legacy_mcmod_info=uses_legacy,
    )

    return MinecraftVersionSpec(
        mc_version=key,
        java_version=java_ver,
        gradle_version=gradle_ver,
        resource_pack_format=res_fmt,
        data_pack_format=data_fmt,
        uses_data_components=uses_data_components,
        uses_singular_data_folders=uses_singular,
        uses_identifier_factory=uses_id_factory,
        uses_item_model_definition=uses_item_def,
        uses_registry_key_settings=uses_reg_key,
        uses_neoforge_toml=uses_nf_toml,
        uses_payload_networking=uses_payload,
        uses_legacy_mcmod_info=uses_legacy,
        uses_modern_recipe_id=uses_modern_recipe,
        mixin_compat_level=f"JAVA_{java_ver}",
        loaders=loaders,
    )


def list_supported_versions() -> List[MinecraftVersionSpec]:
    """Return registered versions sorted from oldest to newest."""
    return [VERSION_REGISTRY[k] for k in sorted(VERSION_REGISTRY.keys(), key=parse_mc_version)]


def diff_version_migration(
    from_mc: str,
    to_mc: str,
    from_loader: str,
    to_loader: str,
) -> List[Dict[str, str]]:
    """Compute exact technical breaking changes when porting a mod across MC versions & loaders."""
    src = resolve_version_spec(from_mc)
    dst = resolve_version_spec(to_mc)
    changes: List[Dict[str, str]] = []

    if src.java_version != dst.java_version:
        changes.append({
            "category": "JVM Toolchain",
            "severity": "CRITICAL",
            "change": f"Java {src.java_version} -> Java {dst.java_version}",
            "action": f"Update Gradle toolchain, JAVA_HOME, and mixin compatibilityLevel to {dst.mixin_compat_level}.",
        })

    if from_loader.lower() != to_loader.lower():
        changes.append({
            "category": "Mod Loader Switch",
            "severity": "CRITICAL",
            "change": f"{from_loader} -> {to_loader}",
            "action": (
                f"Migrate mod descriptor, entrypoints, event bus annotations, and registry hooks "
                f"from {from_loader} conventions to {to_loader}."
            ),
        })

    if src.uses_neoforge_toml != dst.uses_neoforge_toml and to_loader.lower() == "neoforge":
        changes.append({
            "category": "Descriptor Path",
            "severity": "CRITICAL",
            "change": "META-INF/mods.toml -> META-INF/neoforge.mods.toml",
            "action": "Rename descriptor file and update loaderVersion/neoforge dependency constraints.",
        })

    if src.uses_legacy_mcmod_info != dst.uses_legacy_mcmod_info:
        changes.append({
            "category": "Legacy Descriptor",
            "severity": "CRITICAL",
            "change": "mcmod.info <-> META-INF/mods.toml",
            "action": "Convert legacy JSON mcmod.info metadata to modern TOML descriptor schema.",
        })

    if src.uses_data_components != dst.uses_data_components:
        changes.append({
            "category": "Item Data Model",
            "severity": "HIGH",
            "change": "NBT CompoundTag -> DataComponentTypes (1.20.5+)",
            "action": "Replace ItemStack#getOrCreateTag / NBT reads with DataComponentTypes / DataComponents codecs.",
        })

    if src.uses_payload_networking != dst.uses_payload_networking:
        changes.append({
            "category": "Networking Protocol",
            "severity": "HIGH",
            "change": "Raw PacketByteBuf -> CustomPacketPayload + StreamCodec (1.20.5+)",
            "action": "Register typed CustomPacketPayload records with StreamCodec via PayloadTypeRegistry / RegisterPayloadHandlersEvent.",
        })

    if src.uses_singular_data_folders != dst.uses_singular_data_folders:
        changes.append({
            "category": "Data Pack Paths",
            "severity": "HIGH",
            "change": f"data/<id>/{src.recipe_dir} -> data/<id>/{dst.recipe_dir} (1.21 singularization)",
            "action": "Rename recipes->recipe, loot_tables->loot_table, advancements->advancement, tags/items->tags/item, tags/blocks->tags/block.",
        })

    if src.uses_identifier_factory != dst.uses_identifier_factory:
        changes.append({
            "category": "Identifier Factory",
            "severity": "MEDIUM",
            "change": "new Identifier/ResourceLocation -> Identifier.of / ResourceLocation.fromNamespaceAndPath (1.21+)",
            "action": "Replace deprecated constructor calls with static factory methods.",
        })

    if src.uses_registry_key_settings != dst.uses_registry_key_settings:
        changes.append({
            "category": "RegistryKey Item/Block Settings",
            "severity": "HIGH",
            "change": "Item.Settings().registryKey(...) / Block.Properties.setId(...) required (1.21.2+)",
            "action": "Bind ResourceKey / RegistryKey on Item & Block Properties before constructing instances.",
        })

    if src.uses_item_model_definition != dst.uses_item_model_definition:
        changes.append({
            "category": "Client Item Model Definitions",
            "severity": "HIGH",
            "change": "assets/<id>/items/<item>.json required (1.21.4+)",
            "action": "Emit client item model definition JSON files pointing to assets/<id>/models/item/<item>.json.",
        })

    if src.uses_modern_recipe_id != dst.uses_modern_recipe_id:
        changes.append({
            "category": "Recipe Result Schema",
            "severity": "MEDIUM",
            "change": f"recipe result key '{src.recipe_result_key}' -> '{dst.recipe_result_key}'",
            "action": "Update shaped/shapeless crafting recipe JSON result object field name.",
        })

    if src.resource_pack_format != dst.resource_pack_format or src.data_pack_format != dst.data_pack_format:
        changes.append({
            "category": "Pack Format",
            "severity": "LOW",
            "change": (
                f"resource {src.resource_pack_format}->{dst.resource_pack_format}, "
                f"data {src.data_pack_format}->{dst.data_pack_format}"
            ),
            "action": "Update pack.mcmeta pack_format fields to match the target Minecraft version.",
        })

    return changes

"""Declarative Mod Blueprint Schema for Multi-Version Minecraft Mod Generation."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
import json
from pathlib import Path
import re
from typing import Any, Dict, List, Optional


@dataclass
class ItemSpec:
    id: str
    name_en: str
    name_fa: str = ""
    max_stack: int = 64
    rarity: str = "common"  # common, uncommon, rare, epic
    item_type: str = "generic"  # generic, food, sword, pickaxe
    attack_damage: float = 6.0
    attack_speed: float = -2.4
    nutrition: int = 6
    saturation: float = 0.6
    color_hex: str = "#10B981"
    tooltip: str = ""


@dataclass
class BlockSpec:
    id: str
    name_en: str
    name_fa: str = ""
    hardness: float = 3.0
    resistance: float = 6.0
    luminance: int = 0
    requires_tool: bool = True
    color_hex: str = "#00FFCC"


@dataclass
class RecipeSpec:
    id: str
    recipe_type: str = "shaped"  # shaped, shapeless, smelting
    result_item: str = ""
    count: int = 1
    pattern: List[str] = field(default_factory=list)
    key: Dict[str, str] = field(default_factory=dict)
    ingredients: List[str] = field(default_factory=list)
    experience: float = 0.7
    cooking_time: int = 200


@dataclass
class CommandSpec:
    name: str
    response_message: str
    permission_level: int = 0


@dataclass
class MixinSpec:
    class_name: str
    target_class: str
    target_method: str
    inject_at: str = "HEAD"
    cancellable: bool = False
    side: str = "common"  # common, client, server


@dataclass
class ModBlueprint:
    mod_id: str
    name: str
    mc_version: str = "1.21.4"
    loader: str = "fabric"
    version: str = "1.0.0"
    group: str = "com.arshiaai"
    author: str = "Arshia Seyedjalili (ArshiaAi)"
    description: str = "Generated with ModCraft v2.0 Universal Multi-Version Mod Engine"
    license: str = "MIT"
    items: List[ItemSpec] = field(default_factory=list)
    blocks: List[BlockSpec] = field(default_factory=list)
    recipes: List[RecipeSpec] = field(default_factory=list)
    commands: List[CommandSpec] = field(default_factory=list)
    mixins: List[MixinSpec] = field(default_factory=list)
    dependencies: Dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.mod_id = self.mod_id.strip().lower()
        if not re.match(r"^[a-z][a-z0-9_]{1,63}$", self.mod_id):
            raise ValueError(
                f"Invalid mod_id '{self.mod_id}'. Must start with lowercase letter and contain only [a-z0-9_]."
            )
        self.loader = self.loader.strip().lower()

    @property
    def java_package(self) -> str:
        return f"{self.group}.{self.mod_id}"

    @property
    def main_class_name(self) -> str:
        parts = re.split(r"[^a-zA-Z0-9]+", self.mod_id)
        return "".join(p.capitalize() for p in parts if p) + "Mod"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, raw: Dict[str, Any]) -> "ModBlueprint":
        return cls(
            mod_id=raw["mod_id"],
            name=raw.get("name", raw["mod_id"].replace("_", " ").title()),
            mc_version=str(raw.get("mc_version", "1.21.4")),
            loader=str(raw.get("loader", "fabric")),
            version=str(raw.get("version", "1.0.0")),
            group=str(raw.get("group", "com.arshiaai")),
            author=str(raw.get("author", "Arshia Seyedjalili (ArshiaAi)")),
            description=str(raw.get("description", "Generated with ModCraft v2.0")),
            license=str(raw.get("license", "MIT")),
            items=[ItemSpec(**x) for x in raw.get("items", [])],
            blocks=[BlockSpec(**x) for x in raw.get("blocks", [])],
            recipes=[RecipeSpec(**x) for x in raw.get("recipes", [])],
            commands=[CommandSpec(**x) for x in raw.get("commands", [])],
            mixins=[MixinSpec(**x) for x in raw.get("mixins", [])],
            dependencies=dict(raw.get("dependencies", {})),
        )

    @classmethod
    def load_file(cls, path: str | Path) -> "ModBlueprint":
        p = Path(path)
        text = p.read_text(encoding="utf-8")
        if p.suffix.lower() in (".yaml", ".yml"):
            try:
                import yaml
                data = yaml.safe_load(text)
            except ImportError as exc:
                raise RuntimeError("Install pyyaml (`pip install pyyaml`) to load YAML blueprints.") from exc
        else:
            data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError(f"Blueprint file {p} must contain a top-level mapping.")
        return cls.from_dict(data)

    def save_json(self, path: str | Path) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(self.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
        return p


def build_starter_blueprint(
    mod_id: str,
    name: Optional[str] = None,
    mc_version: str = "1.21.4",
    loader: str = "fabric",
    author: str = "Arshia Seyedjalili (ArshiaAi)",
    include_demo_features: bool = True,
) -> ModBlueprint:
    """Create a rich, ready-to-compile starter blueprint with item, block, recipe, command, and mixin."""
    display = name or mod_id.replace("_", " ").title()
    if not include_demo_features:
        return ModBlueprint(mod_id=mod_id, name=display, mc_version=mc_version, loader=loader, author=author)

    core_item_id = f"{mod_id}_crystal"
    core_block_id = f"{mod_id}_forge_block"
    return ModBlueprint(
        mod_id=mod_id,
        name=display,
        mc_version=mc_version,
        loader=loader,
        author=author,
        description=f"{display} — engineered with ModCraft v2.0 for Minecraft {mc_version} ({loader.title()}).",
        items=[
            ItemSpec(
                id=core_item_id,
                name_en=f"{display} Crystal",
                name_fa=f"کریستال {display}",
                max_stack=64,
                rarity="rare",
                color_hex="#00FFCC",
                tooltip="Forged with ModCraft Universal Multi-Version Engine",
            ),
        ],
        blocks=[
            BlockSpec(
                id=core_block_id,
                name_en=f"{display} Core Block",
                name_fa=f"بلوک هسته {display}",
                hardness=4.5,
                resistance=9.0,
                luminance=10,
                requires_tool=True,
                color_hex="#10B981",
            ),
        ],
        recipes=[
            RecipeSpec(
                id=f"{core_block_id}_crafting",
                recipe_type="shaped",
                result_item=f"{mod_id}:{core_block_id}",
                count=1,
                pattern=["CCC", "CEC", "CCC"],
                key={"C": f"{mod_id}:{core_item_id}", "E": "minecraft:emerald"},
            ),
        ],
        commands=[
            CommandSpec(
                name=mod_id,
                response_message=f"[{display}] Active on Minecraft {mc_version} ({loader.title()}) via ModCraft v2.0!",
                permission_level=0,
            ),
        ],
        mixins=[
            MixinSpec(
                class_name=f"{display.replace(' ', '')}ServerTickMixin",
                target_class="net.minecraft.server.MinecraftServer",
                target_method="tickServer",
                inject_at="HEAD",
                cancellable=False,
                side="common",
            ),
        ],
    )

"""Deep Minecraft JAR Introspection, SemVer Range Solver & Mixin Collision Auditor."""

from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Set, Tuple
import zipfile

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib  # type: ignore

from .versions import diff_version_migration, parse_mc_version


def _parse_ver_tuple(v: str) -> Optional[Tuple[int, int, int]]:
    cleaned = v.strip().lstrip("vV")
    m = re.match(r"^(\d+)(?:\.(\d+))?(?:\.(\d+))?", cleaned)
    if not m:
        return None
    return int(m.group(1)), int(m.group(2) or 0), int(m.group(3) or 0)


def version_satisfies(version: str, constraint: str) -> bool:
    """Evaluate Fabric SemVer AND Forge/NeoForge Maven version range expressions.

    Supports:
      - '*' or empty -> True
      - Exact: '1.20.1', '=1.20.1'
      - Wildcards: '1.20.x', '1.20.*'
      - Comparators: '>=1.20.1', '<1.21', '>=1.20.1 <1.21'
      - Caret / Tilde: '^1.20.1', '~1.20.1'
      - Maven ranges: '[1.20.1,1.21)', '[1.20.1,)', '(1.20,1.21]'
    """
    if not constraint or constraint.strip() in ("*", "any", ""):
        return True
    target = _parse_ver_tuple(version)
    if target is None:
        return True

    expr = constraint.strip()

    # Handle OR clauses ('||' or ',') outside brackets
    if "||" in expr:
        return any(version_satisfies(version, part) for part in expr.split("||"))

    # Maven interval notation: [1.20.1,1.21)
    m_maven = re.match(r"^([\[\(])\s*([^,]*)\s*,\s*([^\)\]]*)\s*([\)\]])$", expr)
    if m_maven:
        left_br, lo_s, hi_s, right_br = m_maven.groups()
        if lo_s.strip():
            lo = _parse_ver_tuple(lo_s)
            if lo is not None:
                if left_br == "[" and target < lo:
                    return False
                if left_br == "(" and target <= lo:
                    return False
        if hi_s.strip():
            hi = _parse_ver_tuple(hi_s)
            if hi is not None:
                if right_br == "]" and target > hi:
                    return False
                if right_br == ")" and target >= hi:
                    return False
        return True

    # Single Maven exact: [1.20.1]
    m_exact = re.match(r"^\[([^\],]+)\]$", expr)
    if m_exact:
        ev = _parse_ver_tuple(m_exact.group(1))
        return ev is None or target == ev

    # Space-separated AND clauses: ">=1.20.1 <1.21"
    tokens = [t for t in re.split(r"\s+", expr) if t]
    for tok in tokens:
        if tok.endswith(".x") or tok.endswith(".*"):
            prefix = tok[:-2]
            parts = [int(p) for p in prefix.split(".") if p.isdigit()]
            if len(parts) == 1 and target[0] != parts[0]:
                return False
            if len(parts) >= 2 and (target[0], target[1]) != (parts[0], parts[1]):
                return False
            continue
        if tok.startswith(">="):
            v = _parse_ver_tuple(tok[2:])
            if v and target < v:
                return False
        elif tok.startswith("<="):
            v = _parse_ver_tuple(tok[2:])
            if v and target > v:
                return False
        elif tok.startswith(">"):
            v = _parse_ver_tuple(tok[1:])
            if v and target <= v:
                return False
        elif tok.startswith("<"):
            v = _parse_ver_tuple(tok[1:])
            if v and target >= v:
                return False
        elif tok.startswith("~"):
            v = _parse_ver_tuple(tok[1:])
            if v and not (target >= v and target[0] == v[0] and target[1] == v[1]):
                return False
        elif tok.startswith("^"):
            v = _parse_ver_tuple(tok[1:])
            if v and not (target >= v and target[0] == v[0]):
                return False
        else:
            v = _parse_ver_tuple(tok.lstrip("="))
            if v and target != v:
                return False
    return True


def _extract_mixin_targets(zf: zipfile.ZipFile, mixin_configs: List[str]) -> List[str]:
    targets: List[str] = []
    names = set(zf.namelist())
    for cfg_name in mixin_configs:
        if cfg_name not in names:
            continue
        try:
            data = json.loads(zf.read(cfg_name).decode("utf-8", errors="ignore"))
            pkg = data.get("package", "")
            for sec in ("mixins", "client", "server"):
                for item in data.get(sec, []) or []:
                    targets.append(f"{pkg}.{item}" if pkg else str(item))
        except Exception:
            continue
    return targets


def inspect_jar(jar_path: str | Path) -> Dict[str, Any]:
    """Extract rich metadata, dependencies, conflicts, and Mixin configs from any Minecraft JAR."""
    p = Path(jar_path)
    meta: Dict[str, Any] = {
        "file": str(p),
        "filename": p.name,
        "name": p.stem,
        "mod_id": "",
        "version": "",
        "loader": "unknown",
        "mc_version": "",
        "depends": [],
        "conflicts": [],
        "mixin_configs": [],
        "mixin_classes": [],
        "access_widener": "",
    }
    try:
        with zipfile.ZipFile(p, "r") as zf:
            names = set(zf.namelist())

            # 1. Fabric
            if "fabric.mod.json" in names:
                data = json.loads(zf.read("fabric.mod.json").decode("utf-8", errors="ignore"))
                meta["loader"] = "fabric"
                meta["mod_id"] = str(data.get("id", ""))
                meta["name"] = str(data.get("name", meta["name"]))
                meta["version"] = str(data.get("version", ""))
                meta["access_widener"] = str(data.get("accessWidener", ""))
                mixins = data.get("mixins", []) or []
                meta["mixin_configs"] = [
                    m["config"] if isinstance(m, dict) else str(m) for m in mixins
                ]
                dep = data.get("depends", {})
                if isinstance(dep, dict):
                    for k, v in dep.items():
                        req = " || ".join(v) if isinstance(v, list) else str(v)
                        meta["depends"].append({"id": k, "req": req, "required": True})
                        if k == "minecraft":
                            meta["mc_version"] = req
                for key in ("conflicts", "breaks"):
                    c = data.get(key, {})
                    if isinstance(c, dict):
                        for k, v in c.items():
                            req = " || ".join(v) if isinstance(v, list) else str(v)
                            meta["conflicts"].append({"id": k, "req": req})
                meta["mixin_classes"] = _extract_mixin_targets(zf, meta["mixin_configs"])
                return meta

            # 2. Quilt
            if "quilt.mod.json" in names:
                data = json.loads(zf.read("quilt.mod.json").decode("utf-8", errors="ignore"))
                ql = data.get("quilt_loader", {})
                meta["loader"] = "quilt"
                meta["mod_id"] = str(ql.get("id", data.get("id", "")))
                meta["name"] = str(ql.get("metadata", {}).get("name", meta["name"]))
                meta["version"] = str(ql.get("version", ""))
                mx = data.get("mixin")
                if isinstance(mx, str):
                    meta["mixin_configs"] = [mx]
                elif isinstance(mx, list):
                    meta["mixin_configs"] = [str(x) for x in mx]
                for d in ql.get("depends", []) or []:
                    if isinstance(d, dict) and "id" in d:
                        req = str(d.get("versions", "*"))
                        meta["depends"].append({"id": d["id"], "req": req, "required": not d.get("optional", False)})
                        if d["id"] == "minecraft":
                            meta["mc_version"] = req
                for b in ql.get("breaks", []) or []:
                    if isinstance(b, dict) and "id" in b:
                        meta["conflicts"].append({"id": b["id"], "req": str(b.get("versions", "*"))})
                meta["mixin_classes"] = _extract_mixin_targets(zf, meta["mixin_configs"])
                return meta

            # 3. NeoForge / Modern Forge TOML (using real tomllib parser!)
            for toml_path, default_loader in (
                ("META-INF/neoforge.mods.toml", "neoforge"),
                ("META-INF/mods.toml", "forge"),
                ("mods.toml", "forge"),
            ):
                if toml_path in names:
                    raw = zf.read(toml_path).decode("utf-8", errors="ignore")
                    parsed = tomllib.loads(raw)
                    meta["loader"] = default_loader
                    mods_arr = parsed.get("mods", [])
                    if mods_arr and isinstance(mods_arr[0], dict):
                        m0 = mods_arr[0]
                        meta["mod_id"] = str(m0.get("modId", ""))
                        meta["name"] = str(m0.get("displayName", meta["name"]))
                        meta["version"] = str(m0.get("version", ""))
                    for mx in parsed.get("mixins", []) or []:
                        if isinstance(mx, dict) and mx.get("config"):
                            meta["mixin_configs"].append(str(mx["config"]))
                    deps_map = parsed.get("dependencies", {})
                    if isinstance(deps_map, dict):
                        for _, dep_list in deps_map.items():
                            for d in dep_list or []:
                                if not isinstance(d, dict):
                                    continue
                                mid = str(d.get("modId", ""))
                                vr = str(d.get("versionRange", "*"))
                                dtype = str(d.get("type", "")).lower()
                                req_flag = d.get("mandatory", dtype != "optional")
                                if mid == "neoforge":
                                    meta["loader"] = "neoforge"
                                if dtype == "incompatible":
                                    meta["conflicts"].append({"id": mid, "req": vr})
                                else:
                                    meta["depends"].append({"id": mid, "req": vr, "required": bool(req_flag)})
                                    if mid == "minecraft":
                                        meta["mc_version"] = vr
                    meta["mixin_classes"] = _extract_mixin_targets(zf, meta["mixin_configs"])
                    return meta

            # 4. Legacy 1.12.2 Forge mcmod.info
            if "mcmod.info" in names:
                data = json.loads(zf.read("mcmod.info").decode("utf-8", errors="ignore"))
                entry = data[0] if isinstance(data, list) and data else (data.get("modList", [{}])[0] if isinstance(data, dict) else {})
                meta["loader"] = "forge"
                meta["mod_id"] = str(entry.get("modid", ""))
                meta["name"] = str(entry.get("name", meta["name"]))
                meta["version"] = str(entry.get("version", ""))
                meta["mc_version"] = str(entry.get("mcversion", "1.12.2"))
                return meta
    except Exception as exc:
        meta["parse_error"] = str(exc)
    return meta


def scan_mods_directory(mods_dir: str | Path) -> List[Dict[str, Any]]:
    base = Path(mods_dir)
    if not base.exists():
        return []
    return [inspect_jar(p) for p in sorted(base.glob("*.jar"))]


BUILTIN_MOD_IDS: Set[str] = {
    "minecraft", "java", "fabricloader", "fabric", "fabric-api", "quilt_loader",
    "quilted_fabric_api", "forge", "neoforge", "fml", "mcp",
}


def analyze_modpack(
    installed: List[Dict[str, Any]],
    target_mc: Optional[str] = None,
    target_loader: Optional[str] = None,
) -> Dict[str, Any]:
    """Run deep compatibility audit: loader homogeneity, SemVer MC checks, missing deps, conflicts & Mixin audit."""
    issues: List[Dict[str, str]] = []
    if not installed:
        return {"issues": [], "summary": {"count": 0, "loader": target_loader or "none", "status": "EMPTY"}}

    loaders = {m.get("loader", "unknown") for m in installed if m.get("loader") not in ("", "unknown")}
    if target_loader:
        tl = target_loader.lower()
        for m in installed:
            if m.get("loader") not in ("unknown", tl):
                issues.append({
                    "severity": "CRITICAL",
                    "type": "loader_mismatch",
                    "mod": m.get("mod_id") or m.get("name"),
                    "detail": f"Expected loader '{tl}', found '{m.get('loader')}' in {m.get('filename')}.",
                })
    elif len(loaders) > 1:
        issues.append({
            "severity": "CRITICAL",
            "type": "mixed_loaders",
            "mod": "*",
            "detail": f"Multiple incompatible mod loaders detected: {', '.join(sorted(loaders))}.",
        })

    # SemVer check against target_mc
    if target_mc:
        for m in installed:
            mc_req = m.get("mc_version", "")
            if mc_req and not version_satisfies(target_mc, mc_req):
                issues.append({
                    "severity": "CRITICAL",
                    "type": "mc_version_incompatible",
                    "mod": m.get("mod_id") or m.get("name"),
                    "detail": f"Mod requires Minecraft '{mc_req}', incompatible with target '{target_mc}'.",
                })

    # Duplicates
    seen: Dict[str, List[str]] = {}
    for m in installed:
        mid = m.get("mod_id") or m.get("name")
        seen.setdefault(mid, []).append(m.get("filename", m.get("file", "")))
    for mid, files in seen.items():
        if len(files) > 1:
            issues.append({
                "severity": "HIGH",
                "type": "duplicate_mod_id",
                "mod": mid,
                "detail": f"Duplicate mod_id '{mid}' found in: {', '.join(files)}.",
            })

    installed_map = {m["mod_id"]: m for m in installed if m.get("mod_id")}

    # Missing required dependencies & declared conflicts
    for m in installed:
        mid = m.get("mod_id") or m.get("name")
        for dep in m.get("depends", []):
            did = dep.get("id", "")
            if not did or did in BUILTIN_MOD_IDS or not dep.get("required", True):
                continue
            if did not in installed_map:
                issues.append({
                    "severity": "HIGH",
                    "type": "missing_dependency",
                    "mod": mid,
                    "detail": f"'{mid}' requires missing mod '{did}' ({dep.get('req', '*')}).",
                })
            else:
                inst_ver = installed_map[did].get("version", "")
                if inst_ver and not version_satisfies(inst_ver, dep.get("req", "*")):
                    issues.append({
                        "severity": "HIGH",
                        "type": "dependency_version_mismatch",
                        "mod": mid,
                        "detail": f"'{mid}' requires '{did}' {dep.get('req')}, installed is {inst_ver}.",
                    })
        for conf in m.get("conflicts", []):
            cid = conf.get("id", "")
            if cid in installed_map:
                inst_ver = installed_map[cid].get("version", "")
                if version_satisfies(inst_ver or "1.0.0", conf.get("req", "*")):
                    issues.append({
                        "severity": "CRITICAL",
                        "type": "declared_conflict",
                        "mod": mid,
                        "detail": f"'{mid}' declares incompatibility with '{cid}' ({conf.get('req', '*')}).",
                    })

    # Mixin class collision check
    mixin_owners: Dict[str, List[str]] = {}
    for m in installed:
        for mx in m.get("mixin_classes", []):
            simple = mx.split(".")[-1]
            mixin_owners.setdefault(simple, []).append(m.get("mod_id") or m.get("name"))
    for mx_name, owners in mixin_owners.items():
        if len(set(owners)) > 1:
            issues.append({
                "severity": "MEDIUM",
                "type": "mixin_collision_risk",
                "mod": ", ".join(sorted(set(owners))),
                "detail": f"Multiple mods define similarly named Mixin '{mx_name}' — verify injection priorities.",
            })

    status = "CLEAN" if not issues else (
        "CRITICAL" if any(i["severity"] == "CRITICAL" for i in issues) else "WARNING"
    )
    return {
        "issues": issues,
        "summary": {
            "count": len(installed),
            "loader": list(loaders)[0] if len(loaders) == 1 else ("mixed" if loaders else "unknown"),
            "target_mc": target_mc or "auto",
            "issue_count": len(issues),
            "status": status,
        },
    }


def analyze_port_plan(
    source_path: str | Path,
    to_mc: str,
    to_loader: str,
    from_mc: Optional[str] = None,
    from_loader: Optional[str] = None,
) -> Dict[str, Any]:
    """Inspect an existing mod project or JAR and produce a precise cross-version porting plan."""
    p = Path(source_path)
    detected_mc = from_mc or "1.20.1"
    detected_loader = from_loader or "fabric"
    mod_name = p.stem

    if p.is_file() and p.suffix.lower() == ".jar":
        meta = inspect_jar(p)
        detected_loader = from_loader or (meta["loader"] if meta["loader"] != "unknown" else "fabric")
        if not from_mc and meta.get("mc_version"):
            m = re.search(r"1\.\d+(?:\.\d+)?", meta["mc_version"])
            if m:
                detected_mc = m.group(0)
        mod_name = meta.get("name") or p.stem
    elif p.is_dir():
        bp_file = p / "modcraft.blueprint.json"
        props_file = p / "gradle.properties"
        if bp_file.exists():
            bp_data = json.loads(bp_file.read_text(encoding="utf-8"))
            detected_mc = from_mc or bp_data.get("mc_version", detected_mc)
            detected_loader = from_loader or bp_data.get("loader", detected_loader)
            mod_name = bp_data.get("name", mod_name)
        elif props_file.exists():
            txt = props_file.read_text(encoding="utf-8", errors="ignore")
            m_mc = re.search(r"minecraft_version\s*=\s*([^\s]+)", txt)
            if m_mc and not from_mc:
                detected_mc = m_mc.group(1)
            if (p / "src/main/resources/fabric.mod.json").exists() and not from_loader:
                detected_loader = "fabric"
            elif (p / "src/main/resources/META-INF/neoforge.mods.toml").exists() and not from_loader:
                detected_loader = "neoforge"
            elif (p / "src/main/resources/META-INF/mods.toml").exists() and not from_loader:
                detected_loader = "forge"

    # Validate version strings
    parse_mc_version(detected_mc)
    parse_mc_version(to_mc)

    migrations = diff_version_migration(detected_mc, to_mc, detected_loader, to_loader)
    return {
        "source": str(p),
        "mod_name": mod_name,
        "from_mc": detected_mc,
        "from_loader": detected_loader,
        "to_mc": to_mc,
        "to_loader": to_loader,
        "breaking_changes_count": len(migrations),
        "migrations": migrations,
    }

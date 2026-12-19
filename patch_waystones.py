#!/usr/bin/env python3
"""Apply custom recipes to a locally built or official sswaystones 26.4 Fabric release."""
import copy
import hashlib
import io
import json
import pathlib
import sys
import re
import urllib.request
import zipfile

VERSION_ID = "zsWJAbWj"
OUTPUT = pathlib.Path("dist/sswaystones-1.3.3+mc26.4-pinboat.jar")
STYLES = {"waystone": "stone_bricks", **{
    f"{material}_waystone": material for material in (
        "deepslate_bricks", "end_stone_bricks", "mud_bricks", "nether_bricks",
        "polished_blackstone_bricks", "prismarine", "red_nether_bricks",
        "red_sandstone", "resin_bricks", "sandstone", "tuff_bricks")
}}

def download(url):
    request = urllib.request.Request(url, headers={
        "User-Agent": "qpienkos-sys/Waystones-26.4 (GitHub Actions recipe patcher)"})
    with urllib.request.urlopen(request, timeout=90) as response:
        return response.read()

def payload():
    files = {}
    def put(path, obj):
        files[path] = (json.dumps(obj, indent=2) + "\n").encode()
    for name, base in STYLES.items():
        put(f"data/sswaystones/recipe/{name}.json", {
            "type": "minecraft:crafting_shaped", "group": "waystone",
            "key": {"B": f"minecraft:{base}", "P": "sswaystones:portable_waystone"},
            "pattern": ["BBB", " P ", "BBB"], "result": {"id": f"sswaystones:{name}"}})
    put("data/sswaystones/recipe/portable_waystone.json", {
        "type": "minecraft:crafting_shaped",
        "key": {"A": "minecraft:amethyst_shard", "E": "minecraft:ender_pearl",
                "G": "minecraft:gold_ingot"},
        "pattern": ["AEA", "EGE", "AEA"], "result": {"id": "sswaystones:portable_waystone"}})
    for name in (*STYLES, "portable_waystone"):
        rid = f"sswaystones:{name}"
        ingredient = "minecraft:ender_pearl" if name == "portable_waystone" else "sswaystones:portable_waystone"
        put(f"data/sswaystones/advancement/recipes/transportation/{name}.json", {
            "parent": "minecraft:recipes/root",
            "criteria": {
                "has_the_recipe": {"conditions": {"recipes": rid}, "trigger": "minecraft:recipe_unlocked"},
                "has_ingredient": {"conditions": {"items": [{"items": ingredient}]},
                                   "trigger": "minecraft:inventory_changed"}},
            "requirements": [["has_the_recipe", "has_ingredient"]],
            "rewards": {"recipes": [rid]}})
    put("resourcepacks/remove_waystone_recipes/pack.mcmeta", {
        "pack": {"description": "Waystone recipe removal disabled by recipe fix",
                 "min_format": 94.1, "max_format": 97.1}})
    assert len(files) == 27
    return files

def patch(original, output):
    changes = payload()
    with zipfile.ZipFile(io.BytesIO(original)) as source:
        meta = json.loads(source.read("fabric.mod.json"))
        if (meta["id"] != "sswaystones"
                or not re.fullmatch(r"1\.3\.3(?:\+mc26\.4)?", meta["version"])
                or "26.4" not in str(meta["depends"]["minecraft"])):
            raise RuntimeError("Unexpected upstream mod metadata")
        names = set(source.namelist())
        if len(names) != len(source.namelist()):
            raise RuntimeError("Duplicate entries in upstream JAR")
        for name in changes:
            if ("/recipe/" in name or name.startswith("resourcepacks/")) and name not in names:
                raise RuntimeError(f"Expected upstream resource missing: {name}")
        output.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as target:
            for info in source.infolist():
                if info.filename not in changes:
                    # writestr mutates ZipInfo (including header_offset). Preserve the source metadata.
                    target.writestr(copy.copy(info), source.read(info))
            for name, content in changes.items():
                target.writestr(name, content)
        with zipfile.ZipFile(output) as target:
            if target.testzip() is not None:
                raise RuntimeError("Patched JAR failed CRC validation")
            assert set(target.namelist()) == names | set(changes)
            for name in names - changes.keys():
                assert target.read(name) == source.read(name), name
            for name, content in changes.items():
                assert json.loads(target.read(name)) == json.loads(content), name
    print(f"Validated {len(changes)} replacement resources; all other JAR entries unchanged.")
    print(f"Output: {output}")

def main():
    if len(sys.argv) > 1:
        upstream_jar = pathlib.Path(sys.argv[1])
        if not upstream_jar.is_file():
            raise FileNotFoundError(upstream_jar)
        patch(upstream_jar.read_bytes(), OUTPUT)
        return
    version = json.loads(download(f"https://api.modrinth.com/v2/version/{VERSION_ID}"))
    if (version["id"] != VERSION_ID or "26.4" not in version["game_versions"]
            or "fabric" not in version["loaders"]):
        raise RuntimeError("Unexpected upstream release metadata")
    file, = [f for f in version["files"] if f["primary"] and f["filename"].endswith(".jar")]
    original = download(file["url"])
    if hashlib.sha512(original).hexdigest() != file["hashes"]["sha512"]:
        raise RuntimeError("Upstream SHA-512 mismatch")
    patch(original, OUTPUT)

if __name__ == "__main__":
    main()

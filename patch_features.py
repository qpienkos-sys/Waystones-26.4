#!/usr/bin/env python3
"""Patch pinned upstream sswaystones 1.3.3 source (MIT) before building 26.4."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
base = root / "src/main/java/lol/sylvie/sswaystones"

def patch(path, changes):
    file = base / path
    data = file.read_text(encoding="utf-8")
    for before, after in changes:
        hits = data.count(before)
        if hits != 1:
            raise RuntimeError(f"{file}: expected exactly one match ({hits}): {before[:100]!r}")
        data = data.replace(before, after, 1)
    file.write_text(data, encoding="utf-8")
    print(f"Patched {file}")

patch("storage/PlayerData.java", [
    ("    public ArrayList<String> discoveredWaystones;",
     "    public ArrayList<String> discoveredWaystones;\n"
     "    public ArrayList<String> pinnedWaystones;"),
    ("        this(new ArrayList<>());", "        this(new ArrayList<>(), new ArrayList<>());"),
    ("        this.discoveredWaystones = new ArrayList<>(discoveredWaystones);",
     "        this(discoveredWaystones, new ArrayList<>());\n    }\n\n"
     "    public PlayerData(List<String> discoveredWaystones, List<String> pinnedWaystones) {\n"
     "        this.discoveredWaystones = new ArrayList<>(discoveredWaystones);\n"
     "        this.pinnedWaystones = new ArrayList<>(pinnedWaystones);"),
    ("    public static final Codec<PlayerData> CODEC",
     "    public List<String> getPinnedWaystones() { return pinnedWaystones; }\n\n"
     "    public static final Codec<PlayerData> CODEC"),
    ('Codec.STRING.listOf().fieldOf("discovered_waystones").forGetter(PlayerData::getDiscoveredWaystones))',
     'Codec.STRING.listOf().fieldOf("discovered_waystones").forGetter(PlayerData::getDiscoveredWaystones),\n'
     '                    Codec.STRING.listOf().optionalFieldOf("pinned_waystones", List.of())\n'
     '                            .forGetter(PlayerData::getPinnedWaystones))')
])

patch("storage/WaystoneStorage.java", [
    ("            playerData.discoveredWaystones.remove(hash);",
     "            playerData.discoveredWaystones.remove(hash);\n"
     "            playerData.pinnedWaystones.remove(hash);")
])

patch("gui/JavaViewerGui.java", [
    ("import java.util.List;", "import java.util.List;\nimport java.util.ArrayList;\nimport java.util.Comparator;"),
    ("        this.accessible = storage.getAccessibleWaystones(player, waystone);",
     "        this.accessible = new ArrayList<>(storage.getAccessibleWaystones(player, waystone));\n"
     "        this.sortPinned();"),
    ("    public void updateMenu() {",
     "    private void sortPinned() {\n"
     "        PlayerData data = WaystoneStorage.getPlayerState(player);\n"
     "        // Stable ordering keeps the original server-owned/name order inside each section.\n"
     "        this.accessible.sort(Comparator.comparing((WaystoneRecord record) ->\n"
     "                !data.pinnedWaystones.contains(record.getHash())));\n"
     "    }\n\n"
     "    public void updateMenu() {"),
    ("            GuiElementBuilder element = new GuiElementBuilder(record.getIconOrHead(player.level().getServer()))\n"
     "                    .setName(record.getWaystoneText().copy().withStyle(ChatFormatting.YELLOW));",
     "            boolean pinned = WaystoneStorage.getPlayerState(player).pinnedWaystones.contains(record.getHash());\n"
     "            GuiElementBuilder element = new GuiElementBuilder(record.getIconOrHead(player.level().getServer()))\n"
     "                    .setName(Component.literal((pinned ? \"★ \" : \"\") + record.getWaystoneName())\n"
     "                            .withStyle(ChatFormatting.YELLOW));"),
    ("            if (!record.getAccessSettings().isServerOwned())\n"
     "                element.setLore(List.of(Component.nullToEmpty(record.getOwnerName())));\n"
     "            else\n"
     "                element.glow(true);",
     "            element.setLore(List.of(\n"
     "                    Component.literal(pinned ? \"★ Pinned (Shift + right-click to unpin)\"\n"
     "                                             : \"Shift + right-click to pin\").withStyle(ChatFormatting.AQUA),\n"
     "                    Component.literal(\"Left click: teleport | Right click: forget (if available)\")\n"
     "                            .withStyle(ChatFormatting.GRAY),\n"
     "                    Component.nullToEmpty(record.getOwnerName())));\n"
     "            if (pinned || record.getAccessSettings().isServerOwned()) element.glow(true);"),
    ("            element.setCallback((index, type, action, gui) -> {\n"
     "                if (type.isRight) {",
     "            element.setCallback((index, type, action, gui) -> {\n"
     "                if (type.isRight && type.shift) {\n"
     "                    PlayerData data = WaystoneStorage.getPlayerState(player);\n"
     "                    if (!data.pinnedWaystones.remove(record.getHash()))\n"
     "                        data.pinnedWaystones.add(record.getHash());\n"
     "                    WaystoneStorage.getServerState(player.level().getServer()).setDirty();\n"
     "                    this.sortPinned();\n"
     "                    this.updateMenu();\n"
     "                } else if (type.isRight) {")
])

patch("storage/WaystoneRecord.java", [
    ("import net.minecraft.world.entity.player.Player;",
     "import net.minecraft.world.entity.player.Player;\n"
     "import net.minecraft.world.entity.Entity;\n"
     "import net.minecraft.world.entity.vehicle.boat.AbstractBoat;"),
    ("            } else {\n                player.giveExperienceLevels(Math.min(-requiredXp, 0)); // Stop negative values from adding xp\n            }",
     "            }"),
    ("        player.teleportTo(targetWorld, center.x(), center.y(), center.z(), Set.of(), player.getYRot(), player.getXRot(),\n"
     "                false);",
     "        // Teleport the ROOT boat/raft (including the entire passenger tree) rather\n"
     "        // than teleporting the rider and leaving the boat + villager behind.\n"
     "        // Entity.teleportTo handles same/cross-dimension passenger transitions.\n"
     "        Entity root = player.getRootVehicle();\n"
     "        boolean moved;\n"
     "        if (player.isPassenger() && root instanceof AbstractBoat) {\n"
     "            moved = root.teleportTo(targetWorld, center.x(), center.y(), center.z(), Set.of(),\n"
     "                    root.getYRot(), root.getXRot(), false);\n"
     "        } else {\n"
     "            moved = player.teleportTo(targetWorld, center.x(), center.y(), center.z(), Set.of(),\n"
     "                    player.getYRot(), player.getXRot(), false);\n"
     "        }\n"
     "        if (!moved) {\n"
     "            player.sendSystemMessage(Component.literal(\"Waystone teleport failed; no XP was charged.\")\n"
     "                    .withStyle(ChatFormatting.RED));\n"
     "            return;\n"
     "        }\n"
     "        if (requiredXp > 0) player.giveExperienceLevels(-requiredXp);")
])
print("Source feature patches applied; vanilla-client UI and recipes remain server-side.")

# Server-Side Waystones 1.3.3 – Minecraft 26.4 (custom pin + boat edition)

Built from the MIT-licensed [sswaystones](https://github.com/sylvxa/sswaystones) v1.3.3 by sylvxa, pinned to commit `0e860b88768bc5994c57c84febc292ead9e79e65`. This project retains the original upstream functionality and applies two Java features plus the previous custom recipes.

## New features
- **Take boats with you:** Teleporting while riding a boat, chest boat or raft teleports the root boat and its **passenger tree** (including villagers and players), across dimensions as well. Normal on-foot teleportation is unchanged. XP is charged only after a successful teleport.
- **Pin favorite waystones:** In the Java waystone GUI, **Shift + right-click** an entry to pin/unpin it. Pinned waystones show a star and appear first. Pin lists are saved per player and survive server restarts. Normal **left-click** teleports, normal **right-click** retains the existing Forget action where permitted. Deleted waystones are also unpinned.
- **Crafting:** Portable waystone uses amethyst corners, pearls on edges, and gold ingot center. Twelve matching placed waystones use six themed blocks with a portable waystone at the center. Recipe unlock advancements are included.

## Installation
1. Open [GitHub Actions](https://github.com/qpienkos-sys/Waystones-26.4/actions/workflows/build.yml), open the most recent **successful** Build Waystones 26.4 run, and download the `sswaystones-1.3.3-mc26.4-pinboat` artifact.
2. Extract `sswaystones-1.3.3+mc26.4-pinboat.jar`. Stop your Minecraft 26.4 Fabric server, back it up, and replace the prior sswaystones JAR. **Do not install two sswaystones JARs.** Keep compatible Fabric API.
3. Start the server and test a known waystone, a pinned entry, and a boat with two passengers on a temporary world before production.

## How this is built
On each push, the workflow checks out upstream MIT source at a fixed commit, runs `patch_features.py` (Java source modifications), compiles with JDK 25 / Minecraft 26.4, and runs `patch_waystones.py` on the compiled JAR (the exact recipe resource modifications used by the previous custom build). A CRC/content validation checks the final archive. This uses vanilla-compatible server-side GUIs; players do not install a client mod.

## Important limitations
Build success and static validation do not substitute for testing in a live multiplayer world. The pin shortcut is available in the Java inventory GUI, not Floodgate's separate Bedrock form. Vehicle teleport depends on the Minecraft 26.4 server entity teleport implementation and needs an open, safe landing space; test same-dimension and cross-dimension riding in-game.

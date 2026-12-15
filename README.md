# Waystones 26.4 – custom recipes

Unofficial resource-only patch of [Server-Side Waystones](https://github.com/sylvxa/sswaystones) by sylvxa (MIT). Upstream release: [1.3.3 for 26.4](https://modrinth.com/mod/sswaystones/version/zsWJAbWj).

## Installation
1. Open Actions, select **Build Waystones 26.4**, and open a successful run.
2. Download the artifact and extract the JAR.
3. Back up the server, stop it, and replace the existing sswaystones JAR with the recipefix JAR. Keep compatible Fabric API installed. Do not install both JARs.
4. Restart and test crafting and teleportation with a vanilla client.

## Recipes
Portable Waystone: 4 amethyst shards, 4 ender pearls and 1 gold ingot (gold center, amethyst corners, pearls edges).
All 12 placed variants: six matching blocks across the top and bottom rows, portable Waystone in the center. Recipe unlock advancements updated. The built-in recipe removal pack is made non-filtering.

The exact previous customized JAR was unavailable, so these recipes are reconstructed from the prior description. Original Java classes, GUI, textures, item IDs, embedded dependencies and mod metadata remain byte-for-byte unchanged. The build verifies the original download hash and all unchanged JAR entries. Live game compatibility and vanilla-client recipe book behavior are not proven by archive validation. Original license and credits are retained. The repository contains only the patch generator, not the original binary.

Build locally with Python 3.11+ using `python patch_waystones.py`.

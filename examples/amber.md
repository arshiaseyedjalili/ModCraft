# A blueprint with one item and one block

Start with [amber.blueprint.json](amber.blueprint.json). The notes live here
so the JSON stays valid input. From the repository root, with the CLI installed:

```sh
modcraft blueprint --spec examples/amber.blueprint.json --out ./out/amber
```

## Project settings

- `mod_id` is the machine-readable namespace. Both entries belong to `amber`.
- `name` is the display name of the mod.
- `mc_version` chooses the target Minecraft version. Keep it quoted in JSON.
- `loader` selects the loader template. This example uses Fabric.

## Entries

Each object in `items` defines one item. Each object in `blocks` defines
one block. Both use `id` for the local registry name and `name_en` for the
English display text. For example, the player sees **Amber Chip** for
`amber:amber_chip`.

- The chip's `max_stack` limits a stack to 16 items.
- The tile's `hardness` sets its resistance to mining. Try changing 2.5 to
  4.0 and generating into a second folder to compare the block declarations.

Look in `src/main/resources/assets/amber/lang/en_us.json` for both names.
For a larger example with recipes, see [Obsidian Forge](obsidian_forge.blueprint.json).

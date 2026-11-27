# Erin RaceMenu Addons

Install this whole folder as one mod. Enable only `ErinRaceMenuAddons.esp` and load it after `ErinRace.esm`. Keep RaceMenu, Cat Rogue Armor, and Succubus Scout Armor installed for the meshes, textures, physics, and script APIs. Disable the two earlier patch ESPs, `CatRogueErinEars.esp` and `ErinRaceTailWingMenu.esp`.

The single ESP contains Cat Rogue ears, a Cat Rogue tail, and Succubus Scout black/red tails for Erin Race and Erin Race Vampire. It contains no wing records, wing slider, or wing meshes. The combined ESP has a new plugin name, so an existing save may need the ears and tail selected again in RaceMenu.

The Hair tab has Cat Ears and Cat Tail color controls. Both start with **Match Hair** enabled. Turning either off uses its Red, Green, and Blue values (0–255). Moving an RGB slider switches that part to custom color. The inner pink ear surface remains pink. The Succubus Scout black/red tails retain their original fixed colors; the color controls target the Cat Rogue tail.

This mod replaces Erin Race's `Scripts/RaceMenuErinMisc.pex` to connect RaceMenu hair color changes to NiOverride. Load this mod after Erin Race and avoid another mod replacing that script. The compiled script and plugin records pass local checks, but color rendering still requires an in-game check.

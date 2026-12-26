# How to play Mega Man X2 Co-op (Final Mix Mod)

This repository contains a patch, not the game. To play, you need your own legally obtained copy of **Mega Man X2 (USA)** for the SNES. No ROMs are provided or linked here.

## 1. Check your ROM

The patch only works on Mega Man X2 (USA), unheadered, 1.5 MB (1,572,864 bytes):

- CRC32: `947B0355`
- SHA-1: `637079014421563283cded6aeaa0604597b2e33c`

If your file is 1,573,376 bytes, it has a 512-byte header. Remove the header first (Rom Patcher JS has a "remove header" option).

## 2. Apply the patch

Download `MMX2_Coop_v0.58.3.bps` from the [Releases](../../releases) page, then use one of these:

### In your browser (easiest)

1. Open [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/).
2. For **ROM file**, choose your Mega Man X2 ROM. The page shows its CRC32, so you can check step 1 here.
3. For **Patch file**, choose `MMX2_Coop_v0.58.3.bps`.
4. Click **Apply patch** and save the new file.

### On your computer

1. Download [Flips](https://github.com/Alcaro/Flips) (Windows, Linux; Mac users can use Rom Patcher JS).
2. Open Flips and click **Apply Patch**.
3. Pick `MMX2_Coop_v0.58.3.bps`, then your ROM.
4. Choose where to save the patched game.

The patched game is 2 MB (2,097,152 bytes) with CRC32 `4B2346D5`. Keep your original ROM. Patching makes a new file and doesn't change the original.

## 3. Pick an emulator

Mega Man X2 uses the Cx4 chip, so use an emulator that supports it:

- **snes9x**
- **bsnes**
- **Mesen**
- **RetroArch**, with the snes9x or bsnes core

Use the regular, up-to-date **Snes9x**, not **Snes9x 2005**. That older core draws rotating sprites wrong, so Morph Moth and Crystal Snail's spinning shell turn into colored boxes. The original game does the same there.

For co-op, set up two controllers (or a controller and keyboard) as player 1 and player 2.

**Slowdown with two players?** Running two characters is a lot for the SNES CPU, so busy parts of some stages slow down in co-op (much less since v0.53, which runs the game's own code at the faster ROM speed). Your emulator can take most of it away: in **RetroArch** with the **Snes9x** core, set the core option **Reduce Slowdown** to **Compatible** (**Max** is no faster for this game). In other emulators, turn on the **CPU overclock** option if there is one.

## 4. Controls

| What | How |
|---|---|
| Story difficulty | **ORIGINAL**, **HARD** (double damage to you, tougher bosses) or **EXTREME** (HARD, with faster bosses and, playing alone, faster enemies) after GAME START (the menu explains each one) |
| Switch between X and Zero | **Select on controller 1** in a stage (after the intro's bike section). Works with armor parts too |
| Armor on/off | Hold **L + R together** in a stage (either player) to take the armor off, again to put it back on. One switch for both: X goes back to plain blue and Zero to red, with their abilities. Your parts are kept (the password and capsules still count them) |
| Zero's double jump | Press **B** again in the air (once per jump); **Y** in the air is the spin slash |
| Zero's air dash slash | **Y** during an air dash: the dash slash, as in a ground dash |
| Zero's yellow saber wave | With the **buster part**, hold **Y** past the yellow blast (about 2.5 s) and let go |
| Zero on a ladder | **Y** fires his buster; hold **Left** or **Right** to pick the side. A full charge fires the yellow blast, a half charge the green wave |
| Player 2 joins | Press **Start on controller 2** during a stage |
| Player 2 leaves | **Select on controller 2** |
| Computer helper | Pause with **Start**, press **L**. Press **L** in the pause menu again to send him away |
| Ride Chaser for two | In co-op, when player 1 gets on the Ride Chaser, player 2 (or the CPU) rides a mirrored bike joined to its back, facing backwards and copying its tilt: **Y** fires the back bike's buster behind, **B** hops. Player 1 drives |
| Green Biker Dude | **R + dash**, once per stage (once per fight in Boss Rush) |
| Green Biker Dude on/off | **Select in the pause menu** (shown as GBD ON / GBD OFF at the top right, above your lives). Off, R just switches weapons |
| Zero's special weapons (SABER style) | Player 1's Zero uses X's Maverick weapons: **L / R** (or the pause menu) to pick one. A tap of **Y** does its saber technique: Crystal Hunter diving stab (in the air), Bubble Splash X's bubble shot, Silk Shot combo slash with a wave that circles back, Spin Wheel jab and straight punch, Sonic Slicer thrown saber, Strike Chain ground stab with lightning, Magnet Mine long dashing slash, Speed Burner rising uppercut. Only a full charge (with the buster part) fires the weapon's charged shot. Each weapon gives his armor its own colors |
| Zero's G. Crush and I. Tracer | Pick **G.CRUSH** (gauge full) or **I.TRACER** in the pause menu as Zero, then **Y**: G. Crush is a ground punch, I. Tracer sends out the item tracer |
| X's Shoryuken, Zero's Ryuenjin | Forward, down, down-forward + Y (X with the buster), once X has the Shoryuken (in Boss Rush always, except EXTREME). Any health, VS mode included. Zero rises with a flaming uppercut |
| Boss Rush, VS mode | On the title menu. Boss Rush difficulty: **ORIGINAL**, **HARD** (double damage to you, tougher bosses, no Maverick weapons) or **EXTREME** (HARD with faster bosses, no Shoryuken, four empty sub tanks that health pickups fill) |

## Troubleshooting

- **"Checksum mismatch" or the patch won't apply:** your ROM is a different version, such as the Japanese Rockman X2 or a re-release, or it still has a header. The patch only works on the unheadered USA version.
- **Black screen or the game won't start:** your emulator may not support the Cx4 chip. Try one of the emulators listed above.
- **Morph Moth or Crystal Snail's shell turns into a colored box:** you're on the Snes9x 2005 core. It's a bug in that emulator, not in the mod. Switch to the regular Snes9x core.
- **X and Zero flicker in turns in some boss rooms in co-op:** the SNES runs out of sprite memory there, so the two share what's left. Flame Stag's room is the worst.
- **The game slows down with two players:** in RetroArch's Snes9x core set **Reduce Slowdown** to **Compatible**; elsewhere, turn on the emulator's CPU overclock option (see step 3).
- **Player 2 can't join:** check that a second controller is set up as player 2 in your emulator's input settings, then press Start on it during a stage, not on a menu.

## For collaborators

The source, build scripts and tests are in [`source/`](source/). See [source/README.md](source/README.md).

## Credits

- Zero's sprites: **Kensuyjin33** (his body, saber swings, wall slash, saber wave, and his Ride Chaser and Ride Armor poses).
- Zero's spin slash, double jump somersault, G. Crush ground punch, rising uppercut (Ryuenjin), diving stab, ground stab and thrown saber: from the "Zero (X3, Expanded)" sheet by **hansungkee** (with Justin3009 and Maverick Blue Warrior) on The Spriters Resource.
- Zero's combo swings: from the Mega Man X5 Zero sheet on The Spriters Resource, ripped by **Random Talking Bush**. Mega Man X © Capcom.
- Ported from the Mega Man X3 co-op mod (X3_finalmix).

---

Mega Man X2 © CAPCOM CO., LTD. This is a free fan project, not affiliated with or endorsed by Capcom. Support Capcom by buying the official release: Mega Man X2 is included in Mega Man X Legacy Collection.

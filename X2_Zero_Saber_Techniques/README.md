# Zero's saber techniques (SABER style) from Mega Man X2 Co-op (Final Mix Mod) v0.58.2

These files are from the mod's build source. In SABER style, player 1's Zero picks one of X's Maverick weapons,
and a tap of **Y** does that weapon's saber technique:

| Weapon | Technique | File |
|---|---|---|
| Crystal Hunter | Diving stab, in the air | `zstab.py` |
| Bubble Splash | X's plain bubble shot (no technique) | `zgiga.py` |
| Silk Shot | Combo slash, then the saber circles back to his hand | `zmoves.py` |
| Spin Wheel | Punch combo: jab, straight, rising punch | `zmoves.py` |
| Sonic Slicer | Saber throw | `zthrow.py` |
| Strike Chain | Ground stab, then lightning bolts in front and behind | `zmoves.py`, `zstab.py` |
| Magnet Mine | Dashing slash with a big saber (an air dash in the air) | `zmoves.py` |
| Speed Burner | Ryuenjin rising flame slash | `zryu.py` |

Each technique costs 2 units of the weapon's energy. With too little energy, or where the technique can't be
used, Zero does his normal slash. Only a full charge (with the buster part) fires the weapon's own charged shot.
Each weapon also gives his armor its own colors.

## The files

| File | What's in it |
|---|---|
| `tools/ztech.py` | **Start here.** Picks the technique for the weapon, energy cost, damage (4, or 6 against a weakness) and the hooks into Zero's attack code in bank B3 |
| `tools/zmoves.py` | Frames and code for the saber circle, punch combo, lightning bolts and big dashing slash |
| `tools/zstab.py` | Diving stab and ground stab frames |
| `tools/zthrow.py` | Saber throw frames (the spinning saber) |
| `tools/zryu.py` | Ryuenjin frames, plus Speed Burner's fire sword |
| `tools/zgiga.py` | Zero's buttons, starting a technique (GigaGo), and charged weapon shots on release (WeapRel) |
| `tools/zcharge.py` | The damage hook that calls the technique damage (TechDmg) |
| `tools/build_zero_sprites.py` | Shows how the frames above become Zero's graphics and how the modules are called |
| `tools/zcombo.py`, `tools/zgfx.py` | Helpers the frame code uses (tile packing, Zero's sprite tables) |
| `tools/asm65.py`, `tools/dis65.py` | The small 65816 assembler the code is written with, and a disassembler |
| `art/hsk.png` | hansungkee's "Zero (X3, Expanded)" sheet, where the technique frames are cut from |
| `art/x5_zero.png` | Mega Man X5 Zero sheet (used by `zryu.py`) |

Each `.py` file starts with a long comment explaining how it works: the ROM addresses it patches, the RAM it
uses and where it hooks in. The main RAM: `$7F9720` attack number, `$7F9723` graphic override,
`$7E0A30` charge level.

## Can I build with only these files?

No. These files are for reading and reusing. They patch the game at addresses that only exist after the
mod's co-op base patch and its earlier build steps. To build a changed ROM you need the mod's full source and
its `build.sh`. Ask finalmixmods for it.

## Credits

- Technique frames: from **hansungkee**'s "Zero (X3, Expanded)" sheet (with Justin3009 and Maverick Blue
  Warrior) on The Spriters Resource. X5 Zero sheet ripped by **Random Talking Bush**. Zero's base sprites by
  **Kensuyjin33**. Please keep these credits if you use the art.
- Code: Mega Man X2 Co-op (Final Mix Mod) by finalmixmods, https://github.com/finalmixmods/X2_finalmix. A credit
  is appreciated!
- Mega Man X2 © CAPCOM. Share only patches (.bps/.ips), never ROMs.

# Mega Man X2 Co-op (Final Mix Mod): Patch Notes

**Current release: v0.58.3** (`MMX2_Coop_v0.58.3.bps`, for Mega Man X2 (USA), CRC32 `947B0355`; the patched game's CRC32 is `4B2346D5`). v0.58.3 is a bug-fix release on top of v0.58.2 (`AD5FC06A`), the first release since v0.52: v0.58 (`18839A91`) and v0.58.1 (`AA5C5515`) were finished but never released. v0.58 itself was built up in a series of test builds (enemy1 to enemy31); the changes of each are listed below, newest at the top, then the v0.58 base.

## v0.58.3

Bug fixes: the ones players reported (thank you!), and the ones a full sweep of the game before the release turned up, nearly all of them in co-op and VS mode.

**Reported by players, and other fixes**

- **Fixed: Sigma froze in the EXTREME Boss Rush.** In his first form he could get stuck for good in his fireball pose (and now and then with his sparks). On EXTREME the enemy shots could fill every slot the game has, and he waited forever for a free one. *(Found by @samsammasm.)*
- **Fixed: the helmet capsule took your armor off.** In Crystal Snail's stage, the capsule's item tracer demo presses L and R by itself, which the mod read as the armor on/off switch. *(Found by @Juan-n4v7w and @tavionmoore6341.)*
- **Fixed: much less flicker in co-op.** When a stage loaded new enemies, Zero could turn scrambled for a frame, and then X and Zero were drawn in turns for up to about 0.7 seconds. Now X stays solid and Zero is gone for only a few frames. Single frames of Zero in wrong colors are gone too. A few boss rooms still flicker: see Known issues. *(Found by @camilia129.)*
- **Fixed: CPU Zero scrambled after pausing** in his Boss Rush fight. *(Found by @dynamic_lio.)*
- **Fixed: Zero drawn in pieces on bsnes** as player 1, with that emulator's default settings.
- **Fixed: Snes9x 2005 closing during Magna Centipede's fight.**
- **Fixed: Zero hanging in his wall slash pose in the air.** Letting go of the wall on the same frame as a slash now gives his air slash, and a charged shot no longer goes into the wall.
- **Fixed: used armor capsules coming back** while your armor was switched off.
- **Fixed: armor switched off in one game carrying over** into a new game or a password.

**Co-op and VS mode, found in the full sweep** (most of these are as old as co-op itself)

- **Fixed: player 2 frozen by the search lights** in Magna Centipede's stage, before the sub-boss. A light that spotted player 2 flew to player 1 and let him go instead, so player 2 couldn't move until something hit him; now and then the whole game stayed paused.
- **Fixed: falling through the floor when the other player picks up energy.** The short pause of an energy capsule, a heart tank or a sub tank only stopped the player who took it. The other one kept moving without a floor and could end up stuck in the ground, or dead.
- **Fixed: falling through the floor as a boss explodes.** Player 2 dropped out of the room if he was in the air at that moment, and beating Magna Centipede while he held player 2 could kill player 1.
- **Fixed: player 2 stuck inside walls.** When player 1 ran ahead, the edge of the screen pushed player 2 into the ground or a wall, and he stayed there for 4 seconds or more. Now he's back next to player 1 within half a second.
- **Fixed: both players stuck for good in the closing walls** of the first X-Hunter stage. The walls could shut around them without crushing them. Now that costs a life, as it does solo.
- **Fixed: player 1 thrown into walls and floors near moving platforms,** lifts and blocks when player 2 was the nearer one.
- **Fixed: Wheel Gator holding player 2.** Player 1 lost his walls and ceiling meanwhile and could leave the room, and player 2 couldn't shake himself free. Joining while someone was held gave a player 2 without a floor.
- **Fixed: player 2 frozen after a Dr. Light capsule** when both players stood in it. The capsule now stays with whoever stepped in first.
- **Fixed: player 2 shut inside a boss door** as it closed behind player 1.
- **Fixed: the launch ramp in Overdrive Ostrich's stage on foot.** It only carried one of the two; the other fell through it into the pit. (On the Ride Chaser it always worked.)
- **Fixed: the passenger on the Ride Chaser disappearing** after the bike took a hit. He stayed invisible for the rest of the ride, and could still be invisible after getting off.
- **Fixed: heavy co-op flicker on Mesen.** Mesen runs the program of the game's Cx4 chip for real, and there the mod took leftover, hidden sprites for ones on screen. Player 2 found no sprite memory of his own, so X and Zero were drawn in turns for up to two thirds of a boss fight. Now Mesen is on a par with Snes9x. A real cartridge or an FPGA console runs the chip the same way and should gain too, but that isn't tested.
- **Fixed: VS mode could freeze the game.** When X's half-charged shot hit someone just as its burst was ending, a later half-charged shot could stop the game for good, in the middle of the match.
- **Fixed: the next VS round not starting after you lost one.** If you ran straight back into the arena, your opponent didn't come in, or nobody took damage, until you stood still for a moment.
- **Fixed: the CPU's X running into the spikes** in the VS arena with the spike pit. He was dead less than a second into every round. Now he stays on his side and fights.
- **Fixed: VS starting outside the arena** if you held Left while the match loaded. Player 2 then got stuck in the door.

**Known issues**

- Co-op: in some boss rooms the SNES's sprite memory is completely full, so X and Zero still have to be drawn in turns. Flame Stag's is the worst (about half the fight), then Overdrive Ostrich, Wheel Gator, Crystal Snail and the Magna Quartz room.
- The old Snes9x 2005 core shows Morph Moth and Crystal Snail's spinning shell as colored boxes. The original game does the same there; use the regular Snes9x core.

## v0.58.2

v0.58.1 with Zero on ladders. X plays exactly as in v0.58.1.

- **New: Zero shoots on ladders.** A tap of **Y** fires his buster, in his ladder-shot pose (one hand on the ladder, the buster out). Hold **Left** or **Right** to pick the side; the pose is mirrored for the left. Before, Y did nothing for Zero on a ladder. *(Test build enemy34.)*
- **New: Zero's charged shots on ladders.** Letting go of a full charge fires the yellow blast from the buster, a half charge the green wave, as on a wall (with the buster part, the longest charge gives the yellow saber wave, as everywhere). Left or Right held when you let go picks the side; otherwise he fires the way he faces. Before, the charge was lost. Special weapons on a ladder work as before (a full charge with the buster part fires the weapon). *(Test build enemy35.)*
- **Fixed: Zero's yellow blast on a wall left from his shoulder,** about 12 pixels above his buster. It now leaves from the buster's tip, the same as on the ground (the ladder uses the same blast). *(Test build enemy35.)*
- Works for player 2's Zero too.

## v0.58.1

Not released on its own (in v0.58.2). Two co-op fixes where player 2 could be frozen for good. Single player plays exactly as in v0.58.

- **Fixed: player 2 frozen at a sub-boss.** A sub-boss's intro freezes the nearest player and then lets "the player" go when it's over. In co-op the freeze could land on player 2 (when he ran ahead) and the release on player 1, so player 2 couldn't move while the sub-boss fought (reported at Raider Killer in Magna Centipede's stage, player 2 as X). Now, when an enemy lets one player go, a frozen partner is let go at the same time. *(Test build enemy32.)*
- **Fixed: the big lift in Overdrive Ostrich's stage in co-op.** The lift is a one-player sequence: it freezes whoever stands on it, carries him up and moves him to the next area. In co-op it could freeze player 2 (if he got on first) and then carry and move player 1, leaving player 2 frozen at the bottom; and player 2 standing on it alone could set it off and send player 1 up from wherever he was, which could drop him into a pit. Now the lift starts only when player 1 gets on, and the whole sequence is his. Player 2 can stand on it and wait; he comes along, carried if he's on it or brought along by co-op otherwise. *(Test build enemy33.)*
- Checked that no other part of the game works like that lift; Sigma's final fight, which also freezes and moves the player, already plays correctly in co-op.

## v0.58-enemy31

- **Fixed: the title menus could freeze the game.** Pressing Start on the same frame as Up, Down, Select or B (on the main menu, the difficulty menus, Boss Rush or VS mode) made the menu draw itself twice in one frame. That overflowed the buffer the game uses to update the screen, and the game stopped on a black screen. The menu now draws only once per frame, and what you see is the same as pressing the buttons one after the other. Every earlier build had this; the original game doesn't.

## v0.58-enemy30

- **Fixed: round 2 of a VS match could never start.** If player 1 lost round 1 and walked into the arena while the round message was still up, the opponent never came in (against PLAYER 2, CPU X and YOU VS BOTH). Now the opponent comes in shortly after player 1 is in the arena.

## v0.58-enemy29

- **Fixed: Zero's health-bar icon in X's blue** for about half a second after a teleporter (entering a Boss Rush refight or coming back to the teleporter room), and for a frame or two after a respawn. Zero's colors are now there from the first frame.

## v0.58-enemy28

- **Slightly less co-op slowdown.** Two pieces of always-on co-op work are cheaper: drawing player 2 no longer moves player 1's unused effect slots out of the way in full, and the check over the partner's projectiles skips empty ones quickly. About 1.5% less work per game update in a busy fight; nothing plays differently.
- **Tip for RetroArch (Snes9x core):** the core option "Reduce Slowdown" set to **Compatible** removes most co-op slowdown (about 65% to 92% speed in a busy boss fight). **Max** is no faster for this game. The "SuperFX Overclocking" option does nothing here (Mega Man X2 uses the Cx4 chip).

## v0.58-enemy27

- **Fixed: R + dash also switched Zero's weapon** when calling the Green Biker Dude. Now it only calls him, as for X; a quick R tap still switches weapons.

## v0.58-enemy26

- **New: the co-op bike in the ending.** In the cast roll's highway picture, X now rides the co-op Ride Chaser, with Zero sitting backwards on its back half, just like the two-player bike ride. In every ending.

## v0.58-enemy25

- **Fixed: the final fights stopped after the boss was beaten in co-op.** A beaten boss waits for "the player" to take his place in the scene that follows, and it was checking player 2 when he was closer. Now, while player 1 is in one of those scenes, enemies check player 1. Checked from the rival Zero's fight through both Sigma fights to the ending.

## v0.58-enemy24

- **Fixed: Magna Centipede getting stuck in co-op** after sending his tail pieces out. Some pieces flew off the screen or never settled, so he waited for them forever and could be beaten without a fight. Enemies aimed at player 2 now see where he was the frame before (so pieces follow his movement correctly), and each tail piece stays on one player until it's done.
- **Zero can use the sub tanks** in the pause menu (Y on a tank, as for X).
- **Zero holds Silk Shot's charged block again**: his buster comes out and the block sits at its tip, like X's. The pose had stopped working, which left the block floating in front of him.

## v0.58-enemy23

- **Fixed: Zero could become permanently invincible.** His Speed Burner technique (the rising uppercut) uses X's Shoryuken move, which makes him unhittable while it rises. If the move ended any way other than its normal landing, he stayed unhittable for good: enemies and spikes did nothing. Now the protection always ends with the move. A save already stuck this way recovers as soon as it's loaded on this build.

## v0.58-enemy22

- **Fixed: enemies and effects showing player 2's sprites in Flame Stag's stage** (co-op). The same sprite-memory clash as in Crystal Snail's stage and the fortress; player 2 now gives the memory back when they appear. All eight Maverick stages were checked again from each checkpoint; no other stage had it.

## v0.58-enemy21

- **Fixed: enemies and effects showing player 2's sprites in the X-Hunter fortress** (co-op, the first two fortress stages). Like the crystal in Crystal Snail's stage, some of their graphics share the sprite memory player 2 borrows. He now gives it back when they appear there too. Checked across the fortress stages, Sigma's stage and all eight Boss Rush arenas; no other clashes turned up.

## v0.58-enemy20

- **Fixed: co-op could walk past Magna Quartz** (Crystal Snail's stage). The sub-boss locks the screen only if player 1 hasn't gone past a certain point when it appears. The co-op camera keeps both players in view, so with player 2 behind it trailed player 1 and he was already past that point. In co-op the check now uses the camera's position, so the screen locks and you have to destroy it. Solo is unchanged.
- **Fixed: the big crystal after Magna Quartz showed player 2's sprites** (co-op). It shares a block of sprite memory with the one player 2 had borrowed, so it showed pieces of him for a second or two. Player 2 now gives that memory back as soon as the crystal appears, as he already does for Morph Moth's junk robots. A flash of a frame or two can remain as it appears.

## v0.58-enemy19

- **The difficulty menus sit higher.** On the story and Boss Rush difficulty menus, the title (DIFFICULTY / BOSS RUSH) now sits right under FINAL MIX MOD, and ORIGINAL, HARD and EXTREME move up with it. That leaves an empty gap above the two description lines, so they no longer crowd the options. The other menus are unchanged.

## v0.58-enemy18

- **Co-op runs a little faster.** Switching between the two players' data now skips three slots when neither player is using them. In the Wheel Gator fight this cut that switching by about an eighth: with both players fighting the game went from 53% to 55% speed, and from 66% to 74% while they stood still. Nothing else changes.

## v0.58-enemy17

- **Co-op: you can see your player blink after a hit.** When co-op slows the game down (Wheel Gator's fight is the worst), the blink after taking a hit hid the player on most frames, so Zero looked invisible for a couple of seconds. In co-op the player is now hidden on one game update in four instead of every other one, so he stays easy to see while still blinking. Solo is unchanged.

## v0.58-enemy16

- **The difficulty descriptions fit on every screen.** On the story and Boss Rush difficulty menus, the two lines explaining the option sit a row higher, so emulators and TVs that crop the screen's edges (RetroArch by default) show them in full. They're also shorter, so X's cursor no longer covers them on EXTREME.

## v0.58-enemy15

- **Fixed: Wheel Gator's elevator showing cyan/white blocks (story EXTREME).** On story EXTREME, enemies get an extra update now and then. The elevator got one too, in the same frame it set up its lid and jet flame, and that left them drawn with the wrong graphics. Only enemies with health get the extra update now, so platforms like the elevator are left alone. Earlier builds repaired the blocks a frame later; that repair stays, for saves made before.

## v0.58-enemy14

- **VS mode: CPU X's armor follows the CPU level.** EASY and NORMAL: no armor. HARD: full armor. The armor screen against the CPU now sets player 1's armor only.
- **Zero stands on the floor from the start.** CPU Zero (VS mode, and Zero before Sigma in Boss Rush) began each fight with his boots in the floor and rose once he first jumped or dashed, then floated a little above it. He now starts at his own floor height and his frames are back to the game's own.
- **VS music:** the reported music stop couldn't be reproduced in testing or play, so it's closed.

## v0.58-enemy13

- **VS mode: two armor choices against the CPU.** Against CPU ZERO, CPU X and YOU VS BOTH, the armor screen offers only NO ARMOR and ARMOR. 1P ARMOR and 2P ARMOR stay for PLAYER 2 matches.

## v0.58-enemy12

- **VS mode: pick X or Zero.** A CHARACTER screen comes after the armor screen. Against PLAYER 2: X VS ZERO (as before), ZERO VS X or X VS X. Against the CPU (CPU ZERO, CPU X, YOU VS BOTH): X or ZERO for player 1; CPU X stays X. ZERO VS ZERO isn't available: the game has room for only one Zero player at a time.
- **VS mode: armor protects the right player.** A hit on player 2 used player 1's armor. With 1P ARMOR player 2 took less damage, and with 2P ARMOR he didn't. Each player's own armor now counts.

## v0.58-enemy11

- **VS mode: the Green Biker Dude is off.** The VS pause menu shows GBD OFF and Select no longer switches him. Before, pressing Select in the VS pause menu changed the GBD setting for story and Boss Rush too. Your own GBD setting is kept for those modes.

## v0.58-enemy10

- **Zero's saber hits Zero 1 harder on ORIGINAL** (Boss Rush and story). A three-slash combo in co-op now does 1, 2, 2 (before 0, 1, 1). HARD and EXTREME are unchanged.
- **Fixed: Zero's saber did 5 to Zero in v0.58-enemy9.** His saber's hit counted as X's full charge. It now gets only his own damage.

## v0.58-enemy9

- **Full charges hit Zero harder.** Against Zero (VS mode's CPU Zero, Zero before Sigma in Boss Rush, and story's Zero), X's full charge does 5 on ORIGINAL, 4 on HARD and 3 on EXTREME. In VS the CPU level counts: EASY 5, NORMAL 4, HARD 3. Before, it did no more than a half charge (2 in VS, 1 in Boss Rush).
- **Boss Rush: half charges do at least 2 to Zero** (before: 1, and 0 on some hits with a partner or on HARD and EXTREME). Plain shots still don't hurt him.

## v0.58-enemy8

- **VS mode: armor for each player.** The VS armor screen has four choices: NO ARMOR, ARMOR (both), 1P ARMOR and 2P ARMOR. Each player keeps his own armor through the match: X's parts and their abilities, and Black Zero's look for Zero. In CPU X and YOU VS BOTH, "2P" is CPU X.

## v0.58-enemy7

- **VS mode: Zero stands on the floor.** CPU Zero was drawn 2 pixels low, with his boots in the floor. He now stands on it like X (also as Zero before Sigma in Boss Rush).
- **VS mode: full health for round 2 against CPU X and player 2**, as against CPU ZERO. Before, player 1 started the next round with the health he had left.

## v0.58-enemy6

Fixes from a full review of the build.

- **Fixed: button presses lost in co-op.** When an enemy near player 2 acted, a jump, shot, Start or D-pad press made on that frame could vanish for either player, including presses for struggling out of a grab or Crystal Snail's crystal.
- **Fixed: player 2's Zero keeps up with armor parts mid-stage.** A part picked up during a stage now changes player 2's colors at once; before, they changed only when his palette moved. The color check no longer runs every frame for nothing.
- **Fixed: a player 2 nobody asked for in Boss Rush.** After a co-op Boss Rush ended, starting another without a reset could bring player 2 in by himself. The automatic return now applies only to the escape from the teleporter room.
- **Less slowdown in co-op boss fights.** Player 2's kept health bar is copied back in one block. With the color fix, about a fifth fewer lag frames across the eight Boss Rush fights in co-op (mean 19.6% to 15.7%; Wire Sponge 27% to 15%, Wheel Gator 15% to 5%).

## v0.58-enemy5

**Player 2's health bar kept in story boss fights.** Reported: in story EXTREME, his bar went away for a few seconds mid-fight against Flame Stag. In Boss Rush his bar is saved after it's drawn and put back every frame, so nothing can wipe it; that now also runs whenever a boss bar is up in the story. (The report couldn't be reproduced here, so this guards against it rather than fixing a seen cause.)

## v0.58-enemy4

**Fixed: player 2 taking sprite memory another sprite was drawing from.** The game decides which sprite rows player 2 may use by how long they have gone undrawn, and it only notices drawing every 16 frames. So he could take rows a boss was drawing from that very frame (seen in Morph Moth's arena as the cocoon comes down), and the two clashed for a few frames. Now the screen's sprites are checked at the moment he takes rows, and rows in use are skipped. Rows a boss starts using later can still clash briefly, as before.

## v0.58-enemy3

**Fixed: player 2 dropped out of Boss Rush at the escape.** When the teleporter room blew up after the eighth Maverick and the players teleported to Zero and Sigma, player 2 was taken out and had to press Start again. Now he comes back by himself at the first moment Start would have let him in (as the Zero fight starts), with full health. Story stage clears work as before.

## v0.58-enemy2

**Fixed: player 2 hidden through the desert sandstorm on the Ride Chaser.** The enemy graphics fix had steered him into the rows the sandstorm loads into, then left him nowhere to go. On the bike he now takes rows the sandstorm doesn't use, as before. Anywhere else, if every free window is taken by enemy graphics, he is placed as before instead of staying hidden.

## v0.58

Patch: `MMX2_Coop_v0.58.bps` (applies to the original Mega Man X2 (USA) ROM, CRC32 `947B0355`). Includes
everything in v0.57 below. Test builds: `23E74FBA`, then `122EDA10` (more moves, no Shoryuken fire on the fire sword), then `5BA1BF12` (Strike Chain's
lightning stab, Crystal Hunter in the air only with a bigger saber), then `131A9581` (a bolt behind him too), then `CC94E6A1` (Spin Wheel's punches,
the throw's spin, Speed Burner's icon), then `01B69AA4`, then `8CD1789F` (Spin Wheel's
first 8 punch frames, Strike Chain's charged chain from the buster), then `0B3E516E` (a flashier punch combo), then `84A58930` (the punches break blocks), then `87EAA990` (a big fist flash, both punches hit bosses), then `07E7A6E9` (a bigger flash out in front of the fist, a longer reach), then `1BED26A4` (the flash 10% bigger and solid, not dithered), then `DC210177` (Silk Shot's triple slash, Bubble Splash just blows bubbles), then `FA0D375F` (Silk Shot: one slash, then the saber circles him back to his hand), then `E553C34B` (Silk Shot: the combo's third slash, its wave going on round him), then `32202B04` (the wave's circle smoother: more steps, a trail along its path), then `EFC3573C` (the circle closes: the wave comes back into his hand in front), then `4B504C85` (Magnet Mine: a dashing slash with a huge saber), then `4B0941C4` (half damage, Speed Burner once a hit and its fire sound, a flashier Sonic Slicer), then `5751C0A5` (story bosses take the same, a clean dive blade, a longer fist flash), then `45AF34A7` (the fist flash a small circle again, the longer reach kept), then `F82EB06D` (Zero punches in the Ride Armor), then `E53BDC72` (techniques hit for 6 and 8), then `1CB4FA8F` (Speed Burner's reach near the floor), then `F507CEDB` (Crystal Hunter's icicle), then `B84BAA2B` (Zero holds Silk Shot's charged block), then `AA920011` (armor on/off, the saber on tough enemies, Wheel Gator's stage without the constant rumble, auto-charge, the story EXTREME freeze).

**Wheel Gator's stage:** the elevator's cyan blocks are fixed in enemy15.

**Wheel Gator's stage doesn't shake:** riding the Dinosaur Tank, the stage started a new rumble every
second or so, so the screen shook nearly all the time; in co-op that shaking garbled sprites. The constant
rumble is gone (the screen still shakes for the boss and other events).

**Fixed: freeze in story EXTREME (Wheel Gator's stage and others):** in EXTREME every enemy gets an extra update
each frame; when an enemy's own code ended with the CPU in 16-bit index mode, the second update read part of
the enemy's height as its type and jumped into nothing: sprites went strange, then the game froze (seen with
solo Zero near the end of Wheel Gator's stage). The extra update now always starts in the right mode.

**Fixed: auto-charge stopping for player 1 in co-op:** after a charged shot, auto-charge waits for the shot
to finish before charging again, and in co-op (after hits, in a Boss Rush fight) that wait could last
forever, so it looked switched off until Y was pressed. The wait now ends after 1.5 seconds at most.

**Armor on/off:** hold **L + R together** in a stage to take the armor off, and again to put it back on.
Either player can do it, and it's one switch for both: X goes back to plain blue X (no air dash, charge
level, helmet or body armor) and Zero back to red, and the armor comes back as it was. The parts stay yours:
the password and the capsules count them. The weapon doesn't change (L and R cancel out). It works where
Select's character swap does (not in VS mode, on a Ride Chaser or Ride Armor, or while hurt).

**Zero's saber hits tough enemies harder:** a level enemy with 24 HP or more when the saber hits it (the
desert's scorpion has 48) takes the saber's damage from the game's own table (8 for most) instead of 4, for
the rest of its hits. The scorpion falls to two 3-hit combos instead of four. Weaker enemies and bosses
take what they did.

**Zero holds Silk Shot's charged block like X:** while the full charge gathers the junk block, Zero holds his
buster out with the block at its tip (it used to appear on top of him while he stood still), and keeps the
pose a moment after the throw.

**Fixed: Zero couldn't punch in the Ride Armor** (user report, found as Black Zero; no Zero could, with or
without parts). Y in the armor now punches for Zero as it does for X. On foot nothing changes.

**Zero's saber techniques, improved**
- **Damage:** a technique hits for 6, or 8 on the target's weakness (were 8 and 12; 4 and 6 in earlier test
  builds), story bosses too (they used to take 2/3). It never does less than his plain saber would to that
  enemy: level enemies a slash kills (Crystal Snail's stage's take 8 from the saber) no longer live through a
  technique. Speed Burner's fire hits each enemy once a move (it hit a boss twice in one rise, X's Shoryuken
  under it), and the move plays X's Speed Burner sound. (Zero's own Ryuenjin, the Shoryuken input, is X's
  Shoryuken's damage as before.)
- **Saber colors:** with a weapon on, Zero's saber takes a color for that weapon, along with his armor:
  Crystal Hunter cyan, Bubble Splash blue, Silk Shot amber, Spin Wheel lime, Sonic Slicer magenta, Strike
  Chain violet, Magnet Mine pink-red, Speed Burner fire (yellow to orange). The buster gives the green back.
- **Speed Burner reaches further at the start:** as he leaves the floor its fire hits about 26 px either side and
  down to the floor (it only hit enemies right against him before); higher up it's as before.
- **Speed Burner: a fire sword.** The rising uppercut now swings his saber up in a burning arc (the same
  motion; hansungkee's sheet's saber swing for those poses, in the fire colors). The Shoryuken's flame and its
  embers aren't shown for it (the flame still deals the hits). The Ryuenjin from X's Shoryuken input (no
  weapon) keeps its rising punch and flame.
- **Strike Chain: a ground stab, then lightning** (was the dashing slash). He plunges his saber into the
  floor and lightning bolts strike in front of him and behind him, flickering back and forth. Same cost (2) and damage as the others.
- **Bubble Splash: a big swing** (was the triple slash): one big overhead swing of the saber, arcing over him
  and down in front. Costs 2 (was 4).
- **Crystal Hunter: an icicle.** The diving stab's saber is an icicle of ice from the hilt: wide at his hands,
  tapering to a needle point, a little longer than before; it hits down to its tip. It does at least 12 to
  regular enemies (the smaller ones die to it); bosses take 6, or 8 on the weakness, like the other
  techniques. It works in the air only (on the ground a tap is his usual slash).
- **Silk Shot: the wave circle** (was the ground stab with its shockwave): the third slash of Zero's combo
  (its big X5 wave), and the wave doesn't stop in front: it runs on round him, along his feet, behind his
  back and over his head while his hand is empty, and comes back down into his hand in front, closing the
  circle; then he ends as slash 3 does. The slash and each part of
  the circle can hit (a boss too); the circle plays his swing sound. Costs 2.
- **Spin Wheel: a punch combo** (was the spinning slash): a jab and a straight punch on the ground, the
  first 8 frames of row 7 of hansungkee's sheet played in order.
  Flashier: the punches' swoosh glows in the weapon's color, a round flash glows at the end of his buster on both
  punches (and as each swoosh goes out), and his hit area reaches well out in front, each swing plays his saber's swing sound, and the punches hold a
  beat (hit-stop). Both punches hit a boss (the second used to land in its blink after the first). The
  punches break what the Spin Wheel breaks (the blocks in Overdrive Ostrich's stage, for one). Costs 2.
- **Bubble Splash: just bubbles.** Every other weapon gets a saber technique; Bubble Splash's tap fires X's
  plain bubble shot from Zero's buster, as X's does (its own energy, 1 a shot). On the ground or in the air.
- **Strike Chain's charged shot** comes out of the tip of Zero's buster (it came from under his arm).
- **Sonic Slicer: the saber spins at its far point** for a moment, like a spinning blade, before coming back.
  The thrown saber is a glowing disc: a ring of crescent trails round the spinning blade, with a white hub (as
  the MMX3 mod's Acid Burst throw).
- **Speed Burner's icon** no longer turns into the Shoryuken's flame while the fire sword is used.
- **Magnet Mine: a dashing slash** (as Tornado Fang's in the MMX3 mod; was the cyclone): a low slash with a
  really big saber (about twice as long), dashing along the ground, or straight across in the air at his
  height (an air dash, once a jump: he has to land before the next). Costs 2.

## v0.57

Patch: `MMX2_Coop_v0.57.bps` (applies to the original Mega Man X2 (USA) ROM, CRC32 `947B0355`). Includes
everything in v0.56 below. Test builds: `182B9699` (Zero's special weapons, their shots on a tap), then `04E22D59` (SABER style: the saber techniques).

**New: Zero's special weapons, SABER style**
- Zero uses X's eight Maverick weapons, the way the MMX3 mod's SABER style does: each weapon gives him a
  saber technique, and only a full charge fires the weapon itself. He has the weapons X has won (all eight
  in ORIGINAL Boss Rush), with the same energy bars.
- **L and R switch weapons** for Zero, as for X, and the pause menu works the same as before.
- **A tap of Y does the weapon's saber technique** (never the weapon's shot):
  - Crystal Hunter: **diving stab** (in the air). He hangs for a moment, then dives straight down saber
    first until he lands.
  - Bubble Splash: **triple slash**. His three ground slashes in a row.
  - Silk Shot: **ground stab**. He raises the saber and drives it into the ground, hitting low in front
    and behind.
  - Spin Wheel: **spinning slash**. He jumps up spinning (in the air: spins and rises, once a jump).
  - Sonic Slicer: **saber throw**. The saber spins out in front of him and comes back to his hand.
  - Strike Chain: **dashing slash**. A dash along the ground with his dash slash.
  - Magnet Mine: **cyclone**. Three spins along the ground.
  - Speed Burner: **rising uppercut**. The Ryuenjin's flaming uppercut, without the Shoryuken input.
  - Each costs 2 units of the weapon's energy (the triple slash 4). With too little energy, or where the
    technique doesn't work (the diving stab on the ground, the others in the air but the spin), the tap is
    his usual slash.
  - Damage: 8 a hit, or 12 where the weapon is the target's weakness. Where the saber can't hurt the target,
    neither can the technique. Story bosses take 2/3 (5 and 8); Boss Rush the full 8 and 12.
- **Charge:** letting go of a full charge (with the buster part, as X needs the arm part) fires the
  weapon's charged version, as X's does: Crystal Hunter's slowdown, Speed Burner's flaming dash, and so
  on. A part charge fires nothing.
- **Colors:** each weapon gives Zero's armor its own colors, on Zero's own X2 sprites (his hair, face,
  saber and outline stay his): Crystal Hunter light blue, Bubble Splash gold, Silk Shot orange, Spin Wheel
  green, Sonic Slicer purple, Strike Chain lavender, Magnet Mine gray, Speed Burner X's blue. They show
  over his darker armor-part colors too, and the charge glow and hit flashes work on top of them.
- The new frames (diving stab, ground stab, the thrown saber) are from hansungkee's "Zero (X3, Expanded)"
  sheet (with Justin3009 and Maverick Blue Warrior).
- Player 1's Zero only: player 2's Zero has no weapons, as before (L and R do nothing for him).
- Co-op: player 1's Zero uses his techniques with player 2 or the CPU helper in (they're drawn in his own
  frames, so nothing is scrambled); the partner keeps his own colors. No added slowdown.

## v0.56

Patch: `MMX2_Coop_v0.56.bps` (applies to the original Mega Man X2 (USA) ROM, CRC32 `947B0355`). Includes
everything in v0.55 below. Test builds: `C05B8B03` (Zero's Ryuenjin, X4 frames), then `DD734DE7` (hansungkee's rising uppercut), then `5BB4DAB9` (the fire placed on his fist, only in the air), then `7F37E396` (both players at once), then `DD8F05AB` (no Shoryuken in EXTREME Boss Rush), then `D4CAE124` (sub tanks in EXTREME Boss Rush).

**New: Zero's Ryuenjin**
- X's Shoryuken input works for Zero too: forward, down, down-forward + Y. Zero crouches, swings low,
  then rises with his fist up inside the Shoryuken's flame, turns at the top and drops.
- Same rules as X's Shoryuken: once X has it in the story (always in Boss Rush), at any health, in VS
  mode too, for player 1 and player 2. The rise, the damage and the invincibility are the Shoryuken's.
- Without the Shoryuken the input is Zero's usual saber slash.
- Zero's frames: the rising uppercut from hansungkee's Zero sheet (the same sheet as his spin slash and
  G. Crush), so he looks like the rest of his X2 sprites. The flame is the game's own Shoryuken fire,
  placed on his raised fist, and it shows once he is off the ground (not over his crouch and low swing).
  No added slowdown.
- Both players can do it at the same time (X's Shoryuken and Zero's Ryuenjin, or the partner's), each
  with his own fire.

**Changed: EXTREME Boss Rush**
- No Shoryuken (X) or Ryuenjin (Zero) in EXTREME Boss Rush. ORIGINAL and HARD Boss Rush keep them, and
  the story is unchanged (once X has it, on every difficulty).
- Its menu line now says so: "HARD + fast bosses / No Shoryuken. Good luck!"
- You start with all four sub tanks, empty. They fill the game's usual way: health pickups collected
  at full health go into them. ORIGINAL and HARD Boss Rush have no sub tanks, as before.

## v0.55

Patch: `MMX2_Coop_v0.55.bps` (applies to the original Mega Man X2 (USA) ROM, CRC32 `947B0355`). Includes
everything in v0.54 below. Test builds: `54D4BA2F` (EXTREME Boss Rush), then `428430E9` (story EXTREME; story HARD's bosses at normal speed), then `AEC0F830` (ORIGINAL, and the difficulties explained in the menus).

**New: EXTREME Boss Rush**
- A third difficulty in the Boss Rush menu, under HARD. The bosses move as fast as on story HARD: an
  extra update every other frame (movement, attacks, firing) when the frame has time to spare, so no extra
  slowdown, with the same short pause after each hit you land. On top of HARD's rules: you take double
  damage, the bosses take less (about 1.5 times their health), and you start without the Maverick weapons.
- NORMAL and HARD Boss Rush are unchanged.

**New: EXTREME for the story**
- A third choice after GAME START, under HARD. HARD's rules (double damage to you, tougher bosses) plus:
  - the bosses as fast as EXTREME Boss Rush (up to 1.5 times as fast), solo and in co-op;
  - playing alone, the other enemies move 1.25 times as fast outside boss fights (an extra update one
    frame in four, staggered between enemies, only when the frame has time to spare: no added slowdown).
    With player 2 or the CPU helper in, the other enemies keep their normal speed: in co-op the frame is
    already nearly full, and the boost doubled the slowdown in some stages.

**Changed: the difficulty menus**
- NORMAL is now called ORIGINAL (the original game's damage and bosses), in the story and in Boss Rush.
- The option under the cursor is explained on two lines under the menu, before you pick it:
  - story: ORIGINAL "the original game: normal damage and bosses"; HARD "double damage, bosses take
    longer to beat"; EXTREME "HARD + fast bosses; solo: faster enemies too".
  - Boss Rush: ORIGINAL "all 8 weapons, original damage and bosses"; HARD "double damage, tougher bosses,
    no weapons"; EXTREME "HARD + fast bosses. Good luck!"

**Changed: story HARD**
- The bosses move at their normal speed, as on NORMAL (the speed-up moved to EXTREME). HARD keeps
  everything else: double damage to you, tougher bosses.

## v0.54

Patch: `MMX2_Coop_v0.54.bps` (applies to the original Mega Man X2 (USA) ROM, CRC32 `947B0355`). Released:
the final build is `F8FB41AE`. Includes everything in v0.53 below. Test builds: `B5E3F5C9` (the two-player Ride Chaser), then `05F487F0` (smoother, less slowdown), then `EE397A95` (mirrored, the bike's shot, X fixed in the back), then `93F6CDA4` (never looks like he's getting off), then `B0D0446D` (Zero's front-seat sprites in the back), then `423DBF5B` (the back bike's gun), then `5B38033D` (the shot drawn whole), then `2E5A2A0A` (Zero fires while driving, X's charge colors), then `DB23DA73` (Zero's pose when firing, the sandstorm), then `E2ECB4A6` (the sandstorm again, enemy colors at the stage start), then `4F4BD94C` (Zero out of the Ride Armor), then `13844B97` (Zero's G. Crush and I. Tracer), then `35BC19AC` (the G. Crush gauge fills from every hit), then `842F64C2` (G. Crush in co-op), then `2730608A` (no weapon icon under Zero's gauge), then `F8FB41AE` (the icon back under Zero's gauge).

**New: Zero uses G. Crush and I. Tracer**
- With G.CRUSH picked in the pause menu and its gauge full, **Y** makes Zero punch the ground: he winds
  up and holds his fist high while the screen darkens and the sphere closes in, then drives it into the
  floor as the blast goes off, his hair whipping until it's over. It's the game's own Giga Crush (the same
  effects, damage and gauge as X's; the gauge refills the same way); Zero stays on the floor instead of
  floating up as X does. Nine new frames from hansungkee's "Zero X3 Expanded" sheet, in his colors
  (Black Zero's too).
- With I.TRACER picked, **Y** sends out the game's item tracer from Zero, as it does from X.
- Player 1 only (player 2 has no weapon menu). X's own G. Crush and I. Tracer are unchanged.
- The G. Crush gauge (X's and Zero's) now fills from every hit taken, touching an enemy or a boss
  included: 4 of the gauge's 28 a hit, so 7 hits fill it. Before, only hits from enemy shots counted, so
  it barely moved against bosses that mostly ram you. Shots add what they always did. Still needs the
  body part. Story stages and Boss Rush.
- G. Crush in co-op: the move's screen effects came out in the wrong colors (a light-blue and yellow
  sphere instead of pink), the partner's sprite showed through them, and the move ran slower. The
  partner holds sprite memory and colors the effects need. Now the partner steps out while G. Crush runs
  (as he does at a teleporter: his sprite memory and colors handed back, nothing targets him) and comes
  back where he was, with his health, a moment after it ends. X's and Zero's G. Crush both.
- The special weapon's icon under Zero's gauge showed pieces of his sprites (during his combo, his
  charged blast and other big moves): the game keeps that icon in sprite memory that some of Zero's frames
  and his charged blast also use. Now the icon shows as usual, steps aside while one of those frames is up
  (and while his blast is still flying), and is reloaded and back a moment after. It never shows pieces of
  his sprites. Every weapon's icon; X's is unchanged. Measured: no added slowdown outside the busiest
  co-op boss fights, and there about one frame in 600, within the run-to-run variation.

**New: two players on the Ride Chaser** (Overdrive Ostrich's stage)
- When player 1 gets on the Ride Chaser, player 2 (or the CPU helper) rides along on a second bike joined
  to its back: a mirror image of the bike, facing backwards, so there are two seats back to back.
- Player 1 steers, jumps and drives as usual. The one in the back faces backwards and fires the back
  bike's own buster with **Y** (the Ride Chaser's shot, as the driver's, going backwards) at enemies
  coming from behind. **B** hops off the seat and lands back on it.
- X and Zero both work in either seat, drawn with their own riding sprites (Zero's are Kensuyjin33's),
  mirrored. The back bike is a true mirror image of the front one: when the bike rears up in a dash,
  climbs or jumps, the back bike does the same, so the two noses go up together.
- A hit doesn't knock the passenger off: he takes the damage and blinks, as the driver does, and when
  the bike blinks after a hit he blinks with it. When player 1 jumps off or the bike is wrecked, the
  passenger comes off too.
- Only player 1 drives (in the co-op base player 2 never gets on the bike himself). The intro's bike
  ride (a scripted scene) and the Ride Armor aren't shared.
- This was the paused v0.53 work (`zbike2.py`), now on, with these fixes: X on the back
  seat was scrambled or invisible (drawn from the armored sprite set whatever he wore, and cycling
  through the riding poses); the back bike vanished on steep climbs; after the game loaded new graphics
  the passenger showed garbage or nothing until his pose changed.
- Smoother (later in v0.54): the back bike and its rider no longer jump up and down in steps when the
  bike tilts on ramps and in jumps; they ease to the new height a couple of pixels a frame. And less
  slowdown: while the one in the back sits still he is updated every third frame (in between he just
  moves with the bike), the check for the bike when drawing other objects went, so the bike section
  slows down about half as much as before. Measured over the 560 frames of the section (slow frames):

  | | before | now |
  |---|---|---|
  | Zero behind X, sitting still | 10 | 4 |
  | Zero behind X, shooting every 20 frames | 21 | 11 |
  | X behind Zero, sitting still | 23 | 9 |
  | X behind Zero, shooting | 33 | 18 |
  | CPU behind X | 68 | 40 |
  | solo (for comparison) | 0 | 0 |

  What's left is the cost of running a second player at all in a busy part of the stage (the same as
  co-op anywhere else), most of all with the CPU (its thinking) or with Zero driving.
- Mirrored and steadier (later in v0.54):
  - The back bike now copies the front one's tilt instead of lying along the slope (before, a dash
    wheelie tipped the back bike nose-down).
  - Y in the back seat fires the bike's shot instead of the rider's buster (X or Zero, and the CPU).
    X no longer charges on the seat.
  - X in the back seat: often looked like he wasn't on the bike. His pose on the seat never sent its
    tiles up, so after a tilt he was drawn from the last pose's tiles, and after the game moved his
    sprite rows (the busy stretch on the stairs) from an enemy's graphics: garbled bits in the air, or
    nothing. And when the bike blinked after a hit he blinked in the opposite frames, so he showed
    alone, floating behind the bike. All three fixed, and hits no longer throw him off.
  - Never looks like he's getting off, even after a hit: besides hits no longer knocking him off,
    while the game moves his sprite graphics (it needs his space for an enemy; it happens on the
    stairs, often right as an enemy hits) he isn't drawn for those few frames, instead of showing as a
    stray piece of X in the air. Only B (the hop) and player 1 jumping off or the bike being wrecked
    take him off the seat.
- Zero's back-seat sprites: Zero in the back now uses exactly his front-seat riding sprites (Kensuyjin33's), flipped, for each
  tilt, so he sits cleanly going up ramps too. Before, the back seat used other poses of his, and the
  steep one hung below the bike.
- The double bike only with two players in: it already only appears while someone sits in the
  back; now it is also never drawn unless player 2 or the CPU helper is in, and it goes the moment the
  passenger comes off. (Player 2 can't join while player 1 is riding: as everywhere in this mod, he
  joins when player 1 is on foot.)
- The bike's buster from the back seat: when the back rider fires (X or Zero, or the CPU), the back bike now puts its
  own gun out, as the front bike does for the driver, and the shot leaves from its muzzle (before, the
  flash and shot appeared in the air behind a bike with no gun). When the driver fires, the back bike
  stays as it is. Also, while the driver's gun was out, Zero in the back seat lost his riding sprite
  for those frames (a garbled Zero): fixed.
- The bike's shot drawn whole: with two bikes and two riders on the same lines the SNES's
  limit of sprite pieces per line was exceeded, and the shot, drawn first, lost its middle (half a ball,
  bits of the ring). While the double bike is out the shots are now drawn after the bikes, and look as
  with one rider (the first two frames, a small ball at the muzzle, sit behind the gun's tip). The
  front driver's shots are fixed too. Solo is unchanged.
- Zero driving the Ride Chaser fires its gun with Y. (The mod keeps Zero's Y for his saber, so the bike
  never saw the press: Zero could drive but not shoot, since v0.50.) Alone or in co-op.
- Zero driving keeps his riding sprite while the bike fires. The bike's gun frames weren't in his
  pose table, so for those frames he showed other sprites of his (a crouch, a turn). Now each gun
  frame gives the pose of its tilt, as X's riding frames do; he only changes on dashes, ramps and turns.
- The sandstorm in the desert (the game loads its graphics and colors over the partner's):
  - The back-seat rider was hidden about 45 frames while he got new sprite space; now about 5 in
    all. He looks for new space at once instead of waiting for the next 16-frame check, and picks the
    space furthest from where the sandstorm loads its graphics, so the storm no longer pushes him out
    again a moment later.
  - Player 1 vanished with him for a few frames: the partner was drawn in player 1's sprite space on
    alternate frames, and player 1's turns fell on the frames the bike blinked off. No sharing of
    player 1's sprite space while the double bike is out.
  - When the game loads colors into the palette he's using, he moves off it at once (he stayed on it,
    grey or black, in the sandstorm's colors) and isn't drawn for those frames.
  - X's charged shots in the partner's colors after the sandstorm: with every other palette taken he
    ends up on palette 3, the charged shots' palette, and stayed there. He now moves off it as soon as
    another palette frees up (about half a second here).
- Enemies near the stage start in co-op (the scorpion in the desert, for one) showed the partner's
  colors for a moment: he was on a palette the stage was about to load for them, and only noticed
  at the next check. He now moves off a palette the moment anything else uses it, so the enemy shows
  his colors for a few frames at most (before, 16 or more); his own palette is picked last from the
  ones stages load at the start.
- Slowdown, measured again (the earlier test runs had a mistake that made the back-seat X redraw
  himself all the time, inflating the numbers): Zero behind X sitting still 5 / shooting 8, X behind
  Zero sitting still 9 / shooting 21, CPU behind X 21, solo 0 (slow frames in 560).
  - Slowdown is about as before for sitting still; shooting costs a little more (the bike's shot, and
    X now actually drawn): Zero behind X shooting 20, X behind Zero shooting 31, CPU 30.

**Fixed (not bike related)**
- X's charged shots came out in the partner's colors in co-op (reddish with Zero beside X, X's armor colors
  when X is player 2). They draw with sprite palette 3, which the stage loads with their colors but
  nothing draws with until a charge is let go, so the partner, who takes the palette idle the longest,
  took it. He now takes palette 3 only when no other is free. Seen on every stage with a partner;
  solo was never affected.
- Zero with the leg part (Black Zero, with all four parts) was drawn scrambled when he jumped out of the
  Ride Armor, until he landed: the armor gave its rider X's armored sprite set on the way out. It now
  gives Zero his own, getting in and out. Solo and co-op, any stage with a Ride Armor. X is unchanged.

## v0.53

Patch: `MMX2_Coop_v0.53.bps` (applies to the original Mega Man X2 (USA) ROM, CRC32 `947B0355`). Released.
Test builds: `EBEAC279` (FastROM, December 7), `76AF7400` (the boss-color fix), `ABC7D85F` (the
stray-sprite, palette and air-dash fixes), `BB3A7DC8` (X's helmet with
the CPU Zero), `C2473FF0` (Crystal Snail's crystal on player 2), `D2B17141` (the other bosses' grabs and
Wheel Gator's oil), `CF6D2357` (a hit breaks player 2's crystal), `FE11DCDB` (Zero blue after switching), `77DEBD3A` (the partner's arrival, the CPU's distances),
`5FB32976` (the partner X's armor), `AB48A833` (Zero's air dash slash), `E0B3D5AD` (the GBD switch,
the Shoryuken at any health), then `35B72B55` (GBD text moved clear of G.CRUSH, I.TRACER and Zero's parts; Shoryuken in VS).

**Fixed: boss fights in Boss Rush distorted, the bosses' colors changing, with a partner** (since v0.52)
- With player 2 or the CPU helper in, a Boss Rush refight could show the partner in the arena's colors
  (a cyan CPU Zero), stray tiles, and the boss's sprite and colors changing during the fight. Seen in
  Crystal Snail's refight; any refight could get it.
- The cause: the partner draws from three sprite rows and a sprite palette he borrows from the stage
  (ones it hasn't drawn with for a while). When the stage changes he forgets them, since the game
  reloads everything. Since v0.52 Boss Rush runs in one stage (12): each teleporter reloads the room
  without changing the stage, and the partner's code doesn't run during the reload (game mode `$0E`),
  so nothing noticed. In the arena he kept the teleporter room's rows and palette (here palette 3 and
  the rows from `$10`) while the arena loaded the boss's graphics and colors into them.
  Before v0.52 each refight was its own stage, which is why v0.51 was fine.
- Now, when a teleporter starts the reload, the partner gives back what he borrowed, as when he leaves:
  the rows are copied back (before the room loads), the palette is put back, and he stops sharing
  player 1's rows. He stays in, and borrows again in the new room once its rows and palettes have really
  gone unused there (their idle times are reset). The same applies to the story's teleporters in that
  stage.
- Not the cause (both checked): the palette cache for player 1's Zero (a build without it shows the same
  colors), and the graphics spilled into banks BA-BF (every byte the build writes there was `$FF` filler in
  the co-op base). Solo play is unchanged: over 86 save states, 600 frames each, player 1 does exactly the
  same thing, frame by frame, on v0.53 and this build in 84 of them; in the other 2 (Boss Rush and Magna
  Centipede fights) a boss picks a different attack late in the run, because the added code takes a
  little CPU time and the boss's random choices depend on it. (An earlier version of this note said the
  RAM was identical: that test ran both builds in one emulator by mistake, so it compared a build with
  itself.)
- New checks (later in v0.53, in `hud_garbage_test.py`): a hit breaks player 2's crystal; Zero's colors
  reach the screen after switching X/Zero back and forth; the partner arrives safely in Bubble Crab's
  refight; the CPU X comes in armored;
  Zero's dash slash in an air dash; the GBD
  switch; the Shoryuken below full health.
- New checks: `check_all.py` (`harness/boss_palette_test.py`: Crystal Snail's refight with the CPU
  helper, against the same refight solo; and Zero's air dash with no booster), and
  `harness/hud_garbage_test.py` (stray sprites and X's helmet in that refight, and the crystal freezing
  player 2; needs the debug core).

**Fixed: Crystal Snail freezing player 2 put the crystal on player 1** (co-op, story and Boss Rush)
- When Crystal Snail's crystal shot froze player 2, the crystal formed around player 1 instead (player 1
  looked frozen while player 2 stood there frozen), and player 2 couldn't struggle out: the crystal read
  player 1's struggling, so he stayed stuck until it wore off or something hit him.
- The crystal follows "the player" the whole time it holds someone (it takes his place, falls with him,
  watches him struggle), and the game only knows one player. Now a crystal that froze player 2 does all
  of that with player 2: it forms on him where he was hit, and he breaks out by struggling, like player 1.
- Getting hit while frozen breaks the crystal, as it does for player 1. Before, a hit on frozen player 2
  did nothing: the crystal broke only when player 1 got hit, because the moment player 2 was hurt the
  crystal went back to watching player 1.

**Fixed: other bosses holding the wrong player too** (co-op)
- The crystal problem was general: anything that grabs or freezes a player could pick him up and then
  hold, carry and release the other one, since the enemy chooses the nearer player again every frame.
  Checked every boss in co-op with random play, old build against new:
  - Magna Centipede: when his tail grabbed player 2 the part that carries, throws and lets go went for
    player 1, found him free and quit, so player 2 hung in the air for good (1000 frames and more).
  - Flame Stag (Boss Rush): same, player 2 held for up to 1900 frames.
  - Wheel Gator: player 2 held in the air while the gator dragged player 1.
  - Crystal Snail: the crystal (above).
  - Morph Moth, Wire Sponge, Bubble Crab, Overdrive Ostrich and the X-Hunters don't grab; no holds seen.
- Now an enemy that grabs or freezes a player, and any part of it, keeps that player until it lets go.
  Each boss now holds and releases player 2 the way it does player 1 (Magna about 110 frames, Flame Stag
  about 50, Wheel Gator about 140).

**Fixed: Wheel Gator's oil let players sink** (co-op)
- The oil surface only held up player 1, and nobody while the gator was holding someone. So player 2
  kept sinking into the oil and bobbing back, and when the gator grabbed player 2, player 1 sank and
  died. Now both players stand on the oil, except the one the gator is holding. Solo is unchanged.

**Fixed: the partner dying on arrival in Bubble Crab's refight** (Boss Rush, co-op or CPU helper)
- A teleporter didn't move the partner: he kept his spot from the teleporter room, which in Bubble Crab's
  arena is up in the ceiling spikes. The CPU died as soon as he arrived; player 2 could end up standing
  inside the ceiling.
- Now the partner travels with player 1. He stays hidden while player 1 beams in, then appears next to
  him once player 1 lands. Same for every teleporter in that stage, in Boss Rush and in the story's
  final-stage teleporter room (checked: Bubble Crab, Crystal Snail and Magna Centipede's pods in story).

**New: the Green Biker Dude can be switched off**
- Press Select in the pause menu to turn him off or on. The setting shows as GBD ON / GBD OFF at the
  top right of the menu, above your lives, clear of the weapon list (G.CRUSH and I.TRACER keep their rows)
  and of Zero's parts. When he's off, R + dash calls nobody and R switches weapons straight away (no wait
  for a dash). On at power-on.

**Changed: X's Shoryuken works at any health**
- The original game only allows it at full health, so one hit took it away; in Boss Rush (where X always
  has it) that was most of every fight. Now it comes out at any health, for player 1 and player 2 as X,
  in VS mode too.

**New: Zero's dash slash in the air**
- Y during an air dash now gives Zero the same dash slash as on the ground: the saber comes out while he
  dashes and the slash plays out as he falls; it ends when he lands. A charge let go in an air dash gives
  the charged dash slash (it used to be dropped). Works for player 1 and player 2.

**Fixed: the partner as X getting his armor late** (player 1 as Zero, X with armor parts)
- When called (or rejoining), and after a switch that turns him into X, the partner came in with X's
  plain look and got the armor (the helmet) only after his first landing, some time later. He now comes in
  with it. (As before, the partner shows the armored body and helmet but not the separate arm and chest
  pieces, which only player 1 can draw.)

**Changed: the CPU partner gives you more room**
- With nothing to fight he now lets you get up to about 96 px away before he follows (was 64) and only
  dashes to catch up past 160 (was 112). He copies your jumps only when he's right next to you (within
  48 px, was 96), so he doesn't hop along with every jump.
- While fighting he can range further: up to 192 px from you before he comes back (was 150), and he backs
  off from an enemy up to 176 px away from you (was 128).
- He still makes room when he's closer than 32 px, and still comes back next to you if he falls off
  screen or gets far behind. Measured over 5 stages: he spends about 20% of the time 96-160 px away
  (was 3%), jumps a quarter less, and has to be put back next to you less often.

**Fixed: Zero blue after switching back and forth** (solo or co-op, since the v0.52 palette work)
- Switching X -> Zero -> X -> Zero could leave Zero in X's blue until he charged. Seen in Boss Rush, and in
  any stage once X has armor parts. Zero's colors were worked out right, but the game only sends the
  palette to the screen when it thinks something changed, and it compared with the last colors it had
  worked out, not with what was on screen. Switching back to Zero gives the same result as last time, so
  nothing was sent. Now the palette is sent whenever his colors on screen actually change.

**Fixed: X losing his helmet with the CPU Zero (or player 2) around**
- Now and then (more often in Boss Rush) X's armored look dropped back to his plain one after a landing,
  so his helmet was gone until his next dash. The mod keeps a "which player is being run" flag; the v0.52
  fix set it back to player 1 after player 2 was drawn, but the partner isn't drawn on every frame (for
  instance just after a teleporter, until he has a palette again), and then the flag still said
  "player 2" when X's update began. X's landing asked "is this player Zero?" and got the partner's answer.
  The flag now follows the partner exactly: player 2 only while his update or drawing is running.

**Fixed: stray sprites in Boss Rush refights with a partner** (since v0.52)
- Small blocks could show near the top-left of the screen and around the arena, and the partner's
  health bar disappeared. His bar's sprites were being written over in teleporter refights, and since
  v0.52 nothing put them back. Now his bar is saved after it's drawn and put back each frame in that
  stage. (Rebuilding it every frame, as the old Boss Rush did, cost too much: more lag in co-op.)

**Fixed: the partner borrowing a boss's palette before the boss uses it**
- He takes a sprite palette nothing is drawing with. A boss loads some colors before it uses them
  (Crystal Snail's crystals), so he could take that palette and the crystals came out in his colors
  for a moment. Palettes the game has just loaded are now left alone while another one is free.

**Fixed: stray blocks behind Zero's air dash**
- With the leg part, X's air dash and dash have a booster flame behind his feet. Zero was getting that
  effect too, drawn from his own graphics, so it came out as garbled blocks trailing behind him. Zero
  no longer gets it; X's booster is unchanged.

**Faster: FastROM for the game's own code**
- The co-op base already switched the SNES to its faster ROM speed, but only the main loop used it. The
  game's own long calls still went to the slow copies of the ROM banks, so the object, sprite and
  animation code (about a fifth of everything run from ROM in a busy stage) ran at the old speed.
  Those calls now go to the fast copies (same code, nothing else changes).
- About 5% less work per frame, and much less slowdown in co-op. Lag frames in the timing test
  (`perf.py`), v0.52 → v0.53:
  - co-op X + Zero, Ostrich's stage with enemies: 49 → 22
  - co-op, X-Hunter fortress: 24 → 0
  - co-op, Zero as player 1 (intro stage): 15 → 7
  - co-op, intro stage: 3 → 0
- The header checksum is correct again (the last build step had left it stale).
- The header still says SlowROM (`$FFD5` = `$20`) on purpose: emulators use that byte, with the chip
  type `$F3`, to recognize the Cx4 chip. With `$30` the game starts without the Cx4 and draws no
  sprites. The speed comes from the game's own switch (`$420D`), not from the header.

## v0.52 (December 6, 2026)

Patch: `MMX2_Coop_v0.52.bps` (applies to the original Mega Man X2 (USA) ROM, CRC32 `947B0355`, and contains the whole mod). Full notes: `source/docs/releases/v0.52.md`.

**New: Boss Rush rework**
- **One stage instead of eight.** Boss Rush starts in the X-Hunter base's teleporter room (stage 12) with
  all eight Maverick refights, instead of loading each boss's own stage. Pick the bosses in any order;
  you come back to the room after each one.
- **Then the finale.** After the eighth refight (Sigma's message and the escape), you drop straight into
  Sigma's room in the Central Computer: first **Zero** (the CPU Zero from VS mode, with his own HP bar),
  then **Sigma**, the **Sigma Virus**, and the ending and credits. No boss intro card on the way.
  Dying to Zero brings him back; once he's beaten, a death against Sigma brings back Sigma only.
- **Green Biker Dude in Boss Rush:** R + dash works once per fight (the summon comes back every time
  you go through a teleporter). He works in all eight refight rooms.
- **X or Zero in Boss Rush:** Select switches between them, as in the story (it was turned off in Boss Rush).
- **No partner menu.** Boss Rush starts right after NORMAL / HARD. For a partner, call the CPU helper from
  the pause menu (Start, then L) as in the story; player 2 can join as usual.
- **Difficulty:**
  - **Normal:** all eight Maverick weapons, full (as in the game's own last stages).
  - **Hard:** buster only, and the story mode's Hard damage: you take double damage, bosses take 2/3
    of yours (about 1.5x their HP). Story Hard's boss speed-up is not used in Boss Rush yet.
  - (Before this, choosing Hard in Boss Rush changed nothing: its boss order was the same as Normal's.)

**New: Zero's 3-hit saber combo with X5's swings (Hu, Ha, Ho)**
- Zero's body is still X2's; only the blades are new. Each swing uses the blades from Mega Man X5's
  ground combo: white crescents with a green edge that start narrow at the hilt and widen out, and
  trails that thin out at the end of each slash.
  - **Slash 1:** a flick behind him, the crescent overhead, the big crescent in front, a green curl,
    then the trail fading low (X5's first slash).
  - **Slash 2:** X2's rising swing, with X5's crescents turned to follow it upward (white edge leading).
  - **Slash 3:** X5's big finishing sweep: two wind-up flicks, the giant crescent, the "C", the low
    crescent and the fading trails.
- The blade comes out of the hilt in every frame, including the fading trails at the end (in X2 the last
  pieces of slash 3 flew off on their own).
- The fading trail after each slash lasts a little longer, as in X5. The next slash, a dash or a jump still
  cuts it short at once, so the combo isn't any slower. The swings, hit boxes and damage are unchanged.
- **No more mashing through the combo:** slash 3 now plays to its end (14 frames after the swing) before
  Y starts slash 1 again. Before, Y restarted the combo on the very first frame after the swing, so
  mashing Y looped it and cut slash 3's trail off at once. Dashing, jumping and moving still cancel the
  end of slash 3 right away.

**Fixed: Zero's dash slash cut short**
- Slashing during a dash stopped the swing the moment the dash ended (letting go of dash, or the dash
  running out), so a quick dash slash showed its blade for a frame or two. The swing now plays out
  while Zero slides to a stop, and each of its four blade drawings stays a frame longer (the swing
  takes 18 frames instead of 14). Holding dash or jumping out of it works as before.

**New: Zero's third charge with the buster part**
- With the buster (arm) part, Zero's charge goes one level further, as X's does (about 2.5 seconds of
  holding Y). Letting go then fires a **yellow saber wave**: the green wave's shape in the yellow blast's
  colors, his green saber wave and his yellow blast combined. It works standing, jumping, dashing and on
  walls, and for player 2's Zero.
- **Damage of Zero's hits** (per hit; the saber waves' own swing counts as a saber hit, the projectile
  from its launch on; every hit of the yellow blast counts as the blast; "boss" = the boss with the HP bar and its parts; small enemies that show up during a
  boss fight take the regular-enemy values):

  | | Regular enemies | Bosses |
  |---|---|---|
  | Saber slash (combo, jump, dash, wall) | 4 | the game's value for that boss (Magna Centipede: 2) |
  | Green saber wave (level 1) | 4 | the game's value (as the saber) |
  | Yellow blast (level 2) | the game's value (8 for most) | 4 |
  | Yellow saber wave (level 3, buster part) | 1.5x the game's value (12 for most) | 6 |

  Enemies the saber can't hurt still can't be hurt; story Hard and Boss Rush Hard still take 2/3 from bosses.
- Without the buster part nothing changes: the charge stops at the yellow blast.
- **The yellow blast (standing charge, level 2) is fired from Zero's buster**, the way CPU Zero fires it:
  he pulls his arm back (6 frames), then thrusts the buster forward with his hair whipping back as the blast
  leaves, and his hair settles before he returns to his stance. No saber swing any more. The poses are cut
  from CPU Zero's own charged shot (art/zero_buster.png).
- **The jumping, dashing and wall yellow blasts are fired from the buster too.** In the air and in the dash
  Zero keeps his own pose (hair, legs) with the saber arm swapped for his buster arm; on the wall he uses his
  wall-shot pose. The saber swing before the shot is gone: the shot comes out 2 frames sooner (3 frames in
  the air and in the dash, 2 on the wall after he grabs it). The green wave and the yellow saber wave still
  come from the saber.
- **Less work per frame when player 1 is Zero.** The game turns player 1's colors into Zero's every
  frame (and in co-op puts X's colors back and redoes it every frame). Each color now keeps its last
  result and is only worked out again when it or Zero's armor parts change: about 370 fewer CPU
  instructions a frame (solo Zero: about 4 scanlines less work a frame). Same colors on screen.
- Zero's other moves (charged shot and charged wave, jump, dash, dash jump and wall slide slashes) are
  unchanged. They share a few drawings with the combo, so the combo uses its own copies.
- Limits: each of Zero's drawings has 48 tiles of sprite memory, and Zero's body takes about half. The
  biggest crescents (slash 1's in front, slash 3's giant one and its "C") are drawn at 55 to 85% of X5's
  size so they fit.

**Fixed**
- **X came back red (or in black Zero's colors) after switching from Zero** (since v0.49). The swap only
  put back the colors that still matched Zero's at the moment of the switch; while Zero is out the game
  keeps reloading the player's palette (charging, weapon colors), so some colors stayed Zero's. And with
  armor parts, nothing sent the colors to the screen. Switching back now loads X's palette the way the
  game does (his weapon's colors, armor or not) and sends it to the screen.
- **X lost his helmet after the auto-charge button** with the CPU helper or player 2 around (since v0.49).
  The mod's "which player is this" flag still said player 2 at the start of player 1's update, so the
  armor check answered for the partner (Zero) and gave X Zero's plain look. The flag is now set back to
  player 1 as soon as player 2's update ends.
- **The CPU helper (or player 2) came back as Zero in pieces after switching** (with armor parts; seen in
  Boss Rush). As X he takes X's armored sprite set; when he turned back into Zero nothing cleared it, so
  Zero was drawn with X's set. Switching now gives him Zero's plain set, as it already did for player 1.
- (A purple X after switching in Magna Centipede's fight is the game's own effect: Magna's tail "hack"
  tints the player it caught, and it carries over to the other character.)

**Faster**
- Co-op: player 2's color check takes a quick path when nothing changed (same stage, colors already
  right), so co-op is back to its earlier speed in the busy places measured.

**Still to check in play**
- The ending after the Sigma Virus (tested by triggering the stage clear; the fight itself wasn't
  finished in the automated tests), Boss Rush with the CPU X partner, and Boss Rush as Zero.

**Planned**
- Extreme Boss Rush: buster only and faster bosses (menu value 2 is free for it).

## v0.51

**New**
- **Zero in the Ride Armor:** he sits in it as himself (Kensuyjin33's head-and-shoulders poses) instead of X's head in his colors. Five poses over the 32 rider frames, placed where X's head goes. His armor colors show in it too. X is unchanged.

**Patches**
- `MMX2_Coop_v0.51.bps` now applies to the original Mega Man X2 (USA) ROM (CRC32 `947B0355`) and contains the whole mod.

**Not tested**
- Getting out of the Ride Armor, and the Ride Armor in Wheel Gator's stage (same armor).

## v0.50

**New**
- **Zero rides the Ride Chaser in his own poses** (Kensuyjin33's): level, both tilts and the turn, lined up with the game's bike. His armor colors show on the bike too. X is unchanged.

**Not done yet**
- Zero in the Ride Armor: done in v0.51.

## v0.49

**New**
- **Zero's armor:** Zero gets a step darker with each armor part (deep red, darker, near black) and is black Zero with all four, as in the MMX3 mod. Player 2's Zero too. Hit flashes and the charge glow still show.
- **Select with armor:** Select switches X and Zero even after X has armor parts. Zero comes in with his own look; X comes back in his armor.
- **Double jump somersault:** Zero rolls into a somersault (no saber) on his double jump, turning the way he faces. A saber swing in the air takes over; landing ends it.

**Fixed**
- **Zero showed up in pieces after taking X's armored look.** Landing, a new life, an armor capsule and player 2 joining all gave the player X's armored look (and X's armor-piece sprites), Zero included. They now leave Zero alone.

**Known issue**
- Co-op: player 2's Zero can show scrambled in the X-Hunter fortress. The rows of sprite memory picked for him there are used by the stage's sprites.

## The co-op base

`patches/base.bps` turns the original ROM into the co-op base (CRC32 `97FC3C62`), which every version above
builds on. The versions below are summarized from the old README's "New in" sections, newest first.

**Fixed**
- Calling the CPU partner as X froze the game in v0.48 (the double jump's check returned with the CPU's
  registers in the wrong size). The CPU Zero beams in and plays as in v0.47 again.

## v0.48

**New**
- **Zero's double jump:** press jump again in the air (once per jump, back when he lands or touches a
  wall) for a second full-height jump, up to about 100 px in all. A spin slash keeps spinning through it.
  Player 2's Zero and player 1 as Zero have it; X and the CPU Zero don't.

## v0.47

**New**
- **Zero's spin slash**, as in the X3 mod: tap Y in the air (no charge) and he spins with his saber
  until he lands (or 7 turns). The blade hits all around him. Same for player 2, player 1 as Zero and the
  CPU Zero. Charged slashes in the air are unchanged.
- Frames from hansungkee's "Zero (X3, Expanded)" sheet (with Justin3009 and Maverick Blue Warrior), in
  X2 Zero's colors.

## v0.46

**New**
- **The CPU partner is the other character**, as in the X3 mod: CPU Zero when you're X, CPU X when
  you're Zero (and he swaps when you do). As Zero he slashes weak enemies up close and throws charged
  slashes at bosses.
- **He gives you room:** with nothing to fight he stays 32-64 px away, steps back if closer, and goes
  round to your other side if a wall is behind him.
- **No more hovering beside you on walls:** he only copies jumps you make from the ground, and only jumps
  up to you when you stand on something higher. The 3-second warp still brings him up shafts.

## v0.45.1

**Fixed**
- A half-charged wall slash's crescent turned into the yellow blast once Zero's slash ended. It stays the
  green crescent, with its full hit box, until it leaves the screen.

## v0.45

**New**
- **Faster bosses on HARD (story):** the boss gets an extra update every other frame (up to 1.5 times as
  fast: movement, attacks, firing), only when the frame has time to spare, so no extra slowdown. Its
  after-hit invincibility stays about a second, and Zero's combo still lands. Not in NORMAL, Boss Rush
  or VS mode.

## v0.44

**New**
- Zero's hair stays over his back on the plain wall slash too, as on the charged ones since v0.43.

## v0.43

**New**
- The crescent wave hits with its whole height (58 px, was the buster shot's 36).
- Zero keeps his hair through the half and full charged wall slashes.

## v0.42

**New**
- **Kensuyjin33's wall slash:** on a wall, Y cuts away from it with a wide green sweep while he keeps
  sliding. Charged releases on a wall use the same cut, then the wave or blast leaves the sweep.
- **Kensuyjin33's crescent** is the half-charge saber wave everywhere (ground, air, dash, wall), in
  Zero's saber colors.

**Fixed**
- A light blue in a few of Zero's sheet pixels wasn't on his palette and showed see-through.

## v0.41

**New**
- **The Green Biker Dude:** press R and dash together and the intro stage's green Hunter rides out on his
  Ride Chaser, the way you face or press. The first enemy he touches takes 8 damage (through the game's
  own damage code), and he blows up. Small enemies he destroys don't stop him; against a boss that's
  flashing he holds for up to a second and a half.
- Once per player per stage (once per Maverick in Boss Rush). Not in VS mode, and the CPU never calls
  him. If there's no room for him (a shot slot, a palette, sprite rows), the call isn't used up.
- His graphics are unpacked from your ROM at power-on, in rows and a palette he borrows and puts back.
- R alone still switches weapons for X, 1 to 4 frames later than before.

## v0.40

**Fixed**
- Garbled tiles around Zero in slashes and dashes (X's dash flame and charge sparkles loaded over his
  tiles). Those X effects aren't drawn for Zero.
- Zero faced away from the wall as he grabbed it and kicked off. He now faces it, as X does.
- Zero sank 8 px into the floor for a few frames after an air slash.
- The intro stage boss turned invulnerable after Zero's combo, and the fight could hang the game (a
  boss timer set to 0 instead of its last frame, and RAM records not cleared at power-on).

**New**
- A slash while sliding down a wall.

## v0.39

**New**
- **Zero has no buster:** Y is the saber (tap to slash, hold to charge); X switches auto-charge, as for X.
- **Auto-charge works for Zero:** a press at half or full charge lets the charged slash go.
- **Saber waves fly as far as X's shots** (6 px a frame, until they leave the screen) and hit all the way.

**Fixed**
- Zero's sprite garbled in the 3-hit combo (too many tiles a frame). Only the changed tiles are sent now,
  38% less over all the slashes.
- Zero kept glowing after a charged release.

## v0.38

**New**
- The air, wall and dash charged slashes use the ground charged slash's own animation and light trail.
  Half charge throws the green crescent, full charge the yellow blast, everywhere.

## v0.37

**New**
- Light trails on the quick charged cuts (air, wall, dash).

**Fixed**
- Zero faced into the wall when shooting from it and kicking off it.

## v0.36

**New**
- **The charged slash anywhere:** on the ground, in a jump or fall, on a wall, or in a dash. The wave
  flies on from where it left Zero and hits along its whole flight.

## v0.35

**New**
- **Two charge levels:** half charge throws the green crescent; full charge (about 1.5 s) throws the big
  yellow blast the game's own Zero fires, in Zero's colors.

## v0.34

**New**
- **Zero's charged saber wave:** hold Y to charge (he glows like X's buster), let go on the ground and a
  green crescent of saber light flies from the third slash.

## v0.33 to v0.33.6

**New** (the 3-hit combo's look)
- v0.33: hits 2 and 3 move his whole body (more arm poses, a full sweep for hit 3); his feet stay planted.
- v0.33.1: his feet stay put through the whole ground combo (poses lined up by his back foot).
- v0.33.2-v0.33.6: hit 3's finish reworked step by step: a solid swoosh head, light filling the wedge
  under it, one unbroken shape of light, a follow-through curving forward and down, and a light that
  changes every frame with an in-between pose for the drop.

## v0.32 to v0.32.4

**New**
- v0.32: the blade is drawn on the hilt (no light hanging off his fist), swings built frame by frame at
  60 fps, hit boxes following the blade, and the "every slash counts" scan only while the blade is out.
- v0.32.1: a steady blade (no wiggle in angle or length).
- v0.32.2: the blade moves only when his arm changes pose, as the original games animate it; hits follow
  the trail (no more glancing off Crystal Snail's shell).
- v0.32.3: hit 3's blade comes out of his fist, and its hit box follows it.
- v0.32.4: hit 3's trail stays about twice as long.

## v0.31 to v0.31.2

**New**
- v0.31: the combo goes down, up, across: hit 1 down to the floor, hit 2 up over his head, hit 3 a level
  cut with the biggest reach.
- v0.31.1: no hop in the third slash (his planted lunge).
- v0.31.2: every slash a frame longer, and each hit of the combo puts out a fresh blade (hit 2 could miss
  on some bosses).

## v0.30

**New**
- Slashes about 25% faster.
- **Every slash counts:** Zero's next slash clears a boss's after-hit flash timer, so all three hits of
  the combo do damage.

## v0.29

**New**
- The saber is 25% longer, with the hit boxes moved out to match.

## v0.28 to v0.28.3

**New**
- v0.28: the first slash's widest frame is back (more reach), swings sweep on and fade out smoothly,
  his body holds still between poses, and each pose has its own hit box.
- v0.28.1-v0.28.3: a cleaner third slash (one blade at a time), no hitch at its end, a shorter wind-down,
  and moving out of any swing's wind-down.

## v0.27

**New**
- **Zero's 3-hit saber combo**, as in X4-X6: press Y again during a swing to chain the next hit.
- A swing sound on every saber swing (Sonic Slicer's cut).

**Fixed**
- A single Y press could count twice.

## v0.26

**New**
- **Player 2 picks up items** (health, weapon energy, 1-ups).
- A longer saber swing.
- A rejoin prompt: player 2's empty health bar blinks when Start on controller 2 can bring him back.
- Player 2 is put back on screen after 1.5 seconds out of view.
- **Tougher bosses in co-op:** with two players in, bosses take 2/3 damage.
- The pause menu says Z.BUSTER for Zero.

**Fixed**
- Zero faced into the wall in some wall poses.
- The CPU partner (and player 2 joining) showed garbled for half a second.
- Wheel Gator drawn with player 2's tiles for long stretches.

## v0.25 and v0.25.1

**New**
- The pause menu shows Zero (his portrait and head) when he's player 1.
- A Z on Zero's health bar emblem (v0.25.1).
- Less flicker in Crystal Snail's and Flame Stag's rooms (player 2 borrows sprite rows better), and a
  little more speed.

## v0.24

**Fixed** (a full sweep)
- The game froze on the title from a cold boot whenever RAM didn't start as zeros (back to v0.9 at least).
- A swap during a saber swing could stop a player from firing the buster for the rest of the stage.
- Player 2's X is blue again when you're Zero (one X on screen).
- Zero as player 1 scrambled the READY letters and the password screen.
- Colors and graphics leaving the pause menu.

**Faster**
- Co-op boss rooms about 78% → 80% of full speed on average.

## v0.23

**New**
- **Swap X and Zero with Select** (controller 1) in a story stage, as in the X3 mod. In co-op player 2
  swaps with you, and health goes with the character. The story only.

## v0.22

**New**
- **Zero's Z-Saber** for player 2 (Y): a ground slash, an air slash and a dash slash, from Kensuyjin33's
  sheet. His buster moved to X.

**Fixed**
- Zero showed as a blue X for a second after joining; Zero invisible or flickering in shared-row rooms;
  a scrambled frame when he moved rows; older savestates.

## v0.21

**New**
- **Player 2 is Zero** (when a person plays him): he moves exactly as X does, with Kensuyjin33's sprites
  for each of X's 113 frames and his own colors. The CPU partner and VS mode's CPU X stay X.

## v0.20 and v0.20.1

**Fixed**
- Horizontal streaks across the top of the screen for a frame after slowdown (HDMA started mid-picture).
- Older savestates repair themselves (player 2 black, streaks back).

## v0.19

**New**
- **VS mode: YOU VS BOTH** — CPU Zero and CPU X together against you.

## v0.18

**New**
- **VS mode: CPU X** as an opponent, with EASY / NORMAL / HARD.

**Fixed**
- Two VS charge bugs (a charged shot that hit couldn't be fired again; player 2 couldn't charge from
  round 2).

## v0.17

**New**
- The CPU partner climbs ladders after you and follows you down drops.
- A little more speed (two of the game's object loops unrolled).

## v0.16

**New**
- **CPU ZERO levels:** EASY (half damage), NORMAL, HARD (double damage, takes 2/3, black armor).

## v0.15

**Fixed**
- In VS against player 2, the players lost the ability to shoot after a few hits; VS hits used the wrong
  hit boxes.

**New**
- The Shoryuken hurts player 2 in VS mode; a shorter flinch in every mode (as the X3 mod); player 2 goes
  down in a flash and smoke.

## v0.14

**New**
- X has the Shoryuken from the start of Boss Rush and in every VS match.

## v0.13

**New**
- Boss Rush: each Maverick in his own stage's boss room, and a PARTNER (SOLO / CPU X) choice.

## v0.12 and v0.12.1

**New**
- **A CPU partner:** pause, press L, and a computer-played X joins as player 2 (L again sends him away; a
  press on controller 2 hands him to a person). v0.12.1 made him smarter and more aggressive.
- **VS against CPU ZERO:** a talk before every round, rounds reset in place, losing a round doesn't cost
  a life.

**Removed**
- P2 AS ZERO (v0.10-v0.11): the VS opponent menu is back to PLAYER 2 / CPU ZERO.

## v0.10 and v0.11

**New**
- A P2 AS ZERO option in VS mode (removed in v0.12: there was no Zero animation art yet).

## v0.9 and v0.9.1

**New**
- **HARD** for the story (double damage, bosses take 2/3), **auto-charge** on X for each player, and the
  title menu sounds, from the X3 mod.
- A talk before a VS match's first round (v0.9.1).

**Fixed** (v0.9.1)
- Back to the title after a VS match; CPU Zero's round 2 never ending; the music stopping in VS rounds.

## v0.8

**New**
- **VS mode: CPU ZERO**, X2's own final-stage Zero as your opponent, best of three.

## v0.7

**New**
- **VS MODE:** armor or none, eight arenas (or random), and the music, then a best-of-three match between
  two X's.

## v0.6

**New**
- Boss Rush goes on after the eight Mavericks: the three X-Hunter stages, then the final stage's
  rematches, Zero and Sigma, through to the ending.

## v0.5

**New**
- **The X3 mod's title menu:** GAME START / BOSS RUSH / PASS WORD / OPTION MODE, with FINAL MIX MOD under
  the logo; B goes back on submenus.
- **BOSS RUSH:** armor or none, NORMAL / HARD, every stage at its boss door with all heart tanks, several
  Mavericks chained in one room, weapons given as you go. Player 2 can join.

**Fixed**
- The mod's RAM moved to `$7F:9000-$7F:9FFF` (a big graphics set could overwrite player 2's state).

## v0.4

**New**
- **Speed:** FastROM on, the main loop and object updates moved to the fast mirror, less per-frame work
  for player 2. Normal stages run at full speed in co-op; boss rooms 63-90%.

**Fixed**
- Player 2 keeping the wrong colors when the game loaded a palette into his slot.

## v0.3

**New**
- **Boss fights in co-op:** both players go through boss doors, player 2's health bar moves left of the
  boss bar, the boss aims at the nearer player, and the stage ends normally after the kill.
- In busy boss rooms with no free sprite rows, the two X's share player 1's rows (drawn on alternate frames).

## v0.2

**New**
- Enemies aim at the nearer player; platforms carry player 2.
- Player 2's sprite memory and palette are found as you play (borrowed and given back) instead of a
  per-stage table.

**Fixed**
- Player 2 dropping out when player 1 slides down a slope.

## v0.1

- The first co-op build, porting the Mega Man X3 co-op mod to X2: player 2 joins as a second X (Start on
  controller 2), in red-for-blue armor to tell the two apart. (The old README has no separate notes for it.)

Zero's sprites throughout are Kensuyjin33's; the spin slash and somersault frames are hansungkee's
"Zero (X3, Expanded)" (with Justin3009 and Maverick Blue Warrior).

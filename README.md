# Odd Endermen

**Beta.** Three new endermen for Minecraft servers, nearly black from a distance, with their eyes shut. Until you
look at them. They work for Java and Bedrock players on the same server.

| | | |
|---|---|---|
| ![The Slender One](cards/slender-one.png) | ![The Folded One](cards/folded-one.png) | ![The Unraveled One](cards/unraveled-one.png) |

## Who's who

Leave them alone and they leave you alone. Stare at one and his eyes and mouth open, bright purple, and he comes for you.
Health, damage, teleporting and drops are the same as an ordinary enderman's.

- **The Slender One** is the tall one. He raises his arms over his head when he's angry, then claws at you, left and right in
  turn. He still walks off with your blocks. Under a low roof he brings his arms down and reaches for you instead.
- **The Folded One** goes about on all fours and fits wherever you fit, so a low roof won't save you. When he's angry he sinks
  down, then he jumps and bites. He leaves your blocks alone.
- **The Unraveled One** has no legs, only a tail of ash. He floats, and he makes no footsteps. He leaves your blocks alone too.

When they teleport, the wind takes them apart, and they gather again on the other side in about a second.

Good to know:

- **They only appear when an operator types a command.** Your ordinary endermen don't change.
- They're gone after a restart, or when nobody is near enough to keep that part of the world loaded.
- They hate water, rain and daylight as much as any enderman.

## Installing

Made for Paper 26.3 and Geyser 2.12.2. Download these from the
[releases page](https://github.com/nufegiyq/odd-endermen/releases) and put them in your server folder:

| File | Goes in |
|---|---|
| `OddEndermen.jar` | `plugins/` |
| `OddEndermenBedrock.jar` | `plugins/Geyser-Spigot/extensions/` |
| `oddenders.mcpack` | `plugins/Geyser-Spigot/packs/` |

Restart the server. Java players are offered the look when they join, straight from the release. Anyone who says
no sees ordinary endermen. If you don't have Bedrock players, you only need `OddEndermen.jar`.

You don't need to download `oddenders-java.zip`. That's the file Java players get by themselves.

## Commands

For operators:

| Command | What it does |
|---|---|
| `/enders come folded` | Brings that one: `slender`, `folded` or `unraveled`. You can add a player's name |
| `/enders crowd 10` | Brings that many, up to 30. You can add which one, or a player's name |
| `/enders show unraveled` | Brings one that stands still, just to look at |
| `/enders stare` | Makes them angry for a few seconds, at nobody |
| `/enders blink` | Makes them teleport a few blocks |
| `/enders block` | Gives the Slender One a block to carry, or takes it away. You can name the block |
| `/enders jump` | Makes the Folded One jump |
| `/enders stay`, `/enders walk` | Makes them stand still, or lets them go |
| `/enders remove` | Removes them all |
| `/enders pack` | Reads the settings again and checks the Java download address |

There can be 40 at once. Endermen ignore you in creative mode, so switch to survival for a fight.

## What's been tested, and what hasn't

This is version 0.5.2, a beta. Try it on a test server first, and keep backups.

- **Tested in a real Java game:** how they look and move, in an earlier version.
- **Tested with pretend Java players:** the stare, the fights, teleporting, carrying a block, daylight, being beaten, blocks
  and stairs, ladders, fences, low roofs, the Nether and its portals, and that nothing is left behind. Thirty at once
  took about 7 of the 50 milliseconds a server has for each tick.
- **Not tested on a real Bedrock device:** any of them. If you try one on a phone, tablet or console, please say how he looks.
- **Not tested:** lava, vines and scaffolding.
- **Known:** in a passage one block wide the Slender One's elbows go into the walls. In a chase down stairs his feet can miss
  a step for a moment.

Something odd? Please open an issue.

## Building them yourself

Needs Python 3, Java 25, and a Paper server that has been started once with Geyser installed.

    bash build.sh /path/to/your/paper-server

| Folder or file | What it is |
|---|---|
| `plug/` | The Paper plugin: what they do, and the moving pieces Java players see |
| `ext/` | A small Geyser extension, so Bedrock players see their own bodies |
| `motion.py`, `crawl.py`, `ghost.py` | How the three of them move, written once for both Java and Bedrock |
| `export.py`, `bedrock.py` | The bodies and the paint, and what turns them into the Java and Bedrock packs |

If you change how they look, your `oddenders-java.zip` will be different, so host your own and set `java-pack-url` in
`plugins/OddEndermen/config.yml`.

## Lookalikes

If you think one of them looks like someone's work, please open an issue here. I'll credit the artist and
reach out to ask their permission.

## Credits

Designed by nufegiyq, built with Claude Code.

## License

Free to use, change and share under the [MIT License](LICENSE), artwork included. Not affiliated with Mojang,
Microsoft, PaperMC or GeyserMC, whose work they run on.

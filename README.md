# Espgaluda II Omake Plus

An unofficial patch for Espgaluda II (Japan, 2005/11/14.MASTER VER.).<br>
This repository holds only source, tools and notes. **No ROM data is included**; you patch your own legally owned dump.

## About

Why did I make this? Because it's fun and for my own personal research to see the capabilities of Claude.<br>
While Claude was used I put effort in making sure there are balanced gameplay.<br>
I did all the testing and planning.

## Omake Changes

- Each bullet cancelled turns straight into a gold gem and scores 40 times a rising count (40, 80, 120 and so on, up to 100 times); the count restarts after kakusei, on death and in a new game
- The current multiplier is part of the HUD, under the gem counters: it appears, moves and disappears with them, at one size (hidden during kakusei)
- With 500 green gems the multiplier is x500 (20,000 per cancelled bullet); dropping below 500 restarts it at x1
- Destroying an enemy turns the bullets within 48 px of it into gold gems, and bullets within 24 px of those cascade (the first 64 spread the chain)
- Enemy bullets within 32 px of player 1's ship move at half speed, with or without kakusei
- Each green gem adds 10 to the shield
- No extra green gem loss after leaving kakusei
- Gold gem limit raised to 9999

## Patching the game

### Web Patcher

Open the **[Web Patcher](https://iamthechuckster.github.io/EspgaludaII_OmakePlus/)** (`index.html`) and drop in your `espgal2.zip`. It checks the CRCs and builds `espgal2omk.zip`. Everything runs in your browser; nothing is uploaded.

### With Python

Put `espgal2.zip` in `roms/` and run `python patch.py`. Output goes to `work/out/` with the same ROMs as the web patcher (the compressed ZIPs themselves may differ slightly between the two).

## Testing

This patch was tested with MAME 0.289 and Mister FPGA.<br>
It may even work on a PCB but do so on your own risk.

## Credits

- [IAmTheChuckster](https://github.com/IAmTheChuckster) — project, testing
- [Claude](https://claude.ai) (Anthropic) — reverse engineering and web patcher code
- CV1k core for the MiSTer FPGA by [Raki](https://www.patreon.com/c/ikamusume/posts)

## Disclaimer

This repository contains a fan-made patch for research and technical analysis. The repository does not intentionally distribute the original game ROM, executable, or game assets. Users must obtain their own copy of the original game. This project is unofficial and is not affiliated with, endorsed by, or authorized by CAVE. All rights to the original game and its associated intellectual property remain with their respective rights holders. No license to third-party copyrighted material is granted by this repository.

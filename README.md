# Espgaluda II Omake Plus

An unofficial patch for Espgaluda II (Japan, 2005/11/14.MASTER VER.).<br>
This repository holds only source, tools and notes. **No ROM data is included**; you patch your own legally owned dump.

## About

Why did I make this? Because it's fun and for my own personal research to see the capabilities of Claude.<br>
While Claude was used I put effort in making sure there are balanced gameplay.<br>
I did all the testing and planning.

## Change Notes

### Build 1 — 2026/12/5

- Boot screen and warning footer show the build date and number
- New warning screen message
- Title screen: `SALE BY AMI` is now `NOT FOR SALE`

## Patching the game

### Web Patcher

Open the **[Web Patcher](https://iamthechuckster.github.io/EspgaludaII_OmakePlus/)** (`index.html`) and drop in your `espgal2.zip`. It checks the CRCs and builds `espgal2omk.zip`. Everything runs in your browser; nothing is uploaded.

### With Python

Put `espgal2.zip` in `roms/` and run `python patch.py`. Output goes to `work/out/` and matches the web patcher byte for byte.

## Testing

Build 1 was tested with MAME 0.289 and MiSTer FPGA<br>
It may even work on a PCB but do so on your own risk.

## Credits

- [IAmTheChuckster](https://github.com/IAmTheChuckster) — project, testing
- [Claude](https://claude.ai) (Anthropic) — reverse engineering and web patcher code
- CV1k core for the MiSTer FPGA by [Raki](https://www.patreon.com/c/ikamusume/posts)

## Disclaimer

This repository contains a fan-made patch for research and technical analysis. The repository does not intentionally distribute the original game ROM, executable, or game assets. Users must obtain their own copy of the original game. This project is unofficial and is not affiliated with, endorsed by, or authorized by CAVE. All rights to the original game and its associated intellectual property remain with their respective rights holders. No license to third-party copyrighted material is granted by this repository.

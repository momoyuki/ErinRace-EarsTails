# Papyrus Compiler

`papyrus.exe` is the Windows binary from [russo-2025/papyrus-compiler](https://github.com/russo-2025/papyrus-compiler), release `2026.03.15` (v0.0.4, commit `456458c`). It is distributed under the MIT license in `LICENSE`.

SHA-256 of `papyrus.exe`:
`4DDBDE0B4A2BB7DF42CC308F7044E306A3A0A480A49F663C55CDF9AEDAD026AA`

`headers/RaceMenuBase.psc`, `headers/ColorForm.psc`, and `headers/NiOverride.psc` are minimal local declaration files for compiling the Erin RaceMenu extension. The build also needs the Skyrim SE `Data/Source/Scripts` files; set `SKYRIM_SOURCE_DIR` if they are installed somewhere other than the default path in `build_erin_racemenu_bundle.py`.

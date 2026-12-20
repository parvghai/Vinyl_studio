Vinyl Studio 1.1.0 adds six ways to guide the next musical phrase. Play a note, choose how closely the model should follow you, and compare different replies without losing your cue.

## What's new

- **Musical memory** follows recurring three-note cues and the rhythm and register of recent replies. Undo, clear and restore keep memory aligned with your composition.
- **Six collaboration modes** let you echo a motif with Follow, vary it with Develop, change direction with Answer, explore new pitches with Surprise, shift register and pace with Contrast, or finish on your cue with Resolve.
- **Creative Freedom** adjusts the balance between familiar patterns and exploration. Use the dial, mouse wheel or arrow keys. The default is Develop at 50%.
- **Ranked replies** compare three model samples and one motif-based variation. Only the selected phrase is added to your composition.
- **Session logs** save the mode, freedom setting, motif and candidate scores. Older sessions still open.

## Install or upgrade

Download **VinylStudio-Setup-v1.1.0-x64.exe** from Assets. Windows 10 and 11 x64 are the targets. Allow about 1 GB of free space. Both trained models and the Python runtime are included. Playback and generation work offline without a dedicated GPU.

The installer is **unsigned**. Download the matching `.sha256` file and compare the hash before running setup. From the download folder, run these commands in PowerShell.

```powershell
Get-FileHash .\VinylStudio-Setup-v1.1.0-x64.exe -Algorithm SHA256
Get-Content .\VinylStudio-Setup-v1.1.0-x64.exe.sha256
```

If you use v1.0.0, save your work, close Vinyl Studio and run the new installer under the same Windows account. Sessions and preferences are stored separately under `%LOCALAPPDATA%\Vinyl Studio\logs`.

## Try it

Play C, E and G on successive turns. Switch to **Follow** and lower Creative Freedom. Choose **Regenerate**, then switch to **Resolve** and regenerate again. The second reply ends on G.

[Windows validation](https://github.com/parvghai/Vinyl_studio/blob/v1.1.0/packaging/windows/VALIDATION.md) · [Changes since v1.0.0](https://github.com/parvghai/Vinyl_studio/compare/v1.0.0...v1.1.0)

# Vinyl Studio v1.1.0 Windows validation

Tested on 20 December 2026 on Windows 11 Pro x64, build 26300. The physical display was 2560 × 1600 at 150% scaling. The [v1.0.0 validation report](https://github.com/parvghai/Vinyl_studio/blob/v1.0.0/packaging/windows/VALIDATION.md) is archived with that release.

## Build and identity

| Item | Value |
| --- | --- |
| Installer | `VinylStudio-Setup-v1.1.0-x64.exe` |
| Size | 217,465,529 bytes |
| SHA-256 | `abc30071d944ec7f690604bdb2d9f825225c68559d5a7c88c11253f632384776` |
| Runtime | Python 3.14.7, Tk 9.0.4, PyTorch 2.15.0+cpu |
| Packaging | PyInstaller 6.22.3 and Inno Setup 7.1.1 |
| Signing | Unsigned installer and application |

The executable reports product version 1.1.0. Both bundled models matched the SHA-256 hashes of the repository checkpoints.

## Local checks

- All ten release unit tests passed across collaboration, display scaling and packaging.
- The packaged application generated replies with both LSTM models. The smoke test checked the dial, four ranked candidates, Resolve ending on C, regeneration, undo, MIDI export and reparse, and restoration of the saved mode and freedom.
- The smoke test exercised Windows MIDI playback scheduling, pause, resume, seeking, display resizing, the circular and timeline views, and a zero-weight LoRA adapter.
- The test process blocked network socket connections. The installed application ran from a separate working directory with Python and developer tools removed from PATH.

## Installation and upgrade

Both a fresh per-user installation and an in-place upgrade from the original v1.0.0 installer passed on the test machine. Each path used a separate temporary directory. Windows reported version 1.1.0 for the installed application and uninstall entry. Both installed runs passed the smoke test without Tk callback errors. The test verified Start menu and desktop shortcuts, then uninstalled the test copy and confirmed removal of the executable, shortcuts and registration.

## Scope

These checks cover the Windows desktop build. They do not measure perceived musical quality or verify a clean OS without Python, Windows 10, ARM64, other physical DPI settings or an offline machine. The wider local research suite retains three obsolete launcher checks for removed command-line flags. Those checks are outside the ten release tests.

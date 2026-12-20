# Contributing to Vinyl Studio

For a bug report, include the app version, Windows version, selected model and the shortest sequence of actions that reproduces the problem. For a feature request, describe the musical result you want and how you would use it during a session.

## Development

Follow the [source setup](../README.md#run-the-latest-source). Run commands from the repository root. If setup created a private environment, use `.\.venv\Scripts\python.exe` in place of `python`.

| Area | Entry points |
| --- | --- |
| Application startup | [main.py](../main.py), [startup.py](../startup.py) |
| Interface and playback | [vinyl_gui.py](../vinyl_gui.py), [gui.py](../gui.py), [midi_player.py](../midi_player.py) |
| Composition and session history | [composition.py](../composition.py), [vinyl_view.py](../vinyl_view.py) |
| Model inference and reply selection | [ml/inference.py](../ml/inference.py), [collaboration.py](../collaboration.py) |

## Test a change

Run the repository tests from a Windows desktop with Tcl/Tk available.

```powershell
python -B -m unittest discover -s tests -p test_collaboration.py
python -B -m unittest discover -s tests -p test_display_config.py
python -B -m unittest discover -s tests -p test_packaging.py
```

For changes to music generation, play C, E and G in sequence. Regenerate the last turn, undo it, then export and restore the session. Check that the human cues, phrase boundaries and playback match the saved composition. Use **Resolve** to check the final pitch against the selected cue.

Describe what changed and which checks you ran in your pull request. For interface changes, include a screenshot if useful. Keep private recordings, session logs, local paths and generated build files out of submissions.

## Build the Windows installer

Use Windows x64, Python 3.14.7 with Tcl/Tk, and Inno Setup 7.1.1. The v1.1.0 build dependency
versions are recorded in `packaging/windows/build-lock.txt`.

```powershell
python -m venv .build-venv
.\.build-venv\Scripts\python.exe -m pip install --extra-index-url https://download.pytorch.org/whl/cpu -r packaging/windows/build-lock.txt
.\packaging\windows\build.ps1 -Python "$PWD\.build-venv\Scripts\python.exe"
.\packaging\windows\verify-install.ps1
```

Pass `-ISCC "C:\path\to\ISCC.exe"` if Inno Setup is installed elsewhere.
The build produces a one-directory app under `dist/VinylStudio`, then an installer and checksum under `release`.
The build script gates installer creation on the packaged smoke test. The installation verification script
performs a temporary installation and uninstall, exercising the installed binary with Python removed from PATH.
It uses the application's normal shortcut and uninstall registration, so run it on a build/test account
without an existing Vinyl Studio installation.

To test an upgrade, place the [original v1.0.0 installer](https://github.com/parvghai/Vinyl_studio/releases/tag/v1.0.0)
in `release` and run `.\packaging\windows\verify-install.ps1 -Upgrade`. This optional local test
verifies the previous installer's SHA-256, installs it in a temporary directory, applies v1.1.0,
checks the installed version and exercises the application before uninstalling it.

`.github/workflows/windows-release.yml` runs the fresh installation checks on Windows and publishes
tag builds only when a release does not already exist. Update version metadata and
[`RELEASE.md`](../packaging/windows/RELEASE.md) before creating future version tags.
Pinned dependencies make the process repeatable; byte-for-byte identical binaries are not guaranteed.

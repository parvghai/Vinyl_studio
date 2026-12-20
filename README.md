# Vinyl Studio

**Compose music one phrase at a time with a local AI partner.**

Play a note and hear a short reply. Keep it, try a variation, or steer the next phrase with another note. Follow the composition on a spinning record or a timeline, then export it as MIDI.

[Download for Windows x64](https://github.com/parvghai/Vinyl_studio/releases/tag/v1.0.0) · [Run the latest source](#run-the-latest-source) · [Explore collaboration modes](#collaboration-modes) · [Contribute](.github/CONTRIBUTING.md)

![Vinyl Studio with note controls, a circular composition view and phrase history](UI.png)

## Choose a version

| | [Windows installer · v1.0.0](https://github.com/parvghai/Vinyl_studio/releases/tag/v1.0.0) | [Source · main](#run-the-latest-source) |
| --- | --- | --- |
| Setup | Standalone Windows x64 installer | Python 3.11+ with Tcl/Tk |
| Included | Two trained models, playback, session restore and MIDI export | All installer features plus musical memory, ranked replies, six collaboration modes and the Creative Freedom dial |
| Best for | Getting started without installing Python | Trying the latest collaboration tools |

Both versions generate music locally and work offline after setup. A GPU is optional.

### Install on Windows

1. Download [VinylStudio-Setup-v1.0.0-x64.exe](https://github.com/parvghai/Vinyl_studio/releases/download/v1.0.0/VinylStudio-Setup-v1.0.0-x64.exe) (217 MB). Allow about 1 GB of free disk space.
2. The installer is **unsigned**. Compare its SHA-256 hash with the [published checksum](https://github.com/parvghai/Vinyl_studio/releases/download/v1.0.0/VinylStudio-Setup-v1.0.0-x64.exe.sha256) before running it.
3. Follow the setup wizard and open **Vinyl Studio** from the Start menu.

```powershell
Get-FileHash .\VinylStudio-Setup-v1.0.0-x64.exe -Algorithm SHA256
```

The installer targets Windows 10 and 11 x64. See the [Windows validation record](packaging/windows/VALIDATION.md) for tested configurations and display scaling. Windows Settings can uninstall the app. Saved sessions and preferences remain under `%LOCALAPPDATA%\Vinyl Studio\logs`.

### Run the latest source

Use 64-bit Python 3.11 or newer with Tcl/Tk on Windows. With Git installed, run the following in PowerShell.

```powershell
git clone https://github.com/parvghai/Vinyl_studio.git
cd Vinyl_studio
python main.py
```

Both trained models are included. If dependencies are missing, the first launch installs them into a private `.venv`. Keep your internet connection available during setup. If setup is interrupted, run `python main.py` again and check `setup.log` for details.

## Compose your first phrase

1. Press **C** and listen to the reply. Press **E**, then **G**, waiting for each reply.
2. Select a phrase in **Phrase History** to hear it again. Switch to **Timeline** to inspect the timing.
3. Use **Regenerate** to replace the last reply while keeping your cue. **Undo** removes the entire last turn.
4. Choose **Export MIDI** to continue in a music editor. To resume in Vinyl Studio, export the interaction log and open it with **Restore session**.

**Generation Settings** controls the model, duration, tempo and temperature. Playback uses the Windows MIDI synthesizer with a local tone fallback.

## Collaboration modes

Available in the source version. Start with **Develop** at **50%** freedom. To compare responses to the same cue, switch to **Follow**, lower the dial, and select **Regenerate**. Then try **Surprise** with higher freedom.

| Mode | How the model responds |
| --- | --- |
| Follow | Favors an echo of your remembered notes |
| Develop | Transposes and varies the intervals in your motif |
| Answer | Favors motion opposite to your last pitch change |
| Surprise | Favors pitch classes you have heard less recently |
| Contrast | Looks for a change in register and note density |
| Resolve | Ends the reply on your chosen note |

Drag the **Creative Freedom** dial or use the mouse wheel. With the dial focused, use the arrow keys for small adjustments or **Home** and **End** for the limits. At 50%, the base temperature is unchanged. Higher values encourage novelty and increase sampling temperature.

<details>
<summary>How musical memory and candidate ranking work</summary>

Vinyl Studio remembers the most frequent three-note sequence in your cues, including the current note. Ties favor the most recent sequence. The last four replies provide context for pitch range, recent notes and rhythmic density. Undo, clear and restore all update this context without retraining the model.

Each turn compares three sampled replies and a variation that preserves the first reply's timing and dynamics. The selected reply enters the composition. Each interaction's `metadata.collaboration` in the session JSON records the motif, mode, freedom, effective temperature, candidate scores and zero-based selection index. Restoring a session recalls its last mode and freedom when available.

</details>

## Models and training data

| Model | LSTM layers | Hidden units per layer | File size |
| --- | ---: | ---: | ---: |
| Baseline | 3 | 512 | 24 MB |
| Experimental | 4 | 768 | 72 MB |

Both models were trained on MIDI from [Artificial Audio Multitracks](https://doi.org/10.5281/zenodo.5794629). The [runtime checkpoints](models/runtime/) contain the trained weights and configuration. Sampling can produce a different reply each time.

Optional LoRA adapters are supplied separately. To use one, enable **LoRA**, select **Browse**, and apply a compatible `.pt` file. LoRA starts disabled.

## Project resources

[Development and testing](.github/CONTRIBUTING.md) · [Windows packaging](.github/CONTRIBUTING.md#build-the-windows-installer) · [Report an issue](https://github.com/parvghai/Vinyl_studio/issues/new/choose)

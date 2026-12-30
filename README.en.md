# 🔊 SoundKeeper

**English** · [简体中文](README.zh-CN.md)

<div align="center">

![GitHub release](https://img.shields.io/github/v/release/Deimz/SoundKeeper)
![License](https://img.shields.io/github/license/Deimz/SoundKeeper)
![Platform](https://img.shields.io/badge/platform-Windows-blue)

**Keep your audio devices connected and active**

[Download Latest Release](https://github.com/Deimz/SoundKeeper/releases/latest) | [Report Bug](https://github.com/Deimz/SoundKeeper/issues) | [Request Feature](https://github.com/Deimz/SoundKeeper/issues)

</div>

---

## 📖 About

**SoundKeeper** is a lightweight Windows application that prevents audio devices from entering standby because of silence.

Many soundbars, speakers, and headphones drop out or sleep after a short period without audio. This is common with TV soundbars used on a PC. SoundKeeper plays a very quiet burst of white noise on a timer, through the selected output device, so the device stays awake without an audible tone.

## ✨ Features

- 🔇 **Quiet keep-alive** — White noise at a very low amplitude (0.0001 by default)
- ⏱️ **Timing you can change** — Wait and sound-duration presets in the tray menu
- 🎯 **System tray** — A small icon in the notification area, no main window
- ✅ **One-click toggle** — Pause or resume without quitting
- 🚀 **Start with Windows** — Optional per-user startup registration
- 🌍 **Six languages** — Follow Windows, or choose English, Simplified Chinese, French, Russian, Spanish, or Arabic
- 💾 **Saved preferences** — Timing, language, amplitude, and sample rate survive restarts
- 🎚️ **Automatic sample rate** — Uses the device default, then 44100 Hz and 48000 Hz if needed
- 🟠 **Visible playback errors** — Orange icon, status text, and a retry every five seconds
- 🛡️ **Single instance** — A second launch tells you the app is already running
- 🪶 **Lightweight** — Native tray menus, no extra GUI toolkit

## 📥 Download & Installation

### 💻 For regular users

**No Python required.**

1. Open the [latest release](https://github.com/Deimz/SoundKeeper/releases/latest).
2. Download `SoundKeeper.exe`.
3. Put it in a folder you will keep, then double-click it. There is no installer.
4. A green icon appears in the system tray.
5. Optional: right-click the icon and enable launch at startup.

**[v1.1.0](https://github.com/Deimz/SoundKeeper/releases/tag/v1.1.0)** is the current release. It adds tray timing, six languages, saved preferences, automatic sample-rate selection, and an orange icon when playback fails.

Coming from [v1.0.0](https://github.com/Deimz/SoundKeeper/releases/tag/1.0.0): quit the running instance, then replace `SoundKeeper.exe`. `%APPDATA%\SoundKeeper\config.json` is kept.

GitHub’s automatic **Source code** archive is not the application.

---

### 👨‍💻 For developers

**Requirements**

- Windows 10 or 11
- Python 3.9 or newer

```powershell
git clone https://github.com/Deimz/SoundKeeper.git
cd SoundKeeper

python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe soundkeeper.py
```

Use that virtual environment’s Python directly. Activation is optional. In an editor, select `.venv\Scripts\python.exe` for this project.

## 🎮 Usage

### Quick start

1. Launch `SoundKeeper.exe`, or run `soundkeeper.py`.
2. Find the icon in the system tray.
3. Leave it running. The device should stay awake past its usual silence timeout.

### Tray menu

Right-click the icon:

- **Active** — Keep-alive on or off. Green is active, grey is paused. Resume plays immediately.
- **Launch at Startup** — Register or remove the current user’s Windows login entry.
- **Settings** — Wait duration, sound duration, or restore those two defaults.
- **Language** — Follow the system, or pick a language. The menu updates immediately. Names are shown in their own language.
- **Keep-alive output** — Follow the system default or choose a stereo WASAPI device. For example, keep a Bluetooth speaker awake while other apps play through a TV.
- **Quit** — Stop playback and exit.

An orange icon means playback failed. SoundKeeper checks the output format again and retries every five seconds. Green means playback is not reporting an error. It does not prove that a particular device will refuse to sleep.

### Devices worth trying

Compatibility has to be checked on the real device:

- Soundbars (Samsung, LG, Sony, and others), including TV bars on a PC
- Bluetooth speakers
- Wireless headphones with an aggressive sleep timer
- Bluetooth receivers and amplifiers
- Smart speakers in Bluetooth mode

A device can stay paired in Windows and still enter its own standby.

## ⚙️ Configuration

Change timing and language from the tray. You do not need to edit code or rebuild for those.

| Setting | Options | Default |
| --- | --- | --- |
| Wait | 30 s, 55 s, 4 min 55 s, 9 min 55 s, 14 min 55 s | 55 s |
| Sound duration | 0.01 s, 0.1 s, 1 s | 1 s |
| Language | Follow system, English, 简体中文, Français, Русский, Español, العربية | Follow system |

The wait starts **after** the sound finishes. With the defaults, a new burst starts about every 56 seconds. A longer wait still has to be shorter than the device’s own timeout. A very short burst does not keep every device awake.

### Startup and process count

**Launch at Startup** controls one per-user Windows Run entry. Opening another copy leaves that entry unchanged. If it points elsewhere, choose **Use this copy at startup** to replace it. Uncheck **Launch at Startup** to remove the entry even if it points to an older copy. Exit the old tray app before switching. The local playback log records the launch command.

The folder build keeps one process open between bursts. Keep the EXE and its `_internal` folder together. The standalone EXE also runs a PyInstaller launcher while the tray is open. Both builds briefly start an audio worker for each burst to refresh devices and isolate driver hangs. Samples are generated in blocks of up to 4096 stereo frames without NumPy or OpenBLAS.

### Output selection and playback logs

The device list refreshes on each playback attempt. An empty `output_name` follows Windows. Choosing a device saves its full name. If that name is missing or matches multiple outputs, SoundKeeper retries without playing elsewhere. Once Windows reconnects the device, the next attempt can use it again.

Check `%APPDATA%\SoundKeeper\playback.log` for timestamps, device names, playback settings and errors. The log rotates at 256 KiB and keeps one backup.

### Preferences file

Settings are stored per Windows user in `%APPDATA%\SoundKeeper\config.json`. Exit SoundKeeper before editing the file.

```json
{
  "wait_seconds": 55,
  "duration_seconds": 1.0,
  "amplitude": 0.0001,
  "sample_rate": "auto",
  "language": "auto",
  "output_name": ""
}
```

JSON values are not limited to the menu presets. `wait_seconds` accepts 0.1 to 86400, `duration_seconds` accepts 0.001 to 10, and `amplitude` accepts 0 to 1. Larger amplitudes can become audible. `sample_rate` is `"auto"` or an integer from 8000 to 192000 that the device actually supports. A fixed rate is an unquoted integer (`48000`), not `"48000"`. Language codes are quoted: `auto`, `en`, `zh-Hans`, `fr`, `ru`, `es`, `ar`. Invalid fields fall back one by one. A valid rate the device rejects is reported as an audio error.

`auto` sample rate tries the device default for stereo float32, then 44100 Hz and 48000 Hz. Only the choice is saved, not the detected rate. `auto` language follows the Windows UI language list and uses English when nothing matches. Chinese variants use the Simplified Chinese translation.

**Restore defaults** resets wait and duration only. Output selection, language, amplitude, sample rate, and startup registration stay as they are. Each launch starts with keep-alive enabled.

### Source defaults

Before a from-source run or a build, the defaults live at the top of `settings.py`:

```python
DEFAULT_SAMPLE_RATE = "auto"  # or an integer such as 48000
DEFAULT_DURATION = 1.0
DEFAULT_INTERVAL = 55
DEFAULT_AMPLITUDE = 0.0001
DEFAULT_LANGUAGE = "auto"
```

On first launch these values create the JSON file. A valid field already in that file wins, including after you replace the executable.

## 🔧 Building

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller
.\.venv\Scripts\python.exe -m PyInstaller SoundKeeper.spec

# Folder build
.\.venv\Scripts\python.exe -m PyInstaller SoundKeeper.spec -- --onedir
```

The executable is `dist\SoundKeeper.exe`. The spec file and the command below both attach `SoundKeeper.manifest` (Per-Monitor V2 DPI awareness, with fallbacks for older Windows):

```powershell
.\.venv\Scripts\python.exe -m PyInstaller --onefile --exclude-module numpy --windowed --manifest=SoundKeeper.manifest --icon=icon.ico --name SoundKeeper soundkeeper.py
```

Close SoundKeeper before building if the exe is locked. Size and memory use depend on Python, the dependencies, and the audio driver. One-file builds also need temporary disk space to unpack their runtime.

## 🐛 Troubleshooting

### The device still sleeps

- Confirm the tray icon is there and green.
- Shorten the wait. If the burst is very short, go back to 1 second.
- Compare the same silence with SoundKeeper stopped, then running.

### The icon is orange

- Check that an output device is available.
- If you set a fixed sample rate, confirm the device supports it.
- Reconnect the device in Windows. If its name changed, select it again under **Keep-alive output**.

### "SoundKeeper is already running"

- Only one instance is allowed.
- Find the existing tray icon and quit it first.

### No tray icon

- Check the notification-area overflow and taskbar settings.
- Check Task Manager in case the process exited.

## 📋 System requirements

- Windows 10 or 11, 64-bit
- An audio output device
- Python only if you run or build from source

## 🤝 Contributing

Bugs, ideas, pull requests, and documentation fixes are welcome on [Deimz/SoundKeeper](https://github.com/Deimz/SoundKeeper).

This homepage is generated. Edit `README.en.md` and `README.zh-CN.md`, then run:

```powershell
.\.venv\Scripts\python.exe scripts/SyncReadme.py
```

`README.md` opens in English. **简体中文** on that page switches to Chinese. The application language is separate and comes from the tray menu. Check the guides with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts/SyncReadme.py --check
```

Tests use temporary config files and mocks. They do not play audio or change Windows startup.

## 📄 License

MIT. See [LICENSE](LICENSE).

## 🙏 Acknowledgments

- **[Jazzwind](https://github.com/Jazzwind)** added the tray settings, the six languages, saved preferences, automatic sample-rate selection, playback-error status, and high-DPI menus in [pull request #1](https://github.com/Deimz/SoundKeeper/pull/1). Thank you.
- Tray integration uses [pystray](https://github.com/moses-palmer/pystray).
- Playback uses [sounddevice](https://python-sounddevice.readthedocs.io/).
- Tray icons use Pillow. Audio samples use the standard library.
- The icon was generated with Gemini.

## 💬 Support

- [GitHub Issues](https://github.com/Deimz/SoundKeeper/issues)

---

<div align="center">

**If SoundKeeper helped you, a star on GitHub helps other people find it.**

Made for anyone whose soundbar goes to sleep in the middle of a quiet scene.

</div>

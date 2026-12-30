"""Keep audio devices awake with quiet, periodic noise and a Windows tray menu."""

import ctypes
import logging
import math
import multiprocessing as mp
import random
import subprocess
import sys
import threading
import time
import winreg
from array import array
from ctypes import wintypes
from dataclasses import replace
from logging.handlers import RotatingFileHandler
from pathlib import Path

import pystray
import sounddevice as sd
from PIL import Image, ImageDraw
from pystray import MenuItem as item

from settings import (
    DURATION_OPTIONS,
    LANGUAGE_NAMES,
    WAIT_OPTIONS,
    Settings,
    config_path,
    load_settings,
    save_settings,
)
from translations import preferred_ui_languages, resolve_language, translate

APP_NAME = "SoundKeeper"
APP_TITLE = APP_NAME
STARTUP_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def initialize_dpi_awareness():
    """Configure source runs before any UI; respect an existing host/EXE policy."""
    try:
        user32 = ctypes.WinDLL("user32", use_last_error=True)
    except OSError:
        return

    try:
        set_context = user32.SetProcessDpiAwarenessContext
        set_context.argtypes = (ctypes.c_void_p,)
        set_context.restype = wintypes.BOOL
        if set_context(ctypes.c_void_p(-4)):  # PER_MONITOR_AWARE_V2
            return
        if ctypes.get_last_error() == 5:  # Already set by manifest or host.
            return
    except (AttributeError, OSError):
        pass

    try:
        shcore = ctypes.WinDLL("shcore", use_last_error=True)
        set_awareness = shcore.SetProcessDpiAwareness
        set_awareness.argtypes = (ctypes.c_int,)
        set_awareness.restype = ctypes.c_long  # HRESULT
        result = set_awareness(2)  # PROCESS_PER_MONITOR_DPI_AWARE
        if result == 0 or result & 0xFFFFFFFF == 0x80070005:
            return  # Success, or DPI awareness was already configured.
    except (AttributeError, OSError):
        pass

    try:
        set_system_aware = user32.SetProcessDPIAware
        set_system_aware.argtypes = ()
        set_system_aware.restype = wintypes.BOOL
        set_system_aware()
    except (AttributeError, OSError):
        pass  # DPI support must not prevent audio keep-alive from starting.


def check_single_instance(language):
    """Return a mutex handle, or None when another instance already exists."""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateMutexW.argtypes = (ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR)
    kernel32.CreateMutexW.restype = wintypes.HANDLE
    kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
    kernel32.CloseHandle.restype = wintypes.BOOL
    handle = kernel32.CreateMutexW(None, False, "Global\\SoundKeeperMutex")
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    if ctypes.get_last_error() == 183:  # ERROR_ALREADY_EXISTS
        kernel32.CloseHandle(handle)
        ctypes.windll.user32.MessageBoxW(
            0, translate(language, "already_running"), APP_NAME, 0x30
        )
        return None
    return handle


def registered_startup():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, STARTUP_KEY) as key:
            return winreg.QueryValueEx(key, APP_NAME)[0]
    except OSError:
        return None


def other_startup():
    registered = registered_startup()
    return registered is not None and registered != startup_command()


def set_startup(enabled):
    # A single named value is shared across upgrades and portable copies.
    with winreg.CreateKeyEx(
        winreg.HKEY_CURRENT_USER, STARTUP_KEY, 0, winreg.KEY_SET_VALUE
    ) as key:
        if enabled:
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, startup_command())
        else:
            winreg.DeleteValue(key, APP_NAME)


def startup_command():
    """Quote paths and include the script when running without PyInstaller."""
    arguments = [sys.executable]
    if not getattr(sys, "frozen", False):
        windowed = Path(sys.executable).with_name("pythonw.exe")
        if windowed.exists():
            arguments[0] = str(windowed)
        arguments.append(str(Path(__file__).resolve()))
    return subprocess.list2cmdline(arguments)


def create_icon_image(color):
    image = Image.new("RGB", (64, 64), color)
    ImageDraw.Draw(image).ellipse((16, 16, 48, 48), fill="white")
    return image


class AudioOutput:
    """Cache a validated format; invalidate it when the device changes or fails."""

    def __init__(self):
        self.device_key = None
        self.samplerate = None

    def invalidate(self):
        self.device_key = None
        self.samplerate = None

    def select_format(self, sample_rate="auto", device=None):
        if device is None:
            device = sd.query_devices(kind="output")
        key = (
            device["index"],
            device["name"],
            device["hostapi"],
            device["default_samplerate"],
            device["max_output_channels"],
            sample_rate,
        )
        if key == self.device_key:
            return device["index"], self.samplerate
        rates = (
            dict.fromkeys((device["default_samplerate"], 44100, 48000))
            if sample_rate == "auto"
            else (sample_rate,)
        )
        for rate in rates:
            if not math.isfinite(rate) or rate <= 0:
                continue
            try:
                sd.check_output_settings(
                    device=device["index"], channels=2, dtype="float32", samplerate=rate
                )
            except sd.PortAudioError:
                continue
            self.device_key = key
            self.samplerate = rate
            return device["index"], rate
        self.invalidate()
        raise sd.PortAudioError("No supported stereo output sample rate")

    def play(self, duration, amplitude, sample_rate, device=None):
        try:
            device, rate = self.select_format(sample_rate, device)
            # Interleaved stereo float32, bounded even for 10 s at 192 kHz.
            blocks = noise_blocks(max(1, int(rate * duration)), amplitude)
            first = next(blocks)
            with sd.RawOutputStream(
                device=device, samplerate=rate, channels=2, dtype="float32"
            ) as stream:
                underflow = stream.write(first)
                for block in blocks:
                    underflow |= stream.write(block)
                if underflow:
                    raise RuntimeError("Audio output underflow")
        except Exception:
            self.invalidate()
            raise


def noise_blocks(frames, amplitude):
    """Generate at most 32 KiB of stereo samples per block without BLAS."""
    while frames:
        count = min(frames, 4096)
        yield array(
            "f", ((2 * random.random() - 1) * amplitude for _ in range(2 * count))
        )
        frames -= count


def stereo_outputs():
    apis = sd.query_hostapis()
    return [
        d
        for d in sd.query_devices()
        if d["max_output_channels"] >= 2
        and apis[d["hostapi"]]["name"] == "Windows WASAPI"
    ]


def resolve_output(outputs, name):
    if not name:
        return sd.query_devices(kind="output")
    matches = [d for d in outputs if d["name"] == name]
    if len(matches) != 1:
        raise RuntimeError(
            f"Expected one stereo WASAPI output {name!r}, found {len(matches)}"
        )
    return matches[0]


def play_once(connection, settings):
    # A fresh PortAudio inventory also handles Bluetooth reconnects and new IDs.
    names = ()
    selected = settings.output_name or "default"
    try:
        outputs = stereo_outputs()
        names = tuple(sorted({d["name"] for d in outputs}))
        device = resolve_output(outputs, settings.output_name)
        selected = device["name"]
        output = AudioOutput()
        output.play(
            settings.duration_seconds, settings.amplitude, settings.sample_rate, device
        )
        result = (names, True, f"{selected} @ {output.samplerate:g} Hz")
    except Exception as exc:
        result = (names, False, f"{selected}: {exc!r}")
    connection.send(result)
    connection.close()


class PlaybackWorker:
    names = ()

    def play(self, settings, stopped):
        # Isolate stalled drivers so the tray can quit and subsequent pulses retry.
        receiver, sender = mp.Pipe(duplex=False)
        with receiver, sender:
            process = mp.Process(target=play_once, args=(sender, settings), daemon=True)
            process.start()
            sender.close()
            try:
                deadline = time.monotonic() + settings.duration_seconds + 15
                while not receiver.poll(0.1):
                    if stopped.is_set():
                        return
                    if time.monotonic() >= deadline:
                        raise TimeoutError("Playback timed out")
                self.names, success, message = receiver.recv()
                if not success:
                    raise RuntimeError(message)
                return message
            finally:
                process.join(0.5)
                if process.is_alive():
                    process.terminate()
                    process.join(1)
                process.close()


class SoundKeeper:
    def __init__(self, path=None):
        self.path = config_path() if path is None else path
        self.settings = load_settings(self.path)
        self.system_languages = preferred_ui_languages()
        self.lock = threading.Lock()
        self.wake = threading.Event()
        self.stopped = threading.Event()
        self.audio_active = True
        self.audio_error = False
        self.output = PlaybackWorker()
        self.icon = pystray.Icon(APP_NAME, create_icon_image("green"), APP_TITLE)
        self.icon.menu = self.create_menu()

    def text(self, key, **values):
        language = resolve_language(self.settings.language, self.system_languages)
        return translate(language, key, **values)

    def duration_text(self, seconds):
        if seconds < 60:
            return self.text("seconds", value=f"{seconds:g}")
        minutes, remainder = divmod(seconds, 60)
        return self.text("minutes", minutes=int(minutes), seconds=f"{remainder:g}")

    def refresh_icon(self):
        with self.lock:
            active, error = self.audio_active, self.audio_error
        color = "orange" if active and error else "green" if active else "grey"
        self.icon.icon = create_icon_image(color)
        self.icon.title = self.text("audio_error") if active and error else APP_TITLE
        self.icon.update_menu()

    def persist_settings(self):
        try:
            save_settings(self.path, self.settings)
        except OSError:
            self.icon.notify(self.text("save_error"), APP_NAME)

    def change_setting(self, name, value):
        def callback(icon, menu_item):
            with self.lock:
                self.settings = replace(self.settings, **{name: value})
            self.persist_settings()
            if name != "language":
                self.wake.set()
            self.refresh_icon()

        return callback

    def reset_settings(self, icon, menu_item):
        defaults = Settings()
        with self.lock:
            self.settings = replace(
                self.settings,
                wait_seconds=defaults.wait_seconds,
                duration_seconds=defaults.duration_seconds,
            )
        self.persist_settings()
        self.wake.set()
        self.refresh_icon()

    def options_menu(self, name, values):
        return pystray.Menu(
            *(
                item(
                    lambda menu_item, value=value: self.duration_text(value),
                    self.change_setting(name, value),
                    checked=lambda menu_item, value=value: (
                        getattr(self.settings, name) == value
                    ),
                    radio=True,
                )
                for value in values
            ),
            item(
                lambda menu_item: self.duration_text(getattr(self.settings, name)),
                None,
                checked=lambda menu_item: True,
                radio=True,
                enabled=False,
                visible=lambda menu_item: getattr(self.settings, name) not in values,
            ),
        )

    def output_items(self):
        selected = self.settings.output_name
        names = sorted(set(self.output.names) | {selected} - {""})
        for name in ["", *names]:
            yield item(
                name.replace("&", "&&") or self.text("default_output"),
                self.change_setting("output_name", name),
                checked=lambda entry, name=name: self.settings.output_name == name,
                radio=True,
            )

    def create_menu(self):
        languages = {"auto": None, **LANGUAGE_NAMES}
        language_menu = pystray.Menu(
            *(
                item(
                    (lambda menu_item: self.text("auto")) if code == "auto" else name,
                    self.change_setting("language", code),
                    checked=lambda menu_item, code=code: self.settings.language == code,
                    radio=True,
                )
                for code, name in languages.items()
            )
        )
        return pystray.Menu(
            item(
                lambda menu_item: self.text("active"),
                self.toggle_activation,
                checked=lambda menu_item: self.audio_active,
            ),
            item(
                lambda menu_item: self.text("startup"),
                self.toggle_startup,
                checked=lambda menu_item: registered_startup() is not None,
            ),
            item(
                lambda menu_item: self.text("settings"),
                pystray.Menu(
                    item(
                        lambda menu_item: self.text("wait"),
                        self.options_menu("wait_seconds", WAIT_OPTIONS),
                    ),
                    item(
                        lambda menu_item: self.text("duration"),
                        self.options_menu("duration_seconds", DURATION_OPTIONS),
                    ),
                    pystray.Menu.SEPARATOR,
                    item(lambda menu_item: self.text("reset"), self.reset_settings),
                ),
            ),
            item(lambda menu_item: self.text("language"), language_menu),
            item(lambda entry: self.text("output"), pystray.Menu(self.output_items)),
            item(
                lambda menu_item: self.text("audio_error"),
                None,
                enabled=False,
                visible=lambda menu_item: self.audio_active and self.audio_error,
            ),
            item(
                lambda entry: self.text("move_startup"),
                self.move_startup,
                visible=lambda entry: other_startup(),
            ),
            pystray.Menu.SEPARATOR,
            item(lambda menu_item: self.text("quit"), self.quit),
        )

    def toggle_activation(self, icon, menu_item):
        with self.lock:
            self.audio_active = not self.audio_active
        self.wake.set()
        self.refresh_icon()

    def toggle_startup(self, icon, menu_item):
        self.update_startup(registered_startup() is None)

    def move_startup(self, icon, menu_item):
        self.update_startup(True)

    def update_startup(self, enabled):
        try:
            set_startup(enabled)
        except OSError:
            self.icon.notify(self.text("startup_error"), APP_NAME)
        self.icon.update_menu()

    def set_audio_error(self, error):
        with self.lock:
            changed = self.audio_error != error
            self.audio_error = error
        if changed and not self.stopped.is_set():
            self.refresh_icon()

    def play_keep_alive_sound(self):
        while not self.stopped.is_set():
            self.wake.clear()
            with self.lock:
                settings, active = self.settings, self.audio_active
            if self.stopped.is_set():
                break
            if not active:
                self.wake.wait()
                continue
            previous = self.output.names
            try:
                result = self.output.play(settings, self.stopped)
                if self.stopped.is_set():
                    break
                logging.info(
                    "Played %s duration=%gs amplitude=%g wait=%gs",
                    result,
                    settings.duration_seconds,
                    settings.amplitude,
                    settings.wait_seconds,
                )
                error = False
            except Exception as exc:
                logging.warning("Playback failed for %r: %s", settings.output_name, exc)
                error = True
            self.set_audio_error(error)
            if previous != self.output.names and not self.stopped.is_set():
                self.icon.update_menu()
            self.wake.wait(5 if error else settings.wait_seconds)

    def quit(self, icon, menu_item):
        self.stopped.set()
        self.wake.set()
        icon.stop()

    def run(self):
        def setup(icon):
            icon.visible = True
            self.persist_settings()
            worker.start()

        worker = threading.Thread(target=self.play_keep_alive_sound, daemon=True)
        try:
            self.icon.run(setup)
        finally:
            self.stopped.set()
            self.wake.set()
            if worker.ident is not None:
                worker.join(timeout=5)


def main():
    initialize_dpi_awareness()
    path = config_path()
    settings = load_settings(path)
    language = resolve_language(settings.language, preferred_ui_languages())
    mutex = check_single_instance(language)
    if mutex is None:
        return
    try:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            handler = RotatingFileHandler(
                path.with_name("playback.log"),
                maxBytes=262144,
                backupCount=1,
                encoding="utf-8",
            )
            logging.basicConfig(
                level=logging.INFO,
                handlers=[handler],
                format="%(asctime)s %(levelname)s %(message)s",
            )
        except OSError:
            pass
        logging.info("Starting %s from %s", APP_TITLE, startup_command())
        SoundKeeper(path).run()
    finally:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
        kernel32.CloseHandle.restype = wintypes.BOOL
        kernel32.CloseHandle(mutex)


if __name__ == "__main__":
    mp.freeze_support()
    main()

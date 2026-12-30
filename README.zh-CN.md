# 🔊 SoundKeeper

[English](README.en.md) · **简体中文**

<div align="center">

![GitHub release](https://img.shields.io/github/v/release/Deimz/SoundKeeper)
![License](https://img.shields.io/github/license/Deimz/SoundKeeper)
![Platform](https://img.shields.io/badge/platform-Windows-blue)

**让音频设备保持连接、避免待机**

[下载最新版本](https://github.com/Deimz/SoundKeeper/releases/latest) | [反馈问题](https://github.com/Deimz/SoundKeeper/issues) | [功能建议](https://github.com/Deimz/SoundKeeper/issues)

</div>

---

## 📖 项目用途

**SoundKeeper** 是一个轻量的 Windows 程序，用来避免音频设备因为长时间无声而进入待机。

不少回音壁、音箱和耳机会在一段静音后断开或休眠，接到电脑上的电视回音壁尤其常见。SoundKeeper 按间隔从选定的输出设备播放极低振幅的白噪声，让设备保持唤醒，同时尽量听不见这段声音。

## ✨ 功能

- 🔇 **低音量保活** — 默认振幅 0.0001 的白噪声
- ⏱️ **可调时间** — 在托盘菜单里选择等待时长和播放时长
- 🎯 **系统托盘** — 只有通知区域图标，没有主窗口
- ✅ **一键开关** — 暂停或恢复，不必退出
- 🚀 **开机启动** — 可选的当前用户登录启动项
- 🌍 **六种语言** — 跟随 Windows，或选择英文、简体中文、法语、俄语、西班牙语、阿拉伯语
- 💾 **保存偏好** — 时间、语言、振幅和采样率在重启后保留
- 🎚️ **自动采样率** — 优先使用设备默认值，不行再试 44100 Hz 和 48000 Hz
- 🟠 **播放失败可见** — 橙色图标、状态文字，每 5 秒重试
- 🛡️ **单实例** — 再次启动时会提示程序已在运行
- 🪶 **轻量** — 使用 Windows 原生托盘菜单，不额外引入 GUI 框架

## 📥 下载与安装

### 💻 普通使用

**不需要安装 Python。**

1. 打开[最新发布](https://github.com/Deimz/SoundKeeper/releases/latest)。
2. 下载 `SoundKeeper.exe`。
3. 放到一个固定文件夹，再双击运行。没有安装程序。
4. 系统托盘会出现绿色图标。
5. 可选：右键图标，启用开机启动。

当前版本是 **[v1.1.0](https://github.com/Deimz/SoundKeeper/releases/tag/v1.1.0)**。这一版加入托盘时间设置、六种语言、偏好保存、自动采样率，以及播放失败时的橙色图标。

从 [v1.0.0](https://github.com/Deimz/SoundKeeper/releases/tag/1.0.0) 升级：先退出正在运行的程序，再替换 `SoundKeeper.exe`。`%APPDATA%\SoundKeeper\config.json` 会保留。

GitHub 自动生成的 **Source code** 压缩包是源码，不是可执行程序。

---

### 👨‍💻 从源码运行

**环境**

- Windows 10 或 11
- Python 3.9 或更高版本

```powershell
git clone https://github.com/Deimz/SoundKeeper.git
cd SoundKeeper

python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe soundkeeper.py
```

直接使用虚拟环境里的 Python，不必先激活。在编辑器中请选择本项目的 `.venv\Scripts\python.exe`。

## 🎮 使用

### 快速开始

1. 运行 `SoundKeeper.exe`，或运行 `soundkeeper.py`。
2. 在系统托盘找到图标。
3. 保持程序运行。设备应能越过平时的静音待机时间。

### 托盘菜单

右键图标：

- **启用** — 打开或暂停保活。绿色为启用，灰色为暂停。恢复时会立刻播放。
- **开机启动** — 注册或取消当前用户的 Windows 登录启动项。
- **设置** — 选择等待时长、播放时长，或只恢复这两项的默认值。
- **语言** — 跟随系统或手动选择。菜单会马上更新，语言名称用各自的语言显示。
- **保活输出** — 跟随系统默认输出，或选择一个 WASAPI 立体声设备。例如，在电视播放其他声音时，仍可单独给蓝牙音箱保活。
- **退出** — 停止播放并退出。

橙色图标表示播放失败。程序会重新检查输出格式，并每 5 秒重试一次。绿色只表示当前没有报播放错误，不能保证某台设备一定不待机。

### 可尝试的设备

是否有效必须在实际设备上确认：

- 回音壁（三星、LG、索尼等），包括接到电脑上的电视回音壁
- 蓝牙音箱
- 待机很积极的无线耳机
- 蓝牙功放和接收器
- 处于蓝牙模式的智能音箱

Windows 里显示仍已连接，不代表设备自己没有待机。

## ⚙️ 配置

时间和语言在托盘里改，不必改代码或重新打包。

| 设置 | 选项 | 默认 |
| --- | --- | --- |
| 等待 | 30 秒、55 秒、4 分 55 秒、9 分 55 秒、14 分 55 秒 | 55 秒 |
| 播放时长 | 0.01 秒、0.1 秒、1 秒 | 1 秒 |
| 语言 | 跟随系统、English、简体中文、Français、Русский、Español、العربية | 跟随系统 |

等待从**本次播放结束之后**开始计算。默认播放 1 秒、再等 55 秒，两次播放开始之间大约 56 秒。等待时长仍应短于设备自己的待机时间。很短的声音不一定能唤醒所有设备。

### 开机启动与进程数量

「开机启动」控制当前用户的一条 Windows Run 注册表记录。手动运行另一份程序不会改写该记录。若启动项指向其他路径，选「改用当前版本开机启动」即可替换。取消勾选「开机启动」可移除该记录，即使它仍指向旧版。切换版本前请先退出原托盘程序。播放日志会记录启动命令。

目录版空闲时只有一个进程，请将 EXE 与 `_internal` 文件夹放在一起。单文件版还会保留一个 PyInstaller 启动进程。两个版本都会在播放时短暂启动工作进程，以刷新设备并隔离驱动卡顿。程序每次最多生成 4096 帧立体声样本，无需 NumPy 或 OpenBLAS。

### 输出选择与播放日志

每次尝试播放时都会刷新设备列表。`output_name` 留空时跟随系统默认输出。选择设备后，程序会保存完整设备名。找不到该设备或有多个同名设备时，程序会重试，避免误发到其他设备。Windows 重新连接音箱后，程序可在下次尝试时恢复播放。

在 `%APPDATA%\SoundKeeper\playback.log` 中可查看时间、设备名、播放参数和错误。日志达到 256 KiB 后轮换，保留一份备份。

### 偏好文件

每个 Windows 用户一份：`%APPDATA%\SoundKeeper\config.json`。修改前先退出 SoundKeeper。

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

JSON 数值不限于菜单预设。`wait_seconds` 为 0.1 到 86400 秒，`duration_seconds` 为 0.001 到 10 秒，`amplitude` 为 0 到 1。振幅过大可能听得见。`sample_rate` 为 `"auto"`，或设备支持的 8000 到 192000 整数。固定采样率不要加引号（写 `48000`，不要写 `"48000"`）。语言代码必须加引号：`auto`、`en`、`zh-Hans`、`fr`、`ru`、`es`、`ar`。无效字段分别回退到默认值。设备不支持的合法采样率会报音频错误，不会悄悄换成另一个值。

采样率为 `auto` 时，先检查设备默认值能否用于立体声 float32，再尝试 44100 Hz 和 48000 Hz。文件里只保存你的选择，不保存检测结果。语言为 `auto` 时按 Windows 界面语言顺序匹配，没有支持的语言就用英文。各种中文区域设置目前都显示简体中文。

**恢复默认**只重置等待时长和播放时长。保活输出、语言、振幅、采样率和开机启动保持不变。每次启动时保活都是开启的。

### 源码默认值

从源码运行或打包之前，默认值在 `settings.py` 顶部：

```python
DEFAULT_SAMPLE_RATE = "auto"  # 也可以写成 48000 这样的整数
DEFAULT_DURATION = 1.0
DEFAULT_INTERVAL = 55
DEFAULT_AMPLITUDE = 0.0001
DEFAULT_LANGUAGE = "auto"
```

第一次运行时用这些值创建 JSON。文件里已经有效的字段优先，替换 exe 之后也一样。

## 🔧 构建

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller
.\.venv\Scripts\python.exe -m PyInstaller SoundKeeper.spec

# 目录版
.\.venv\Scripts\python.exe -m PyInstaller SoundKeeper.spec -- --onedir
```

生成文件为 `dist\SoundKeeper.exe`。spec 和下面这条命令都会带上 `SoundKeeper.manifest`（Per-Monitor V2 DPI，并在旧版 Windows 上回退）：

```powershell
.\.venv\Scripts\python.exe -m PyInstaller --onefile --exclude-module numpy --windowed --manifest=SoundKeeper.manifest --icon=icon.ico --name SoundKeeper soundkeeper.py
```

如果 exe 被占用，先退出 SoundKeeper 再构建。体积和内存随 Python、依赖和声卡驱动变化。单文件程序运行时还需要临时磁盘空间解压运行库。

## 🐛 故障排查

### 设备仍然待机

- 确认托盘图标存在并且是绿色。
- 缩短等待时间。播放很短时，先改回 1 秒。
- 先在关闭 SoundKeeper 时看正常待机时间，再打开程序对比。

### 图标变成橙色

- 确认有可用的输出设备。
- 如果指定了固定采样率，确认设备支持它。
- 在 Windows 中重新连接设备。若设备已改名，请在「保活输出」里重新选择。

### 提示程序已在运行

- 同时只能有一个实例。
- 先找到已有的托盘图标并退出。

### 看不到图标

- 查看通知区域的隐藏图标和任务栏设置。
- 在任务管理器中确认进程没有退出。

## 📋 系统要求

- Windows 10 或 11，64 位
- 可用的音频输出设备
- 只有从源码运行或自行构建时才需要 Python

## 🤝 贡献

欢迎在 [Deimz/SoundKeeper](https://github.com/Deimz/SoundKeeper) 反馈问题、提出想法、提交拉取请求或改进文档。

本页由脚本生成。请编辑 `README.en.md` 和 `README.zh-CN.md`，然后运行：

```powershell
.\.venv\Scripts\python.exe scripts/SyncReadme.py
```

`README.md` 默认展开英文。点击该页的 **简体中文** 切换到中文。软件界面语言是另一件事，由托盘菜单决定。检查方式：

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts/SyncReadme.py --check
```

测试使用临时配置和模拟对象，不会播放声音，也不会修改 Windows 开机启动项。

## 📄 许可

MIT，见 [LICENSE](LICENSE)。

## 🙏 致谢

- **[Jazzwind](https://github.com/Jazzwind)** 在[拉取请求 #1](https://github.com/Deimz/SoundKeeper/pull/1) 中加入了托盘设置、六种语言、偏好保存、自动采样率、播放错误状态和高 DPI 菜单。感谢。
- 托盘使用 [pystray](https://github.com/moses-palmer/pystray)。
- 音频播放使用 [sounddevice](https://python-sounddevice.readthedocs.io/)。
- 托盘图标使用 Pillow，音频采样使用 Python 标准库。
- 图标由 Gemini 生成。

## 💬 支持

- [GitHub Issues](https://github.com/Deimz/SoundKeeper/issues)

---

<div align="center">

**如果 SoundKeeper 帮到了你，一颗星可以让更多人找到它。**

送给那些安静场面里回音壁自己睡着的人。

</div>

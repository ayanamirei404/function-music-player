# 🎵 函数转音乐 — 数学作曲软件 (Function-to-Music)

将数学函数表达式实时转换为音乐。输入 `sin(x)`，听到正弦波；输入贝塞尔曲线，听到旋律。

## 原理

- **x** → 时间轴（音符顺序）
- **f(x)** → 音乐参数（音高、力度、节奏）
- 多函数 → 多音轨叠加

## 功能

- **GUI 图形界面** — 所见即所得，支持字体缩放
- **20+ 内置函数** — `sin`、`cos`、`exp`、`log`、`sqrt`、`bezier_curve` 等
- **多音轨混合** — 同时播放多个函数，独立音高范围
- **实时合成播放** — 基于正弦波 + ADSR 包络的音频引擎
- **MIDI 导出** — 标准 MIDI 文件，可用 DAW 打开编辑
- **WAV 导出** — 混合音频直接导出
- **频谱可视化** — 播放后实时显示频谱图
- **内置示例** — 颤音、谐波、锯齿波、拍频等一键试听

## 安装

```bash
git clone https://github.com/your-username/function-music-player.git
cd function-music-player
pip install -r requirements.txt
```

## 依赖

| 包 | 用途 |
|---|---|
| `numpy` | 数值计算 |
| `matplotlib` | 函数图像与频谱图 |
| `mido` | MIDI 文件读写 |
| `sounddevice` | 音频播放 |
| `soundfile` | WAV 导出 |
| `tkinter` | GUI 界面（Python 内置） |

## 使用

### GUI 模式（推荐）

```bash
python gui.py
```

1. 点击 **+ 添加音轨** 增加轨道
2. 输入函数表达式，如 `sin(x) * exp(-x/5)`
3. 点击 **预览函数** 查看图像
4. 点击 **播放音频** 实时合成并播放
5. 点击 **保存MIDI** 或 **导出音频** 保存文件

### CLI 模式

```bash
python cli.py
```

交互式输入函数和参数，自动生成 MIDI 文件。

## 表达式语法

```
# 基础运算
sin(x) + cos(x)           # 加法
sin(x) * 2                # 乘法
exp(-x/3) * sin(x*4)      # 指数衰减正弦

# 内置常量
sin(x * pi)               # π
exp(-x) * e               # e

# 高级函数
abs((x+0.5) % 2 - 1)      # 三角波
x - floor(x)              # 锯齿波
bezier_curve(x)           # 贝塞尔曲线

# 多函数叠加
sin(x) + 0.3*sin(7*x)    # 谐波
```

## 项目结构

```
prototype_musicplayer/
├── gui.py           # GUI 主程序 (Tkinter + Matplotlib)
├── cli.py           # 命令行版本
├── parser.py        # 安全的数学表达式解析器
├── mapper.py        # 数值 → 音乐参数映射
├── midi_gen.py      # MIDI 文件生成（支持多轨）
├── synth.py         # 实时音频合成引擎 (ADSR 包络)
├── tem_bezi.py      # 56 段三次贝塞尔曲线数据
└── requirements.txt
```

## 技术细节

- **解析器**：基于 `compile()` + `eval()` 的安全沙箱，仅暴露数学函数
- **映射**：线性归一化将 f(x) 值域映射到 MIDI 音高范围 (0–127)
- **合成**：正弦波 + ADSR 包络 (Attack/Decay/Sustain/Release)，采样率 44100 Hz
- **MIDI**：标准 SMF 格式，480 ticks/beat，支持多轨道和 Program Change
- **贝塞尔曲线**：预置 56 段三次贝塞尔曲线数据，提供自然旋律轮廓

## 应用场景

- 数学教学可视化 + 听觉化
- 算法作曲 / 生成音乐
- 数据声音化 (Sonification)
- 音乐编程教学
- 交互艺术装置

## License

MIT

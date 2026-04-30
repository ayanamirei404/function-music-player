import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import threading
import numpy as np
import time
from parser import SafeFunctionParser
from mapper import MusicMapper
from midi_gen import MidiGenerator
from synth import AudioSynthesizer

COLORS = ['#e6194b', '#3b75af', '#44aa44', '#ff8800', '#8844cc', '#1abc9c', '#e67e22', '#9b59b6']


class FunctionMusicApp:
    """多音轨图形界面应用程序"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("函数转音乐 - 数学作曲软件")
        self.root.geometry("1200x800")

        # ── 全局字体 ──
        self.font_size = tk.IntVar(value=20)
        self._apply_font_size()

        self.parser = SafeFunctionParser()
        self.mapper = MusicMapper()
        self.midi_gen = MidiGenerator()
        self.synth = AudioSynthesizer()

        self.tracks = []  # 音轨列表
        self.setup_ui()

        # 默认添加第一个音轨
        self._add_track()

    def setup_ui(self):
        """构建用户界面"""
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)

        self._create_track_section(main_frame)
        self._create_global_parameter_section(main_frame)
        self._create_button_section(main_frame)
        self._create_example_section(main_frame)
        self._create_visualization_section(main_frame)
        self._create_statusbar()

    # ── 音轨列表 ──────────────────────────────────────────────

    def _create_track_section(self, parent):
        """创建动态音轨列表区域"""
        frame = ttk.LabelFrame(parent, text="🎵 音轨列表", padding="10")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)

        # 可滚动的容器
        canvas = tk.Canvas(frame, height=180, highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=canvas.yview)
        self.track_inner = ttk.Frame(canvas)

        self.track_inner.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=self.track_inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=(5, 0))
        ttk.Button(btn_frame, text="+ 添加音轨", command=self._add_track).pack(side=tk.LEFT)

        # MIDI参考
        ref_text = "📖 MIDI参考: C2=36  C3=48  C4=60(中央C)  C5=72  C6=84  C7=96"
        ttk.Label(frame, text=ref_text, foreground="gray").pack(
            anchor=tk.W, pady=(3, 0))

    def _add_track(self, func_str="sin(x)", name=None):
        """添加一个音轨"""
        idx = len(self.tracks)
        color = COLORS[idx % len(COLORS)]

        name_var = tk.StringVar(value=name or f"音轨 {idx + 1}")
        func_var = tk.StringVar(value=func_str)
        pitch_low_var = tk.IntVar(value=48)
        pitch_high_var = tk.IntVar(value=84)

        tf = ttk.Frame(self.track_inner)
        tf.pack(fill=tk.X, pady=2)

        # 颜色指示点
        ttk.Label(tf, text="●", foreground=color, font=('Arial', 14)).pack(
            side=tk.LEFT, padx=(0, 5))
        # 轨道名称
        ttk.Entry(tf, textvariable=name_var, width=12).pack(
            side=tk.LEFT, padx=(0, 5))
        # 函数表达式
        ttk.Label(tf, text="f(x) =", font=self.mono_font).pack(
            side=tk.LEFT, padx=(0, 3))
        ttk.Entry(tf, textvariable=func_var, width=50, font=self.mono_font).pack(
            side=tk.LEFT, padx=(0, 10))
        # 音高范围
        ttk.Label(tf, text="MIDI Note Number").pack(side=tk.LEFT, padx=(0, 3))
        ttk.Spinbox(tf, from_=0, to=127, textvariable=pitch_low_var, width=4).pack(
            side=tk.LEFT)
        ttk.Label(tf, text="→").pack(side=tk.LEFT)
        ttk.Spinbox(tf, from_=0, to=127, textvariable=pitch_high_var, width=4).pack(
            side=tk.LEFT, padx=(0, 10))
        # 删除按钮
        ttk.Button(tf, text="✕", width=3,
                   command=lambda f=tf: self._remove_track(f)).pack(side=tk.RIGHT)

        self.tracks.append({
            "name_var": name_var,
            "func_var": func_var,
            "pitch_low_var": pitch_low_var,
            "pitch_high_var": pitch_high_var,
            "color": color,
            "frame": tf,
        })

    def _remove_track(self, track_frame):
        """删除一个音轨"""
        if len(self.tracks) <= 1:
            messagebox.showwarning("至少保留一个音轨", "至少需要保留一个音轨")
            return
        for t in self.tracks:
            if t["frame"] == track_frame:
                self.tracks.remove(t)
                track_frame.destroy()
                break

    # ── 全局参数 ──────────────────────────────────────────────

    def _create_global_parameter_section(self, parent):
        """创建全局参数区域（移除了音高范围，改为每音轨独立）"""
        frame = ttk.LabelFrame(parent, text="🎛️ 全局参数", padding="10")
        frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(frame, text="X范围:").grid(row=0, column=0, sticky=tk.W)
        self.x_start = tk.DoubleVar(value=0.0)
        self.x_end = tk.DoubleVar(value=10.0)
        ttk.Spinbox(frame, from_=-20, to=20,
                    textvariable=self.x_start, width=8).grid(row=0, column=1)
        ttk.Label(frame, text="→").grid(row=0, column=2)
        ttk.Spinbox(frame, from_=-20, to=20,
                    textvariable=self.x_end, width=8).grid(row=0, column=3)

        ttk.Label(frame, text="  采样点数:").grid(
            row=0, column=4, sticky=tk.W, padx=(15, 0))
        self.samples = tk.IntVar(value=128)
        ttk.Spinbox(frame, from_=16, to=512,
                    textvariable=self.samples, width=8).grid(row=0, column=5)

        ttk.Label(frame, text="  速度(BPM):").grid(
            row=0, column=6, sticky=tk.W, padx=(15, 0))
        self.tempo = tk.IntVar(value=120)
        ttk.Spinbox(frame, from_=60, to=240,
                    textvariable=self.tempo, width=8).grid(row=0, column=7)

        # 字体大小滑条
        ttk.Label(frame, text="  字体大小:").grid(
            row=1, column=0, sticky=tk.W, padx=(15, 0))
        ttk.Scale(frame, from_=10, to=50, variable=self.font_size,
                  orient=tk.HORIZONTAL,
                  command=lambda _: self._update_font_size()).grid(
            row=1, column=1, columnspan=5, sticky=(tk.W, tk.E))
        ttk.Label(frame, textvariable=self.font_size).grid(
            row=1, column=6, sticky=tk.W)

    # ── 字体 ──────────────────────────────────────────────────

    def _apply_font_size(self):
        """应用当前字体大小到所有组件"""
        size = self.font_size.get()
        tkfont.nametofont("TkDefaultFont").configure(size=size)
        tkfont.nametofont("TkTextFont").configure(size=size)
        self.mono_font = tkfont.Font(family='Courier', size=size)
        plt.rcParams.update({
            'font.size': size,
            'axes.titlesize': min(size + 2, 30),
            'axes.labelsize': size,
            'xtick.labelsize': max(size - 1, 8),
            'ytick.labelsize': max(size - 1, 8),
            'legend.fontsize': size,
        })

    def _update_font_size(self):
        """字体滑条回调：即时更新所有字体"""
        size = self.font_size.get()
        tkfont.nametofont("TkDefaultFont").configure(size=size)
        tkfont.nametofont("TkTextFont").configure(size=size)
        self.mono_font.configure(size=size)
        plt.rcParams.update({
            'font.size': size,
            'axes.titlesize': min(size + 2, 30),
            'axes.labelsize': size,
            'xtick.labelsize': max(size - 1, 8),
            'ytick.labelsize': max(size - 1, 8),
            'legend.fontsize': size,
        })

    # ── 按钮 ──────────────────────────────────────────────────

    def _create_button_section(self, parent):
        """创建功能按钮区域"""
        frame = ttk.Frame(parent)
        frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)

        ttk.Button(frame, text="🔍 预览函数",
                   command=self.preview_function, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame, text="🎵 播放音频",
                   command=self.play_audio, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame, text="💾 保存MIDI",
                   command=self.save_midi, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame, text="📊 导出音频",
                   command=self.save_audio, width=15).pack(side=tk.LEFT, padx=5)

    def _create_example_section(self, parent):
        """创建函数示例区域"""
        frame = ttk.LabelFrame(parent, text="✨ 函数示例", padding="10")
        frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=5)

        examples = [
            ("正弦波", "sin(x)"),
            ("颤音", "sin(x*2) * exp(-x/5)"),
            ("谐波", "sin(x) + 0.5*sin(2*x) + 0.25*sin(3*x)"),
            ("锯齿波", "x - floor(x)"),
            ("三角波", "abs((x+0.5) % 2 - 1) * 2 - 1"),
            ("拍频", "sin(x) * sin(x*1.1)"),
            ("指数衰减", "exp(-x/3) * sin(x*4)"),
            ("随机感", "sin(x) + 0.3*sin(7*x)"),
            ("贝塞尔曲线", "bezier_curve(x)"),
            ("线性", "x"),
        ]

        for i, (name, expr) in enumerate(examples):
            btn = ttk.Button(frame, text=name,
                             command=lambda e=expr: self.set_function(e))
            btn.grid(row=i // 4, column=i % 4, padx=5, pady=2, sticky=tk.W)

    # ── 可视化 ────────────────────────────────────────────────

    def _create_visualization_section(self, parent):
        """创建可视化区域"""
        frame = ttk.LabelFrame(parent, text="📈 函数图像与频谱", padding="10")
        frame.grid(row=4, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        parent.rowconfigure(4, weight=1)

        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, figsize=(10, 6))
        self.canvas = FigureCanvasTkAgg(self.fig, master=frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    # ── 状态栏 ────────────────────────────────────────────────

    def _create_statusbar(self):
        """创建状态栏"""
        self.status_var = tk.StringVar(value="✅ 就绪 | 添加音轨并输入函数表达式")
        status_bar = ttk.Label(self.root, textvariable=self.status_var,
                               relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=1, column=0, sticky=(tk.W, tk.E))

    # ── 核心功能 ──────────────────────────────────────────────

    def set_function(self, expr):
        """设置最后一个音轨的函数并预览"""
        if self.tracks:
            self.tracks[-1]["func_var"].set(expr)
        else:
            self._add_track(func_str=expr)
        self.preview_function()

    def _sample_track(self, track_data):
        """对单个音轨采样并映射到MIDI音符"""
        func_str = track_data["func_var"].get()
        func = self.parser.parse(func_str)
        x_values = np.linspace(self.x_start.get(), self.x_end.get(),
                               self.samples.get())
        y_values = [func(x) for x in x_values]
        y_min, y_max = min(y_values), max(y_values)
        if y_min == y_max:
            y_min, y_max = -1, 1
        notes = [self.mapper.value_to_pitch(
            y, y_min, y_max,
            track_data["pitch_low_var"].get(),
            track_data["pitch_high_var"].get())
            for y in y_values]
        return notes

    def preview_function(self):
        """预览所有音轨的函数图像（叠加显示）"""
        if not self.tracks:
            return

        self.ax1.clear()
        self.ax2.clear()

        x = np.linspace(self.x_start.get(), self.x_end.get(), 1000)
        has_valid = False

        for t in self.tracks:
            try:
                func_str = t["func_var"].get()
                func = self.parser.parse(func_str)
                y = [func(xi) for xi in x]
                self.ax1.plot(x, y, color=t["color"], linewidth=1.5,
                              label=t["name_var"].get())
                has_valid = True
            except Exception as e:
                self.status_var.set(
                    f"❌ 解析错误: {t['name_var'].get()}: {str(e)}")
                return

        if has_valid:
            self.ax1.set_title("多音轨函数叠加")
            self.ax1.set_xlabel('x')
            self.ax1.set_ylabel('f(x)')
            self.ax1.grid(True, alpha=0.3)
            self.ax1.axhline(y=0, color='k', linestyle='-', alpha=0.3)
            self.ax1.axvline(x=0, color='k', linestyle='-', alpha=0.3)
            self.ax1.legend()

        self.ax2.set_title("点击播放显示频谱")
        self.canvas.draw()
        self.status_var.set(f"✅ 已预览 {len(self.tracks)} 个音轨")

    def play_audio(self):
        """播放所有音轨的混合音频"""
        if not self.tracks:
            return

        def play():
            try:
                self.status_var.set("🎵 正在合成多音轨音频...")
                mixed = None
                num_tracks = len(self.tracks)

                for t in self.tracks:
                    func_str = t["func_var"].get()
                    func = self.parser.parse(func_str)

                    audio = self.synth.synthesize(
                        func=func,
                        x_range=(self.x_start.get(), self.x_end.get()),
                        duration=8,
                        freq_range=(t["pitch_low_var"].get(),
                                    t["pitch_high_var"].get()),
                        amplitude=0.5 / max(num_tracks, 1)
                    )

                    if mixed is None:
                        mixed = audio
                    else:
                        max_len = max(len(mixed), len(audio))
                        mixed_p = np.zeros(max_len)
                        audio_p = np.zeros(max_len)
                        mixed_p[:len(mixed)] = mixed
                        audio_p[:len(audio)] = audio
                        mixed = mixed_p + audio_p

                if mixed is not None:
                    peak = np.max(np.abs(mixed))
                    if peak > 0:
                        mixed = mixed / peak

                    self.ax2.clear()
                    self.ax2.specgram(mixed, Fs=self.synth.sample_rate,
                                      cmap='plasma', NFFT=1024)
                    self.ax2.set_title("多音轨混合频谱图")
                    self.ax2.set_xlabel("时间 (秒)")
                    self.ax2.set_ylabel("频率 (Hz)")
                    self.canvas.draw()

                    self.status_var.set("🎵 正在播放...")
                    self.synth.play(mixed)
                    self.status_var.set("✅ 播放完成")

            except Exception as e:
                self.status_var.set(f"❌ 播放错误: {str(e)}")

        threading.Thread(target=play, daemon=True).start()

    def save_midi(self):
        """保存多音轨MIDI文件"""
        if not self.tracks:
            return

        try:
            tracks_data = []
            for t in self.tracks:
                notes = self._sample_track(t)
                tracks_data.append({
                    "name": t["name_var"].get(),
                    "notes": notes,
                    "durations": [480] * len(notes),
                })

            self.midi_gen.tempo = self.tempo.get()
            filename = f"math_music_{int(time.time())}.mid"
            self.midi_gen.generate_multi_track(tracks_data, output_file=filename)

            self.status_var.set(f"💾 MIDI已保存: {filename}")
            messagebox.showinfo("保存成功", f"文件已保存为:\n{filename}")

        except Exception as e:
            self.status_var.set(f"❌ 保存失败: {str(e)}")
            messagebox.showerror("保存失败", str(e))

    def save_audio(self):
        """保存多音轨混合音频为WAV文件"""
        if not self.tracks:
            return

        try:
            import soundfile as sf
            num_tracks = len(self.tracks)
            mixed = None

            for t in self.tracks:
                func_str = t["func_var"].get()
                func = self.parser.parse(func_str)

                audio = self.synth.synthesize(
                    func=func,
                    x_range=(self.x_start.get(), self.x_end.get()),
                    duration=8,
                    freq_range=(t["pitch_low_var"].get(),
                                t["pitch_high_var"].get()),
                    amplitude=0.5 / max(num_tracks, 1)
                )

                if mixed is None:
                    mixed = audio
                else:
                    max_len = max(len(mixed), len(audio))
                    mixed_p = np.zeros(max_len)
                    audio_p = np.zeros(max_len)
                    mixed_p[:len(mixed)] = mixed
                    audio_p[:len(audio)] = audio
                    mixed = mixed_p + audio_p

            if mixed is not None:
                peak = np.max(np.abs(mixed))
                if peak > 0:
                    mixed = mixed / peak
                audio_int16 = (mixed * 32767).astype(np.int16)
                filename = f"math_music_{int(time.time())}.wav"
                sf.write(filename, audio_int16, self.synth.sample_rate)

                self.status_var.set(f"📀 音频已保存: {filename}")
                messagebox.showinfo("保存成功", f"文件已保存为:\n{filename}")

        except Exception as e:
            self.status_var.set(f"❌ 保存失败: {str(e)}")
            messagebox.showerror("保存失败", str(e))

    def run(self):
        """运行应用程序"""
        self.root.mainloop()


if __name__ == "__main__":
    app = FunctionMusicApp()
    app.run()

import numpy as np
import sounddevice as sd

class AudioSynthesizer:
    """实时音频合成引擎"""
    
    def __init__(self, sample_rate=44100):
        self.sample_rate = sample_rate
    
    def synthesize(self, func, x_range=(0, 10), duration=5, 
                   freq_range=(220, 880), amplitude=0.5):
        """合成音频
        
        Returns:
            numpy数组: 音频波形数据
        """
        t = np.linspace(0, duration, int(self.sample_rate * duration))
        x = x_range[0] + t / duration * (x_range[1] - x_range[0])
        
        # 计算函数值
        y = np.array([func(xi) for xi in x])
        
        # 映射到频率
        y_min, y_max = y.min(), y.max()
        if y_min == y_max:
            y_min, y_max = -1, 1
        
        frequencies = freq_range[0] + (y - y_min) / (y_max - y_min) * \
                     (freq_range[1] - freq_range[0])
        
        # 生成基础波形（正弦波）
        audio = amplitude * np.sin(2 * np.pi * frequencies * t)
        
        # 添加ADSR包络
        envelope = self._adsr_envelope(duration, self.sample_rate)
        audio = audio * envelope
        
        # 归一化
        audio = audio / np.max(np.abs(audio) + 0.001)
        
        return audio
    
    def _adsr_envelope(self, duration, sample_rate, 
                       attack=0.1, decay=0.2, sustain=0.7, release=0.3):
        """ADSR包络生成器"""
        length = int(sample_rate * duration)
        envelope = np.ones(length)
        
        attack_samples = int(sample_rate * attack)
        decay_samples = int(sample_rate * decay)
        release_samples = int(sample_rate * release)
        
        # Attack阶段
        if attack_samples > 0:
            envelope[:attack_samples] = np.linspace(0, 1, attack_samples)
        
        # Decay阶段
        if decay_samples > 0:
            decay_end = attack_samples + decay_samples
            envelope[attack_samples:decay_end] = np.linspace(1, sustain, decay_samples)
        
        # Release阶段
        if release_samples > 0:
            envelope[-release_samples:] = np.linspace(sustain, 0, release_samples)
        
        return envelope
    
    def play(self, audio):
        """播放音频"""
        sd.play(audio, self.sample_rate)
        sd.wait()
class MusicMapper:
    """将数学值映射到音乐参数"""
    
    @staticmethod
    def value_to_pitch(value, min_val, max_val, midi_min=36, midi_max=96):
        """值 → MIDI音高 (36=C2, 96=C7)"""
        normalized = (value - min_val) / (max_val - min_val)
        return int(midi_min + normalized * (midi_max - midi_min))
    
    @staticmethod
    def value_to_velocity(value, min_val, max_val, vel_min=30, vel_max=127):
        """值 → 力度 (音量)"""
        normalized = (value - min_val) / (max_val - min_val)
        return int(vel_min + normalized * (vel_max - vel_min))
    
    @staticmethod
    def value_to_duration(value, min_val, max_val, dur_min=240, dur_max=960):
        """值 → 音符时值 (MIDI ticks)"""
        normalized = (value - min_val) / (max_val - min_val)
        return int(dur_min + normalized * (dur_max - dur_min))
    
    @staticmethod
    def derivative_to_modulation(derivative, min_deriv, max_deriv):
        """导数 → 颤音/调制深度"""
        return abs(derivative) / (max_deriv - min_deriv + 0.001)
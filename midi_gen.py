import mido
from mido import Message, MidiFile, MidiTrack

class MidiGenerator:
    """生成标准MIDI文件"""
    
    def __init__(self, tempo=120, ticks_per_beat=480):
        self.tempo = tempo
        self.ticks_per_beat = ticks_per_beat
    
    def generate(self, notes, durations, velocities=None, output_file="output.mid"):
        """生成MIDI文件
        
        Args:
            notes: 音符编号列表 (36-96)
            durations: 持续时间列表 (tick数)
            velocities: 力度列表 (0-127)
            output_file: 输出文件名
        """
        mid = MidiFile(ticks_per_beat=self.ticks_per_beat)
        track = MidiTrack()
        mid.tracks.append(track)
        
        # 设置轨道元信息
        track.append(mido.MetaMessage('set_tempo', 
                                      tempo=mido.bpm2tempo(self.tempo)))
        track.append(mido.MetaMessage('track_name', 
                                      name='Function Music'))
        track.append(mido.MetaMessage('time_signature', 
                                      numerator=4, denominator=4))
        
        # 添加音符
        for i, note in enumerate(notes):
            velocity = velocities[i] if velocities else 64
            duration = durations[i] if i < len(durations) else 480
            
            track.append(Message('note_on', note=note, 
                                velocity=velocity, time=0))
            track.append(Message('note_off', note=note, 
                                velocity=velocity, time=duration))
        
        mid.save(output_file)
        return output_file

    def generate_multi_track(self, tracks, output_file="output.mid"):
        """生成多音轨MIDI文件

        Args:
            tracks: list of dicts, each with:
                - name: str (track name)
                - notes: list[int] (MIDI note numbers)
                - durations: list[int] (ticks)
                - velocities: list[int] (optional, default 64)
                - program: int (optional, MIDI program number 0-127)
            output_file: 输出文件名
        """
        mid = MidiFile(ticks_per_beat=self.ticks_per_beat)

        for track_data in tracks:
            track = MidiTrack()
            mid.tracks.append(track)

            # 轨道元信息 (仅在第一个轨道设置tempo/time_signature)
            if len(mid.tracks) == 1:
                track.append(mido.MetaMessage('set_tempo',
                                              tempo=mido.bpm2tempo(self.tempo)))
                track.append(mido.MetaMessage('time_signature',
                                              numerator=4, denominator=4))
            track.append(mido.MetaMessage('track_name',
                                          name=track_data.get('name', 'Untitled')))

            # 可选：设置音色（Program Change）
            program = track_data.get('program')
            if program is not None:
                track.append(Message('program_change', program=program, time=0))

            # 添加音符
            notes = track_data.get('notes', [])
            durations = track_data.get('durations', [480] * len(notes))
            velocities = track_data.get('velocities', [64] * len(notes))

            for i, note in enumerate(notes):
                vel = velocities[i] if i < len(velocities) else 64
                dur = durations[i] if i < len(durations) else 480
                track.append(Message('note_on', note=note, velocity=vel, time=0))
                track.append(Message('note_off', note=note, velocity=vel, time=dur))

        mid.save(output_file)
        return output_file
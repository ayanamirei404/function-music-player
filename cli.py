import numpy as np
import time
from parser import SafeFunctionParser
from mapper import MusicMapper
from midi_gen import MidiGenerator

def main_cli():
    """命令行版本"""
    parser = SafeFunctionParser()
    mapper = MusicMapper()
    midi_gen = MidiGenerator()
    
    print("=" * 50)
    print("函数表达式转音乐 - 命令行版本")
    print("=" * 50)
    
    while True:
        # 用户输入
        func_str = input("\n请输入函数 f(x) = (输入'quit'退出): ")
        if func_str.lower() == 'quit':
            break
        
        # 解析函数
        try:
            func = parser.parse(func_str)
        except Exception as e:
            print(f"解析错误: {e}")
            continue
        
        # 参数设置
        x_start = float(input("x起始值 [0]: ") or "0")
        x_end = float(input("x结束值 [10]: ") or "10")
        num_notes = int(input("音符数量 [64]: ") or "64")
        
        # 采样
        x_values = np.linspace(x_start, x_end, num_notes)
        y_values = [func(x) for x in x_values]
        
        # 映射
        y_min, y_max = min(y_values), max(y_values)
        notes = [mapper.value_to_pitch(y, y_min, y_max) for y in y_values]
        
        # 生成并保存
        filename = f"music_{int(time.time())}.mid"
        midi_gen.generate(notes, [480] * len(notes), output_file=filename)
        
        print(f"✅ MIDI已保存: {filename}")

if __name__ == "__main__":
    main_cli()
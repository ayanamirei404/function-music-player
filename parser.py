import math
import ast
from tem_bezi import bezier_func

class SafeFunctionParser:
    """安全的数学表达式解析器"""

    def __init__(self):
        self.safe_functions = {
            'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
            'asin': math.asin, 'acos': math.acos, 'atan': math.atan,
            'sinh': math.sinh, 'cosh': math.cosh, 'tanh': math.tanh,
            'exp': math.exp, 'log': math.log, 'log10': math.log10,
            'sqrt': math.sqrt, 'abs': abs, 'ceil': math.ceil,
            'floor': math.floor, 'mod': math.fmod,
            'pi': math.pi, 'e': math.e,
            'min': min, 'max': max, 'sum': sum,
            'bezier_curve': bezier_func,
        }
    
    def parse(self, func_str: str):
        """解析函数字符串为可调用对象"""
        def evaluate(x: float) -> float:
            safe_env = {**self.safe_functions, 'x': x}
            code = compile(func_str, '<string>', 'eval')
            return eval(code, {"__builtins__": {}}, safe_env)
        return evaluate
from .python_analyzer import PythonAnalyzer
from .cpp_java_analyzer import CppJavaAnalyzer
from .base_analyzer import BaseAnalyzer

def get_analyzer(code: str, language: str) -> BaseAnalyzer:
    """
    Factory function to retrieve the appropriate static analyzer for a given language.
    """
    lang = language.lower().strip()
    if lang == "python":
        return PythonAnalyzer(code)
    elif lang in ("cpp", "c++", "java"):
        # Map C++ aliases
        normalized_lang = "cpp" if lang in ("cpp", "c++") else "java"
        return CppJavaAnalyzer(code, normalized_lang)
    else:
        raise ValueError(f"Unsupported language for static analysis: {language}")

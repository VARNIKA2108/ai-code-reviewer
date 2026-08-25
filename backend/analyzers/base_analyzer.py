import abc

class BaseAnalyzer(abc.ABC):
    """
    Abstract base class for static code analyzers.
    Provides basic code metrics and defines the interface for language-specific static analysis.
    """
    def __init__(self, code: str, language: str):
        self.code = code
        self.language = language

    def get_basic_metrics(self) -> dict:
        """
        Calculates basic line and character counts.
        """
        lines = self.code.splitlines()
        non_empty_lines = [line for line in lines if line.strip()]
        
        # Simple heuristic for token count estimation (approx 4 chars per token)
        estimated_tokens = len(self.code) // 4
        
        return {
            "total_lines": len(lines),
            "logical_lines": len(non_empty_lines),
            "character_count": len(self.code),
            "estimated_tokens": estimated_tokens
        }

    @abc.abstractmethod
    def analyze(self) -> dict:
        """
        Performs static analysis and returns a dictionary of findings, including:
        - complexity: dict with time_complexity, space_complexity, and explanation
        - issues: list of static analysis issue dicts
        """
        pass

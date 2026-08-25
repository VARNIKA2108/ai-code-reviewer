import ast
from .base_analyzer import BaseAnalyzer

class PythonAnalyzer(BaseAnalyzer):
    """
    AST-based analyzer for Python code.
    Provides deterministic estimates for complexity and checks for common code issues.
    """
    def __init__(self, code: str):
        super().__init__(code, "python")

    def analyze(self) -> dict:
        metrics = self.get_basic_metrics()
        issues = []
        
        try:
            tree = ast.parse(self.code)
        except SyntaxError as e:
            # If code doesn't parse, return a critical syntax issue
            return {
                "metrics": metrics,
                "complexity": {
                    "time": "Unknown",
                    "space": "Unknown",
                    "explanation": f"Syntax error prevents AST complexity analysis: {e.msg}"
                },
                "issues": [
                    {
                        "severity": "critical",
                        "category": "syntax",
                        "line": e.lineno or 1,
                        "description": f"Syntax Error: {e.msg}",
                        "suggestion": "Correct the syntax error to enable static analysis and execution."
                    }
                ]
            }

        # Analyze the AST
        max_loop_depth = 0
        has_recursion = False
        has_eval_or_exec = False
        
        # Helper to find maximum nested loop depth
        def get_max_loop_depth(node, current_depth=0):
            nonlocal max_loop_depth
            is_loop = isinstance(node, (ast.For, ast.While, ast.AsyncFor))
            new_depth = current_depth + 1 if is_loop else current_depth
            max_loop_depth = max(max_loop_depth, new_depth)
            
            for child in ast.iter_child_nodes(node):
                get_max_loop_depth(child, new_depth)

        get_max_loop_depth(tree)

        # Walk AST for issue detection
        for node in ast.walk(tree):
            # Check for functions (recursion & docstrings)
            if isinstance(node, ast.FunctionDef):
                func_name = node.name
                
                # Check for recursion
                for subnode in ast.walk(node):
                    if isinstance(subnode, ast.Call) and isinstance(subnode.func, ast.Name):
                        if subnode.func.id == func_name:
                            has_recursion = True
                            issues.append({
                                "severity": "warning",
                                "category": "performance",
                                "line": subnode.lineno,
                                "description": f"Recursive call detected in function '{func_name}'",
                                "suggestion": "Ensure there is a base case to prevent Infinite Recursion (Stack Overflow). Consider an iterative approach if recursion depth is large."
                            })

                # Check for docstrings
                if not ast.get_docstring(node):
                    issues.append({
                        "severity": "info",
                        "category": "style",
                        "line": node.lineno,
                        "description": f"Function '{func_name}' is missing a docstring",
                        "suggestion": "Add a descriptive docstring explaining arguments, return value, and purpose."
                    })

            # Check for eval or exec
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                if node.func.id in ("eval", "exec"):
                    has_eval_or_exec = True
                    issues.append({
                        "severity": "critical",
                        "category": "security",
                        "line": node.lineno,
                        "description": f"Use of unsafe function '{node.func.id}' detected",
                        "suggestion": "Avoid eval() or exec() as they allow execution of arbitrary code, presenting major security risks. Use safer alternatives like ast.literal_eval or structured data parsing."
                    })

            # Check for empty except block
            if isinstance(node, ast.ExceptHandler):
                if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                    issues.append({
                        "severity": "warning",
                        "category": "style",
                        "line": node.lineno,
                        "description": "Empty exception handler (try-except-pass block) detected",
                        "suggestion": "Avoid silencing exceptions silently. Log the error or handle it explicitly so unexpected errors do not go unnoticed."
                    })

            # Check for global variables declaration inside function
            if isinstance(node, ast.Global):
                issues.append({
                    "severity": "info",
                    "category": "style",
                    "line": node.lineno,
                    "description": f"Global statement used for variables: {', '.join(node.names)}",
                    "suggestion": "Minimize global variables to prevent side effects and keep functions pure/testable. Consider passing arguments or returning values instead."
                })

        # Calculate time & space complexities based on static findings
        if max_loop_depth == 0:
            time_comp = "O(1)"
            space_comp = "O(1)"
            explanation = "No loops or recursion detected. Code executes in constant time."
        elif max_loop_depth == 1:
            time_comp = "O(N)"
            space_comp = "O(1)"
            explanation = "Single level loop detected. Code scales linearly with input size."
        elif max_loop_depth == 2:
            time_comp = "O(N^2)"
            space_comp = "O(1)"
            explanation = "Nested loops detected (depth of 2). Quadratic runtime behavior. Can be slow for large inputs."
        else:
            time_comp = f"O(N^{max_loop_depth})"
            space_comp = "O(1)"
            explanation = f"Highly nested loops (depth of {max_loop_depth}) detected. High polynomial complexity. Strongly consider optimizing."

        if has_recursion:
            time_comp = f"{time_comp} or O(2^N)" if max_loop_depth > 0 else "O(N) (Recursive)"
            space_comp = "O(N)"
            explanation += " Recursion detected, requiring linear call stack space O(N)."

        return {
            "metrics": metrics,
            "complexity": {
                "time": time_comp,
                "space": space_comp,
                "explanation": explanation
            },
            "issues": issues
        }

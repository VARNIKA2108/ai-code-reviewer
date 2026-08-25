import re
from .base_analyzer import BaseAnalyzer

class CppJavaAnalyzer(BaseAnalyzer):
    """
    Regex & lexical-scan based heuristic static analyzer for C++ and Java code.
    Analyzes code blocks, estimates complexity, and flags common issues.
    """
    def __init__(self, code: str, language: str):
        super().__init__(code, language)

    def analyze(self) -> dict:
        metrics = self.get_basic_metrics()
        issues = []
        
        # Strip comments for cleaner regex scan
        clean_code = self._strip_comments()
        
        # Heuristic loop-nesting detection
        max_loop_depth = self._estimate_loop_depth(clean_code)
        
        # Recursion check
        has_recursion = self._check_recursion(clean_code)
        
        # Language-specific checks
        if self.language == "cpp":
            self._analyze_cpp(clean_code, issues)
        elif self.language == "java":
            self._analyze_java(clean_code, issues)
            
        # Determine complexities based on loop depth & recursion
        if max_loop_depth == 0:
            time_comp = "O(1)"
            space_comp = "O(1)"
            explanation = "No nested loops or recursive logic found in lexical scan."
        elif max_loop_depth == 1:
            time_comp = "O(N)"
            space_comp = "O(1)"
            explanation = "Single level loop detected. Code scales linearly with input size."
        elif max_loop_depth == 2:
            time_comp = "O(N^2)"
            space_comp = "O(1)"
            explanation = "Double nested loops detected. Quadratic runtime behavior."
        else:
            time_comp = f"O(N^{max_loop_depth})"
            space_comp = "O(1)"
            explanation = f"Deeply nested loops (depth of {max_loop_depth}) detected statically."

        if has_recursion:
            time_comp = f"{time_comp} or O(2^N)" if max_loop_depth > 0 else "O(N) (Recursive)"
            space_comp = "O(N)"
            explanation += " Potential recursion detected, indicating stack usage."

        return {
            "metrics": metrics,
            "complexity": {
                "time": time_comp,
                "space": space_comp,
                "explanation": explanation
            },
            "issues": issues
        }

    def _strip_comments(self) -> str:
        """
        Removes single-line and multi-line comments from code.
        """
        # Remove multi-line /* ... */
        code = re.sub(r'/\*.*?\*/', '', self.code, flags=re.DOTALL)
        # Remove single-line // ...
        code = re.sub(r'//.*', '', code)
        return code

    def _estimate_loop_depth(self, code: str) -> int:
        """
        Estimates the maximum nested loop depth by counting open braces after loop statements.
        """
        lines = code.splitlines()
        max_depth = 0
        current_depth = 0
        
        # Stack to keep track of brace depths where loops were active
        # Elements are brace depth levels at which loops started
        active_loops = []
        brace_level = 0
        
        loop_pattern = re.compile(r'\b(for|while)\b')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # If the line contains a loop keyword
            if loop_pattern.search(line):
                # The loop starts. It is active at the current brace level
                active_loops.append(brace_level)
                current_depth = len(active_loops)
                max_depth = max(max_depth, current_depth)
                
            # Track braces on this line
            for char in line:
                if char == '{':
                    brace_level += 1
                elif char == '}':
                    brace_level -= 1
                    # If we exit the brace level where a loop was defined, that loop is no longer active
                    while active_loops and active_loops[-1] >= brace_level:
                        active_loops.pop()
                        current_depth = len(active_loops)
                        
        return max_depth

    def _check_recursion(self, code: str) -> bool:
        """
        Heuristic check for recursive functions: searches for a function/method signature
        and checks if that identifier is called inside its body.
        """
        # Match class methods/functions: name followed by parameters and opening bracket
        # E.g., void dfs(...) {, int fibonacci(...) {
        func_defs = re.findall(r'\b(\w+)\s*\([^)]*\)\s*\{', code)
        
        for func_name in func_defs:
            if func_name in ["if", "for", "while", "switch", "catch", "main"]:
                continue
                
            # Check if this function name is called later inside the code block
            # Look for func_name(...)
            calls = re.findall(rf'\b{func_name}\s*\(', code)
            # A recursive function definition will have its name at least twice: 1 for def, 1+ for call
            if len(calls) > 1:
                return True
        return False

    def _analyze_cpp(self, code: str, issues: list):
        """
        Performs static analysis checks specific to C++.
        """
        lines = code.splitlines()
        
        for i, line in enumerate(lines, 1):
            # Check for raw goto statements
            if re.search(r'\bgoto\b', line):
                issues.append({
                    "severity": "warning",
                    "category": "style",
                    "line": i,
                    "description": "Use of 'goto' statement detected",
                    "suggestion": "Avoid using 'goto' as it makes code flow hard to follow ('spaghetti code'). Use structured control flow statements (break, continue, return, loops)."
                })
                
            # Check for raw allocation functions
            if re.search(r'\b(malloc|free)\b', line):
                issues.append({
                    "severity": "warning",
                    "category": "performance",
                    "line": i,
                    "description": "Use of legacy C memory allocation (malloc/free) detected",
                    "suggestion": "In modern C++, prefer constructor/destructor wrappers (RAII) and smart pointers (std::unique_ptr, std::shared_ptr) or standard containers (std::vector)."
                })
                
            # Check for new/delete keyword
            if re.search(r'\b(new|delete)\b', line) and not re.search(r'\bstd::\b', line):
                # Simple hint for memory leak protection
                issues.append({
                    "severity": "info",
                    "category": "performance",
                    "line": i,
                    "description": "Raw 'new' or 'delete' operators used",
                    "suggestion": "Consider wrapping raw resource allocations in smart pointers (std::make_unique or std::make_shared) to ensure exception safety and avoid memory leaks."
                })

            # Check for unsafe buffer functions
            if re.search(r'\b(strcpy|gets|sprintf)\b', line):
                issues.append({
                    "severity": "critical",
                    "category": "security",
                    "line": i,
                    "description": f"Use of unsafe buffer/string function detected: {re.search(r'(strcpy|gets|sprintf)', line).group(0)}",
                    "suggestion": "These functions are vulnerable to buffer overflow attacks. Replace strcpy with strncpy or std::string, gets with fgets, and sprintf with snprintf or std::stringstream."
                })

    def _analyze_java(self, code: str, issues: list):
        """
        Performs static analysis checks specific to Java.
        """
        lines = code.splitlines()
        
        for i, line in enumerate(lines, 1):
            # Check for System.out.println
            if re.search(r'System\.out\.print', line):
                issues.append({
                    "severity": "info",
                    "category": "style",
                    "line": i,
                    "description": "Console output ('System.out.print/ln') used directly",
                    "suggestion": "In production-grade applications, use a logging framework (like SLF4J, Logback, or Log4j) to manage log levels, target outputs, and formatting."
                })
                
            # Check for catching raw Exception/Throwable
            if re.search(r'catch\s*\(\s*(Exception|Throwable)\b', line):
                issues.append({
                    "severity": "warning",
                    "category": "style",
                    "line": i,
                    "description": "Catching general Exception or Throwable class",
                    "suggestion": "Catching generic Exception can hide underlying structural errors (like NullPointerException or class cast issues). Catch specific, checked exceptions whenever possible."
                })
                
            # Check for manual GC calls
            if re.search(r'System\.gc\(\)', line):
                issues.append({
                    "severity": "warning",
                    "category": "performance",
                    "line": i,
                    "description": "Explicit Garbage Collection request ('System.gc()') called",
                    "suggestion": "Avoid calling System.gc() as it triggers a full stop-the-world garbage collection, which hurts performance. Let the JVM manage garbage collection automatically."
                })

            # Check for raw thread instantiation
            if re.search(r'new\s+Thread\s*\(', line):
                issues.append({
                    "severity": "info",
                    "category": "performance",
                    "line": i,
                    "description": "Direct creation of Thread object",
                    "suggestion": "Instead of creating and starting raw threads, use Java's ExecutorService or thread pools (java.util.concurrent.Executors) to manage thread reuse and lifecycle efficiently."
                })

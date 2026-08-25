import os
import json
import logging
import google.generativeai as genai
from typing import Optional, Dict, Any
from ..schemas.review import ReviewResponse, BugReport, ComplexityEstimate

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIReviewerService:
    """
    Service for invoking LLM-based code reviews.
    Uses Google Gemini API if GEMINI_API_KEY is present,
    otherwise falls back to a smart mock review leveraging static analysis.
    """
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.is_mock = not bool(self.api_key)
        
        if not self.is_mock:
            logger.info("Initializing Gemini API client for AI Code Reviewer.")
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel("gemini-1.5-flash")
        else:
            logger.warning("No GEMINI_API_KEY set. AI Code Reviewer running in MOCK FALLBACK MODE.")

    def review_code(self, code: str, language: str, rules: Optional[str] = None, static_results: Optional[Dict[str, Any]] = None) -> ReviewResponse:
        """
        Executes code review via Gemini API or falls back to mock reviewer.
        """
        if self.is_mock:
            return self._generate_mock_review(code, language, rules, static_results)
            
        prompt = self._build_prompt(code, language, rules)
        
        try:
            logger.info(f"Sending prompt to Gemini API for {language} review...")
            # Request JSON output using Gemini's generation_config
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json"
                )
            )
            
            # Parse the JSON response
            data = json.loads(response.text)
            
            # Extract and parse into Pydantic models
            bugs = []
            for bug_data in data.get("bugs", []):
                bugs.append(BugReport(
                    severity=bug_data.get("severity", "info"),
                    category=bug_data.get("category", "style"),
                    line=int(bug_data.get("line", 0)),
                    description=bug_data.get("description", ""),
                    suggestion=bug_data.get("suggestion", "")
                ))
                
            complexity_data = data.get("complexity", {})
            complexity = ComplexityEstimate(
                time=complexity_data.get("time", "Unknown"),
                space=complexity_data.get("space", "Unknown"),
                explanation=complexity_data.get("explanation", "")
            )
            
            return ReviewResponse(
                explanation=data.get("explanation", "No explanation generated."),
                bugs=bugs,
                improvements=data.get("improvements", []),
                optimizations=data.get("optimizations", []),
                complexity=complexity,
                static_analysis=static_results or {},
                optimized_code=data.get("optimized_code", code)
            )
            
        except Exception as e:
            logger.error(f"Gemini API review failed: {e}. Falling back to mock review.")
            # If the API call fails or JSON fails to parse, fallback to the mock generator
            return self._generate_mock_review(code, language, rules, static_results, api_error=str(e))

    def _build_prompt(self, code: str, language: str, rules: Optional[str]) -> str:
        rules_part = f"\nCustom reviewer guidelines/instructions for this session:\n{rules}" if rules else ""
        
        return f"""You are an expert AI Code Reviewer. Perform a rigorous, professional review of the following {language} code.

Code to review:
```{language}
{code}
```

Instructions:
1. Analyze the code structure, logic, safety, performance, and formatting.
2. Explain the code's high-level purpose and behavior.
3. Identify bugs, syntax issues, security vulnerabilities, or styling guideline issues. 
   For each issue, specify:
   - severity: "critical" (prevents execution or is a severe security flaw), "warning" (potential bug/bad practice), or "info" (styling or minor suggestion).
   - category: "syntax", "security", "style", or "performance".
   - line: 1-indexed line number where the issue occurs, or 0 if it is a general issue.
   - description: clear, technical explanation of the issue.
   - suggestion: clear action to fix or improve it.
4. List general readability and idiomatic code improvements (naming, docstrings, formatting).
5. Suggest specific optimizations for runtime speed and memory consumption.
6. Estimate the Time and Space complexity in Big-O notation, with a detailed explanation of your mathematical bounds.
7. Provide a fully optimized, production-ready, refactored, and commented version of the code that fixes all issues.

{rules_part}

Your response MUST be a single, valid JSON object containing exactly these fields. Do not include markdown code block formatting (like ```json) in your raw response:
{{
  "explanation": "string explaining the code purpose",
  "bugs": [
    {{
      "severity": "critical" | "warning" | "info",
      "category": "syntax" | "security" | "style" | "performance",
      "line": 10,
      "description": "issue description",
      "suggestion": "fix description"
    }}
  ],
  "improvements": ["improvement 1", "improvement 2"],
  "optimizations": ["optimization 1", "optimization 2"],
  "complexity": {{
    "time": "O(N^2)",
    "space": "O(1)",
    "explanation": "complexity explanation text"
  }},
  "optimized_code": "fully refactored code string"
}}"""

    def _generate_mock_review(self, code: str, language: str, rules: Optional[str], static_results: Optional[Dict[str, Any]], api_error: Optional[str] = None) -> ReviewResponse:
        """
        Generates a realistic review response statically using code keywords and AST results.
        Ensures the UI can be fully explored without an active Gemini API key.
        """
        logger.info("Generating mock code review results...")
        
        # Pull details from static analysis if available
        static_issues = static_results.get("issues", []) if static_results else []
        static_complexity = static_results.get("complexity", {}) if static_results else {}
        
        # Build initial bugs list from static issues
        bugs = []
        for issue in static_issues:
            bugs.append(BugReport(
                severity=issue.get("severity", "info"),
                category=issue.get("category", "style"),
                line=issue.get("line", 0),
                description=issue.get("description", "Issue detected statically."),
                suggestion=issue.get("suggestion", "Fix this static violation.")
            ))
            
        # If API failed, warn the user in the bugs list
        if api_error:
            bugs.insert(0, BugReport(
                severity="warning",
                category="security",
                line=0,
                description=f"Gemini API request failed: {api_error}",
                suggestion="The reviewer has run in Mock Fallback Mode using static analysis. Please check your GEMINI_API_KEY environment variable if you want complete AI reviews."
            ))
        else:
            bugs.insert(0, BugReport(
                severity="info",
                category="style",
                line=0,
                description="Reviewer running in offline/Mock Mode (no GEMINI_API_KEY provided).",
                suggestion="To trigger live, autoregressive AI reviews from the Gemini model, set your GEMINI_API_KEY in the backend `.env` file."
            ))

        # Basic analysis of code content for mock descriptions
        code_lower = code.lower()
        
        # 1. High-level explanation heuristic
        explanation = f"This is a {language} script. "
        if "sort" in code_lower:
            explanation += "It appears to implement a sorting algorithm, organizing elements in a collection."
        elif "fib" in code_lower or "fact" in code_lower:
            explanation += "It implements a mathematical or recursive calculation sequence (e.g., Fibonacci or Factorial)."
        elif "search" in code_lower:
            explanation += "It performs searching operations on a data structure to retrieve matching elements."
        else:
            explanation += "It processes variables and handles structured operations. The static analyzer successfully parsed its token boundaries."

        # 2. General improvements & optimizations heuristics
        improvements = ["Follow standard naming conventions (camelCase/snake_case) consistently."]
        optimizations = ["Avoid redundant memory re-allocations in intensive execution paths."]
        
        if language == "python":
            improvements.append("Ensure PEP 8 guidelines are followed (e.g., proper spacing around operators).")
            optimizations.append("Use list comprehensions or built-in generator expressions instead of explicit append loops for speed.")
        elif language == "cpp":
            improvements.append("Use std::string and standard vectors instead of C-style character arrays.")
            optimizations.append("Pass heavy class objects or structures by const reference `const Type&` to avoid copying overhead.")
        elif language == "java":
            improvements.append("Adhere to Java Code Conventions for brackets and naming.")
            optimizations.append("Use StringBuilder instead of string concatenation inside loops to prevent heap churning.")

        if "print" in code_lower or "cout" in code_lower or "system.out" in code_lower:
            improvements.append("Consider migrating debug prints to a production-ready logger or diagnostic tracing facility.")

        # 3. Formulate optimized code (mock version: simple linting or adding comments)
        lines = code.splitlines()
        optimized_lines = []
        optimized_lines.append(f"// Optimized and Refactored {language.capitalize()} Version (Mock Review)")
        optimized_lines.append("// Real Gemini reviews will output completely refactored source code.")
        
        for line in lines:
            # Simple indentation cleanups
            stripped = line.strip()
            if stripped.startswith("def ") or stripped.startswith("public ") or "void " in stripped:
                optimized_lines.append(f"// Refactored method signature")
            optimized_lines.append(line)
            
        optimized_code = "\n".join(optimized_lines)

        # 4. Complexity bounds mapping
        time_est = static_complexity.get("time", "O(1)")
        space_est = static_complexity.get("space", "O(1)")
        expl_est = static_complexity.get("explanation", "Estimated statically.")

        complexity = ComplexityEstimate(
            time=time_est,
            space=space_est,
            explanation=f"Estimated statically based on structure: {expl_est}"
        )

        return ReviewResponse(
            explanation=explanation,
            bugs=bugs,
            improvements=improvements,
            optimizations=optimizations,
            complexity=complexity,
            static_analysis=static_results or {},
            optimized_code=optimized_code
        )

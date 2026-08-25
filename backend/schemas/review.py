from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class BugReport(BaseModel):
    severity: str = Field(..., description="Severity of the issue: 'critical', 'warning', or 'info'")
    category: str = Field(..., description="Category: 'syntax', 'security', 'style', 'performance'")
    line: int = Field(..., description="1-indexed line number where the issue occurs, or 0 if general")
    description: str = Field(..., description="Detailed description of the issue")
    suggestion: str = Field(..., description="Actionable recommendation to resolve the issue")

class ComplexityEstimate(BaseModel):
    time: str = Field(..., description="Estimated time complexity in Big-O notation (e.g., O(N log N))")
    space: str = Field(..., description="Estimated space complexity in Big-O notation (e.g., O(N))")
    explanation: str = Field(..., description="Detailed explanation of the complexity bounds")

class ReviewRequest(BaseModel):
    code: str = Field(..., description="The source code to review")
    language: str = Field(..., description="The programming language: 'python', 'cpp', or 'java'")
    rules: Optional[str] = Field(None, description="Optional custom instructions or rules for this review session")

class ReviewResponse(BaseModel):
    explanation: str = Field(..., description="A clear, high-level summary of the code and its behavior")
    bugs: List[BugReport] = Field(default_factory=list, description="List of identified bugs, security issues, or styling violations")
    improvements: List[str] = Field(default_factory=list, description="General improvement suggestions for readability, idiomatic usage, etc.")
    optimizations: List[str] = Field(default_factory=list, description="Optimization suggestions to improve execution speed or memory foot-print")
    complexity: ComplexityEstimate = Field(..., description="LLM-estimated time and space complexity information")
    static_analysis: Dict[str, Any] = Field(default_factory=dict, description="Results from deterministic static analyzer (metrics, static complexity, static issues)")
    optimized_code: str = Field(..., description="The fully optimized version of the submitted code")

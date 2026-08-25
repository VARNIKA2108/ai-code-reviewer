import sys
import os

# Add parent directory to path to support package structure
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.analyzers import get_analyzer

# Template codes replicated directly in python to run standalone tests
CODE_TEMPLATES = {
  "python": """def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n-i-1):
            if arr[j] > arr[j+1]:
                # Swap elements
                temp = arr[j]
                arr[j] = arr[j+1]
                arr[j+1] = temp
    return arr

# Unsafe usage of eval
user_input = "1 + 2"
print("Result is:", eval(user_input))
""",
  "cpp": """#include <iostream>
#include <cstring>

int fibonacci(int n) {
    if (n <= 1) return n;
    return fibonacci(n - 1) + fibonacci(n - 2);
}

int main() {
    int n = 10;
    std::cout << "Fibonacci of " << n << " is: " << fibonacci(n) << std::endl;
    
    // Unsafe string operation
    char source[] = "Hello World";
    char dest[5];
    strcpy(dest, source); // Buffer overflow vulnerability!
    
    goto end;
    std::cout << "Skipped text" << std::endl;
end:
    return 0;
}
""",
  "java": """public class CodeSnippet {
    public static void printSequence(int n) {
        // Direct System.out check
        System.out.println("Starting print sequence...");
        
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < i; j++) {
                System.out.print("*");
            }
            System.out.println();
        }
    }

    public static void main(String[] args) {
        printSequence(5);
        
        try {
            // General exception catching
            int value = 10 / 0;
        } catch (Exception e) {
            e.printStackTrace();
        }
        
        // Manual garbage collection trigger
        System.gc();
    }
}
"""
}

def test_python_analyzer():
    print("Testing Python Analyzer...")
    code = CODE_TEMPLATES["python"]
    analyzer = get_analyzer(code, "python")
    results = analyzer.analyze()
    
    # Assertions
    assert results["metrics"]["total_lines"] > 0, "Lines should be > 0"
    assert results["complexity"]["time"] == "O(N^2)", f"Expected O(N^2), got {results['complexity']['time']}"
    
    # Verify issues found
    eval_issue = any(issue["category"] == "security" and "eval" in issue["description"] for issue in results["issues"])
    assert eval_issue, "Should detect unsafe eval usage"
    
    print("Python Analyzer test: PASSED")
    print(f"  Estimated Time Complexity: {results['complexity']['time']}")
    print(f"  Estimated Space Complexity: {results['complexity']['space']}")
    print(f"  Found Issues: {len(results['issues'])}")
    for issue in results["issues"]:
        print(f"    - Line {issue['line']} [{issue['severity']}]: {issue['description']}")
    print("-" * 50)

def test_cpp_analyzer():
    print("Testing C++ Analyzer...")
    code = CODE_TEMPLATES["cpp"]
    analyzer = get_analyzer(code, "cpp")
    results = analyzer.analyze()
    
    # Assertions
    assert results["metrics"]["total_lines"] > 0, "Lines should be > 0"
    
    # Verify issues found
    strcpy_issue = any(issue["category"] == "security" and "strcpy" in issue["description"] for issue in results["issues"])
    goto_issue = any(issue["category"] == "style" and "goto" in issue["description"] for issue in results["issues"])
    
    assert strcpy_issue, "Should detect strcpy vulnerability"
    assert goto_issue, "Should detect goto code smell"
    
    print("C++ Analyzer test: PASSED")
    print(f"  Estimated Time Complexity: {results['complexity']['time']}")
    print(f"  Estimated Space Complexity: {results['complexity']['space']}")
    print(f"  Found Issues: {len(results['issues'])}")
    for issue in results["issues"]:
        print(f"    - Line {issue['line']} [{issue['severity']}]: {issue['description']}")
    print("-" * 50)

def test_java_analyzer():
    print("Testing Java Analyzer...")
    code = CODE_TEMPLATES["java"]
    analyzer = get_analyzer(code, "java")
    results = analyzer.analyze()
    
    # Assertions
    assert results["metrics"]["total_lines"] > 0, "Lines should be > 0"
    assert "O(N^2)" in results["complexity"]["time"], f"Expected O(N^2) in time complexity, got {results['complexity']['time']}"
    
    # Verify issues found
    print_issue = any("System.out" in issue["description"] for issue in results["issues"])
    gc_issue = any("System.gc()" in issue["description"] for issue in results["issues"])
    
    assert print_issue, "Should detect console output"
    assert gc_issue, "Should detect manual GC trigger"
    
    print("Java Analyzer test: PASSED")
    print(f"  Estimated Time Complexity: {results['complexity']['time']}")
    print(f"  Estimated Space Complexity: {results['complexity']['space']}")
    print(f"  Found Issues: {len(results['issues'])}")
    for issue in results["issues"]:
        print(f"    - Line {issue['line']} [{issue['severity']}]: {issue['description']}")
    print("-" * 50)

if __name__ == "__main__":
    print("Running Analyzer Suite Verification...\n" + "=" * 50)
    try:
        test_python_analyzer()
        test_cpp_analyzer()
        test_java_analyzer()
        print("ALL STATIC ANALYZER VERIFICATIONS PASSED!")
    except AssertionError as e:
        print(f"VERIFICATION FAILURE: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"UNEXPECTED ERROR: {e}")
        sys.exit(1)

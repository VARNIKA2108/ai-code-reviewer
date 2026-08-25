import React, { useState, useEffect } from 'react'
import Editor from '@monaco-editor/react'
import { Play, Settings2, Sparkles } from 'lucide-react'

export const CODE_TEMPLATES = {
  python: `def bubble_sort(arr):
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
`,
  cpp: `#include <iostream>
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
`,
  java: `public class CodeSnippet {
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
`
}

export default function CodeEditor({ 
  code, 
  setCode, 
  language, 
  setLanguage, 
  rules, 
  setRules, 
  onSubmit, 
  loading 
}) {
  const [showRules, setShowRules] = useState(false)

  // Load language template if editor is empty or matches another template
  const handleLanguageChange = (e) => {
    const newLang = e.target.value
    const currentTemplate = CODE_TEMPLATES[language]
    
    // Swap code if empty or currently matching the old template
    if (!code.strip || code.trim() === '' || code.trim() === currentTemplate.trim()) {
      setCode(CODE_TEMPLATES[newLang])
    }
    setLanguage(newLang)
  }

  // Helper to map Monaco language key
  const getMonacoLanguage = (lang) => {
    if (lang === 'cpp') return 'cpp'
    return lang
  }

  return (
    <div className="editor-panel">
      <div className="editor-toolbar">
        <div className="toolbar-controls">
          <select 
            value={language} 
            onChange={handleLanguageChange}
            className="select-control"
            disabled={loading}
          >
            <option value="python">Python</option>
            <option value="cpp">C++</option>
            <option value="java">Java</option>
          </select>

          <button 
            type="button"
            className={`custom-rules-toggle ${showRules ? 'active' : ''}`}
            onClick={() => setShowRules(!showRules)}
            disabled={loading}
          >
            <Settings2 size={16} />
            <span>Review Focus</span>
          </button>
        </div>

        <button 
          onClick={onSubmit} 
          disabled={loading || !code.trim()}
          className="btn-primary"
        >
          {loading ? (
            <>
              <div className="spinner" style={{ width: 14, height: 14, borderWidth: 2 }} />
              <span>Analyzing...</span>
            </>
          ) : (
            <>
              <Sparkles size={16} />
              <span>Review Code</span>
            </>
          )}
        </button>
      </div>

      {showRules && (
        <div className="rules-overlay">
          <label style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)' }}>
            Custom Review Prompt / Architectural Guidelines
          </label>
          <textarea
            placeholder="E.g., 'Verify memory leaks and check if code follows thread safety guidelines...'"
            value={rules}
            onChange={(e) => setRules(e.target.value)}
            className="rules-textarea"
            disabled={loading}
          />
        </div>
      )}

      <div className="editor-container-wrapper">
        <Editor
          height="100%"
          language={getMonacoLanguage(language)}
          theme="vs-dark"
          value={code}
          onChange={(value) => setCode(value || '')}
          options={{
            minimap: { enabled: false },
            fontSize: 14,
            fontFamily: "var(--font-mono)",
            automaticLayout: true,
            lineHeight: 22,
            scrollbar: {
              verticalScrollbarSize: 8,
              horizontalScrollbarSize: 8
            },
            padding: { top: 16 }
          }}
        />
      </div>
    </div>
  )
}

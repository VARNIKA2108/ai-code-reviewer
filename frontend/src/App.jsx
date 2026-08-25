import React, { useState, useEffect } from 'react'
import Header from './components/Header'
import CodeEditor, { CODE_TEMPLATES } from './components/CodeEditor'
import ReviewResults from './components/ReviewResults'
import { Terminal, ShieldAlert, Sparkles, Code2 } from 'lucide-react'

// Base URL of our backend FastAPI server
const API_BASE_URL = 'http://localhost:8000'

export default function App() {
  const [language, setLanguage] = useState('python')
  const [code, setCode] = useState(CODE_TEMPLATES.python)
  const [rules, setRules] = useState('')
  
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [reviewData, setReviewData] = useState(null)
  const [systemStatus, setSystemStatus] = useState(null)

  // Poll backend health status on mount
  useEffect(() => {
    fetchSystemHealth()
  }, [])

  const fetchSystemHealth = async () => {
    try {
      const res = await fetch(`${API_BASE_URL}/health`)
      if (res.ok) {
        const data = await res.json()
        setSystemStatus(data)
      } else {
        setSystemStatus({ status: 'unhealthy', mock_mode: true })
      }
    } catch (err) {
      console.warn('Backend server not reachable on port 8000 yet.', err)
      setSystemStatus({ status: 'offline', mock_mode: true })
    }
  }

  const handleReviewCode = async () => {
    if (!code.trim()) return

    setLoading(true)
    setError(null)
    setReviewData(null)

    try {
      const response = await fetch(`${API_BASE_URL}/api/review`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          code,
          language,
          rules: rules.trim() || null
        })
      })

      if (!response.ok) {
        const errDetail = await response.json()
        throw new Error(errDetail.detail || `Server returned status ${response.status}`)
      }

      const data = await response.json()
      setReviewData(data)
      
      // Update system status based on mock_mode in review response
      if (data.static_analysis) {
        // If we got static analysis but mock indicators, let's refresh health check
        fetchSystemHealth()
      }
    } catch (err) {
      console.error('Code review failed:', err)
      setError({
        title: 'Review Analysis Failed',
        message: err.message || 'Make sure your FastAPI server is running on localhost:8000.'
      })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-container">
      {/* Header Banner */}
      <Header systemStatus={systemStatus} />

      {/* Main Workspace Split screen */}
      <main className="workspace-grid">
        
        {/* Left Side: Monaco Code Editor */}
        <CodeEditor
          code={code}
          setCode={setCode}
          language={language}
          setLanguage={setLanguage}
          rules={rules}
          setRules={setRules}
          onSubmit={handleReviewCode}
          loading={loading}
        />

        {/* Right Side: Results Display */}
        <section className="results-panel">
          {loading && (
            <div className="loader-overlay">
              <div className="spinner"></div>
              <p className="loader-text">Reviewing code structure & running static AST scanner...</p>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                Autoregressively generating improvement heuristics...
              </span>
            </div>
          )}

          {error && (
            <div style={{ padding: 24 }}>
              <div className="error-box">
                <ShieldAlert className="error-icon" />
                <div>
                  <h4 className="error-title">{error.title}</h4>
                  <p className="error-msg">{error.message}</p>
                  <button 
                    onClick={handleReviewCode}
                    className="btn-secondary"
                    style={{ marginTop: 12, borderColor: 'rgba(239, 68, 68, 0.4)', color: '#fff', backgroundColor: 'rgba(239, 68, 68, 0.1)' }}
                  >
                    Retry Analysis
                  </button>
                </div>
              </div>
            </div>
          )}

          {!loading && !error && !reviewData && (
            <div className="empty-state">
              <Code2 className="empty-state-icon" />
              <h2 style={{ fontSize: '1.25rem', color: 'var(--text-primary)', marginBottom: 8 }}>
                AI Code Review Panel
              </h2>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', maxWidth: 400, margin: '0 auto 20px', lineHeight: 1.5 }}>
                Submit your Python, C++, or Java code for automatic Big-O analysis, syntactic defect diagnostics, and refactoring suggestions.
              </p>
              <button 
                onClick={handleReviewCode}
                className="btn-primary"
                disabled={!code.trim()}
              >
                <Sparkles size={16} />
                <span>Get Started Now</span>
              </button>
            </div>
          )}

          {!loading && !error && reviewData && (
            <ReviewResults 
              reviewData={reviewData} 
              language={language}
            />
          )}
        </section>

      </main>
    </div>
  )
}

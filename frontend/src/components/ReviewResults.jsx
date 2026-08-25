import React, { useState } from 'react'
import Editor from '@monaco-editor/react'
import { 
  AlertOctagon, 
  AlertTriangle, 
  Info, 
  CheckCircle2, 
  Clipboard, 
  ClipboardCheck, 
  Sparkles, 
  FileText, 
  Cpu, 
  ShieldCheck 
} from 'lucide-react'
import ComplexityCard from './ComplexityCard'

export default function ReviewResults({ reviewData, language }) {
  const [activeTab, setActiveTab] = useState('summary')
  const [copied, setCopied] = useState(false)

  if (!reviewData) return null

  const handleCopyCode = async () => {
    try {
      await navigator.clipboard.writeText(reviewData.optimized_code)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch (err) {
      console.error('Failed to copy code: ', err)
    }
  }

  // Get issue severity icon
  const getSeverityIcon = (severity) => {
    switch (severity.toLowerCase()) {
      case 'critical':
        return <AlertOctagon className="issue-icon critical" />
      case 'warning':
        return <AlertTriangle className="issue-icon warning" />
      default:
        return <Info className="issue-icon info" />
    }
  }

  // Get Monaco language key
  const getMonacoLanguage = (lang) => {
    return lang === 'cpp' ? 'cpp' : lang
  }

  return (
    <div className="results-panel">
      <div className="results-header-tabs">
        <button 
          onClick={() => setActiveTab('summary')}
          className={`tab-btn ${activeTab === 'summary' ? 'active' : ''}`}
        >
          Summary
        </button>
        <button 
          onClick={() => setActiveTab('bugs')}
          className={`tab-btn ${activeTab === 'bugs' ? 'active' : ''}`}
        >
          Issues ({reviewData.bugs?.length || 0})
        </button>
        <button 
          onClick={() => setActiveTab('optimizations')}
          className={`tab-btn ${activeTab === 'optimizations' ? 'active' : ''}`}
        >
          Optimizations
        </button>
        <button 
          onClick={() => setActiveTab('code')}
          className={`tab-btn ${activeTab === 'code' ? 'active' : ''}`}
        >
          Optimized Code
        </button>
      </div>

      <div className="results-content">
        
        {/* TAB: SUMMARY */}
        {activeTab === 'summary' && (
          <div className="section-box" style={{ animation: 'fadeIn 0.2s ease' }}>
            <div className="section-box">
              <h3>Code Explanation</h3>
              <p className="explanation-paragraph">
                {reviewData.explanation}
              </p>
            </div>

            <div className="section-box">
              <h3>Complexity Analysis</h3>
              <div className="complexity-grid">
                <ComplexityCard 
                  type="time" 
                  value={reviewData.complexity?.time || 'Unknown'} 
                  explanation={reviewData.complexity?.explanation}
                />
                <ComplexityCard 
                  type="space" 
                  value={reviewData.complexity?.space || 'Unknown'} 
                  explanation={reviewData.complexity?.explanation}
                />
              </div>
            </div>

            {/* Deterministic analysis comparison */}
            <div className="section-box">
              <h3>Deterministic Static Diagnostics</h3>
              <div className="explanation-paragraph" style={{ display: 'flex', flexDirection: 'column', gap: 14, backgroundColor: 'var(--bg-tertiary)' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: 8 }}>
                  <div style={{ fontSize: '0.85rem' }}>
                    <span style={{ color: 'var(--text-secondary)' }}>Static AST Complexity: </span>
                    <strong style={{ fontFamily: 'var(--font-mono)', color: 'var(--accent-indigo)' }}>
                      {reviewData.static_analysis?.complexity?.time || 'O(1)'} Time
                    </strong>
                  </div>
                  <div style={{ fontSize: '0.85rem' }}>
                    <span style={{ color: 'var(--text-secondary)' }}>Static AST Stack Space: </span>
                    <strong style={{ fontFamily: 'var(--font-mono)', color: 'var(--accent-purple)' }}>
                      {reviewData.static_analysis?.complexity?.space || 'O(1)'} Space
                    </strong>
                  </div>
                </div>

                <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', borderLeft: '2px solid var(--border-color)', paddingLeft: 10 }}>
                  {reviewData.static_analysis?.complexity?.explanation}
                </p>

                <div className="metrics-pill-container">
                  <div className="metric-pill">
                    Total Lines: <span>{reviewData.static_analysis?.metrics?.total_lines || 0}</span>
                  </div>
                  <div className="metric-pill">
                    Logical Lines: <span>{reviewData.static_analysis?.metrics?.logical_lines || 0}</span>
                  </div>
                  <div className="metric-pill">
                    Characters: <span>{reviewData.static_analysis?.metrics?.character_count || 0}</span>
                  </div>
                  <div className="metric-pill">
                    Est. Tokens: <span>{reviewData.static_analysis?.metrics?.estimated_tokens || 0}</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Intelligent Assistant Warning */}
            <div className="llm-disclaimer">
              <CheckCircle2 className="disclaimer-icon" />
              <p className="disclaimer-text">
                <strong>Intelligent Assistant:</strong> Review outcomes are generated using automated static analyses and generative AI heuristics. Please check critical suggestions before production deployment.
              </p>
            </div>
          </div>
        )}

        {/* TAB: BUGS / SECURITY ISSUES */}
        {activeTab === 'bugs' && (
          <div className="section-box" style={{ animation: 'fadeIn 0.2s ease' }}>
            <h3>Identified Code Vulnerabilities & Code Smells</h3>
            
            {reviewData.bugs && reviewData.bugs.length > 0 ? (
              <div className="issues-deck">
                {reviewData.bugs.map((bug, index) => (
                  <div key={index} className={`issue-card ${bug.severity.toLowerCase()}`}>
                    <div className="issue-icon-wrapper">
                      {getSeverityIcon(bug.severity)}
                    </div>
                    
                    <div className="issue-body">
                      <div className="issue-meta">
                        <span className="issue-line-tag">
                          {bug.line > 0 ? `Line ${bug.line}` : 'General'}
                        </span>
                        <span className="issue-cat-tag">
                          {bug.category}
                        </span>
                        <span className="issue-cat-tag" style={{ 
                          color: bug.severity === 'critical' ? 'var(--severity-critical)' : 
                                 bug.severity === 'warning' ? 'var(--severity-warning)' : 'var(--accent-blue)',
                          backgroundColor: 'rgba(255, 255, 255, 0.02)'
                        }}>
                          {bug.severity}
                        </span>
                      </div>

                      <p className="issue-desc">{bug.description}</p>

                      {bug.suggestion && (
                        <div className="issue-sugg-box">
                          <div className="issue-sugg-label">Actionable Resolution:</div>
                          {bug.suggestion}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="empty-state" style={{ backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-lg)', padding: '60px 20px' }}>
                <ShieldCheck size={48} style={{ color: '#10b981', marginBottom: 16 }} />
                <h4 style={{ color: 'var(--text-primary)', marginBottom: 6 }}>Clean Bill of Health!</h4>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                  No static defects or critical safety bugs were discovered in this code block.
                </p>
              </div>
            )}
          </div>
        )}

        {/* TAB: OPTIMIZATIONS */}
        {activeTab === 'optimizations' && (
          <div className="section-box" style={{ animation: 'fadeIn 0.2s ease', gap: 20 }}>
            
            <div className="section-box">
              <h3>Computational Optimizations</h3>
              {reviewData.optimizations && reviewData.optimizations.length > 0 ? (
                <ul className="bullet-list">
                  {reviewData.optimizations.map((opt, i) => (
                    <li key={i} className="bullet-item">{opt}</li>
                  ))}
                </ul>
              ) : (
                <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', paddingLeft: 12 }}>
                  No high-priority performance optimizations suggested.
                </p>
              )}
            </div>

            <div className="section-box">
              <h3>Readability & Idiomatic Improvements</h3>
              {reviewData.improvements && reviewData.improvements.length > 0 ? (
                <ul className="bullet-list">
                  {reviewData.improvements.map((imp, i) => (
                    <li key={i} className="bullet-item">{imp}</li>
                  ))}
                </ul>
              ) : (
                <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', paddingLeft: 12 }}>
                  No styling improvements suggested.
                </p>
              )}
            </div>
          </div>
        )}

        {/* TAB: OPTIMIZED CODE */}
        {activeTab === 'code' && (
          <div className="section-box" style={{ animation: 'fadeIn 0.2s ease' }}>
            <div className="code-compare-container">
              <div className="code-box-header">
                <span className="code-box-title">Refactored Reference Code</span>
                <button 
                  onClick={handleCopyCode}
                  className="btn-secondary"
                >
                  {copied ? (
                    <>
                      <ClipboardCheck size={14} style={{ color: '#10b981' }} />
                      <span style={{ color: '#10b981' }}>Copied!</span>
                    </>
                  ) : (
                    <>
                      <Clipboard size={14} />
                      <span>Copy Code</span>
                    </>
                  )}
                </button>
              </div>

              <div className="code-block-wrapper">
                <Editor
                  height="100%"
                  language={getMonacoLanguage(language)}
                  theme="vs-dark"
                  value={reviewData.optimized_code}
                  options={{
                    readOnly: true,
                    minimap: { enabled: false },
                    fontSize: 13,
                    fontFamily: "var(--font-mono)",
                    automaticLayout: true,
                    lineHeight: 20,
                    scrollbar: {
                      verticalScrollbarSize: 8,
                      horizontalScrollbarSize: 8
                    },
                    padding: { top: 12 }
                  }}
                />
              </div>
            </div>
          </div>
        )}

      </div>
    </div>
  )
}

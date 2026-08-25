import React from 'react'
import { Code2, Activity, ShieldAlert } from 'lucide-react'

export default function Header({ systemStatus }) {
  const isMock = systemStatus?.mock_mode ?? true
  const isHealthy = systemStatus?.status === 'healthy'

  return (
    <header className="app-header">
      <div className="header-brand">
        <Code2 className="header-logo" size={24} />
        <h1 className="header-title">AI Code Reviewer</h1>
      </div>
      
      <div className="header-meta">
        {isHealthy ? (
          <div className={`status-badge ${isMock ? 'mock' : ''}`}>
            <span className="status-indicator"></span>
            <span>
              {isMock ? 'Mock Offline Mode' : 'Live Gemini Active'}
            </span>
          </div>
        ) : (
          <div className="status-badge" style={{ color: '#ef4444', borderColor: 'rgba(239, 68, 68, 0.2)', background: 'rgba(239, 68, 68, 0.05)' }}>
            <span className="status-indicator" style={{ backgroundColor: '#ef4444', boxShadow: '0 0 8px #ef4444' }}></span>
            <span>API Offline</span>
          </div>
        )}
      </div>
    </header>
  )
}

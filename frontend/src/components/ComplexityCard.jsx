import React from 'react'
import { Clock, HardDrive } from 'lucide-react'

export default function ComplexityCard({ type, value, explanation }) {
  const isTime = type === 'time'
  
  return (
    <div className="complexity-card">
      <div className="card-header">
        <span className="card-title">{isTime ? 'Time Complexity' : 'Space Complexity'}</span>
        {isTime ? (
          <Clock size={16} style={{ color: 'var(--accent-indigo)' }} />
        ) : (
          <HardDrive size={16} style={{ color: 'var(--accent-purple)' }} />
        )}
      </div>
      <div className={`card-value ${isTime ? '' : 'space'}`}>
        {value}
      </div>
      <p className="card-expl">
        {explanation || 'Calculated dynamically based on code structure.'}
      </p>
    </div>
  )
}

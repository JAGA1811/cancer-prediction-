import React from 'react';

export default function Sidebar({ currentTab, onTabChange, currentUser, onLogout }) {
  return (
    <div className="sidebar">
      <div className="sidebar-header">
        <h2>🧬 GenomeAI</h2>
        <p>Cancer Analysis Platform</p>
      </div>
      
      <nav className="sidebar-nav">
        <button
          className={`nav-item ${currentTab === 'dashboard' ? 'active' : ''}`}
          onClick={() => onTabChange('dashboard')}
        >
          📊 Dashboard
        </button>
        
        <button
          className={`nav-item ${currentTab === 'cohort' ? 'active' : ''}`}
          onClick={() => onTabChange('cohort')}
        >
          👥 Cohort Analysis
        </button>
        
        <button
          className={`nav-item ${currentTab === 'patient' ? 'active' : ''}`}
          onClick={() => onTabChange('patient')}
        >
          👤 Single Patient
        </button>
        
        {currentUser?.role === 'admin' && (
          <button
            className={`nav-item ${currentTab === 'admin' ? 'active' : ''}`}
            onClick={() => onTabChange('admin')}
          >
            ⚙️ Administration
          </button>
        )}
      </nav>
      
      <div className="sidebar-footer">
        <div className="user-info">
          <p className="user-name">{currentUser?.name}</p>
          <p className="user-role">{currentUser?.role}</p>
        </div>
        
        <button className="btn btn-secondary btn-full" onClick={onLogout}>
          Logout
        </button>
      </div>
    </div>
  );
}



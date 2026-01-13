import React, { useState } from 'react';

const LoginPage = ({ onLogin }) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('researcher');

  const handleLogin = (e) => {
    e.preventDefault();
    if (username && password) {
      onLogin({ username, role });
    }
  };

  return (
    <div style={{ 
      padding: '50px', 
      maxWidth: '400px', 
      margin: '0 auto', 
      textAlign: 'center' 
    }}>
      <h1 style={{ color: '#667eea', marginBottom: '20px' }}>🧬 Cancer Genomics</h1>
      <p style={{ marginBottom: '30px', color: '#666' }}>
        Multi-Omic Driver Mutation Prediction
      </p>
      <form onSubmit={handleLogin}>
        <div style={{ marginBottom: '20px' }}>
          <input
            type="text"
            placeholder="Username (demo)"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            style={{ 
              width: '100%', 
              padding: '12px', 
              border: '1px solid #ddd', 
              borderRadius: '6px',
              fontSize: '16px'
            }}
          />
        </div>
        <div style={{ marginBottom: '20px' }}>
          <input
            type="password"
            placeholder="Password (demo123)"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            style={{ 
              width: '100%', 
              padding: '12px', 
              border: '1px solid #ddd', 
              borderRadius: '6px',
              fontSize: '16px'
            }}
          />
        </div>
        <div style={{ marginBottom: '20px' }}>
          <select 
            value={role} 
            onChange={(e) => setRole(e.target.value)}
            style={{ 
              width: '100%', 
              padding: '12px', 
              border: '1px solid #ddd', 
              borderRadius: '6px',
              fontSize: '16px'
            }}
          >
            <option value="researcher">🔬 Researcher</option>
            <option value="clinician">👨‍⚕️ Clinician</option>
            <option value="admin">⚙️ Admin</option>
          </select>
        </div>
        <button 
          type="submit" 
          style={{ 
            width: '100%', 
            padding: '14px', 
            background: '#667eea', 
            color: 'white', 
            border: 'none', 
            borderRadius: '6px',
            fontSize: '16px',
            fontWeight: '600',
            cursor: 'pointer'
          }}
        >
          Login
        </button>
        <div style={{ marginTop: '20px', fontSize: '12px', color: '#888' }}>
          Demo: demo / demo123
        </div>
      </form>
    </div>
  );
};

export default LoginPage;

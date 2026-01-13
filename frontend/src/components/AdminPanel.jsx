import React from 'react';
export function AdminPanel({ statistics, models, ablationStudies, onRefresh }) {
  return (
    <div className="admin-panel">
      <h2>Administration Dashboard</h2>
      
      <button onClick={onRefresh} className="btn btn-secondary">
        Refresh Data
      </button>
      
      {/* System Statistics */}
      <div className="card">
        <h3>System Statistics</h3>
        <div className="stats-table-grid">
          <div className="stat">
            <span>Total Patients:</span>
            <strong>{statistics?.total_patients || 0}</strong>
          </div>
          <div className="stat">
            <span>Total Mutations:</span>
            <strong>{statistics?.total_mutations || 0}</strong>
          </div>
          <div className="stat">
            <span>Models Trained:</span>
            <strong>{models.length}</strong>
          </div>
          <div className="stat">
            <span>Ablation Studies:</span>
            <strong>{ablationStudies.length}</strong>
          </div>
        </div>
      </div>
      
      {/* Model Details */}
      <div className="card">
        <h3>Trained Models</h3>
        {models.length > 0 ? (
          <div className="overflow-auto">
            <table className="admin-table">
              <thead>
                <tr>
                  <th>Model Name</th>
                  <th>Type</th>
                  <th>AUC</th>
                  <th>F1</th>
                  <th>Train Samples</th>
                  <th>Test Samples</th>
                </tr>
              </thead>
              <tbody>
                {models.map(model => (
                  <tr key={model.id}>
                    <td>{model.model_name}</td>
                    <td>{model.model_type}</td>
                    <td>{(model.auc_score * 100).toFixed(2)}%</td>
                    <td>{(model.f1_score * 100).toFixed(2)}%</td>
                    <td>{model.training_samples}</td>
                    <td>{model.test_samples}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p>No models trained yet.</p>
        )}
      </div>
    </div>
  );
}

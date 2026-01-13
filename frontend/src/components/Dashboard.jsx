import React from 'react';

export default function Dashboard({ statistics, ablationStudies, models, selectedCancer }) {
  if (!statistics) return <div className="loading">Loading dashboard...</div>;
  
  const cancerAblation = ablationStudies.find(a => a.cancer_name === selectedCancer);
  const cancerModels = models.filter(m => m.cancer_id);
  
  return (
    <div className="dashboard">
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total Patients</h3>
          <p className="stat-value">{statistics.total_patients}</p>
        </div>
        
        <div className="stat-card">
          <h3>Total Mutations</h3>
          <p className="stat-value">{statistics.total_mutations}</p>
        </div>
        
        <div className="stat-card">
          <h3>Models Trained</h3>
          <p className="stat-value">{statistics.total_models}</p>
        </div>
        
        <div className="stat-card">
          <h3>Predictions Made</h3>
          <p className="stat-value">{statistics.total_predictions}</p>
        </div>
      </div>
      
      {/* Model Performance */}
      <div className="card">
        <h2>Model Performance</h2>
        <div className="metrics-grid">
          <div className="metric">
            <span>Average AUC:</span>
            <strong>{(statistics.average_auc * 100).toFixed(2)}%</strong>
          </div>
          <div className="metric">
            <span>Average F1:</span>
            <strong>{(statistics.average_f1 * 100).toFixed(2)}%</strong>
          </div>
        </div>
      </div>
      
      {/* Ablation Study Results */}
      {cancerAblation && (
        <div className="card">
          <h2>Ablation Study: {selectedCancer}</h2>
          <div className="ablation-results">
            <div className="result-item">
              <span>DNA-Only Model AUC:</span>
              <strong>{(cancerAblation.dna_only_auc * 100).toFixed(2)}%</strong>
            </div>
            <div className="result-item">
              <span>Multi-Omic Model AUC:</span>
              <strong>{(cancerAblation.multi_omic_auc * 100).toFixed(2)}%</strong>
            </div>
            <div className="result-item improvement">
              <span>RNA Contribution (Improvement):</span>
              <strong>+{(cancerAblation.improvement * 100).toFixed(2)}%</strong>
            </div>
          </div>
          <p className="explanation">
            The multi-omic model (combining DNA + RNA) outperforms DNA-only analysis by{' '}
            {(cancerAblation.improvement * 100).toFixed(2)}%, demonstrating the importance of integrating gene expression data.
          </p>
        </div>
      )}
      
      {/* Available Models */}
      <div className="card">
        <h2>Available Models for {selectedCancer}</h2>
        {cancerModels.length > 0 ? (
          <table className="models-table">
            <thead>
              <tr>
                <th>Model Type</th>
                <th>AUC</th>
                <th>F1 Score</th>
                <th>Precision</th>
                <th>Recall</th>
                <th>Samples</th>
              </tr>
            </thead>
            <tbody>
              {cancerModels.map(model => (
                <tr key={model.id}>
                  <td>{model.model_type}</td>
                  <td>{(model.auc_score * 100).toFixed(2)}%</td>
                  <td>{(model.f1_score * 100).toFixed(2)}%</td>
                  <td>{(model.precision * 100).toFixed(2)}%</td>
                  <td>{(model.recall * 100).toFixed(2)}%</td>
                  <td>{model.training_samples + model.test_samples}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p>No trained models for this cancer type yet.</p>
        )}
      </div>
    </div>
  );
}
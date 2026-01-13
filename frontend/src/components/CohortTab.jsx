import React from 'react';
export function CohortAnalysis({ patients, predictions, selectedCancer, onMakePrediction }) {
  const [selectedPatient, setSelectedPatient] = React.useState(null);
  
  return (
    <div className="cohort-analysis">
      <h2>Cohort Analysis - {selectedCancer}</h2>
      
      {/* Patients List */}
      <div className="card">
        <h3>Patients in Cohort ({patients.length})</h3>
        {patients.length > 0 ? (
          <div className="patients-list">
            {patients.map(patient => (
              <div
                key={patient.id}
                className={`patient-item ${selectedPatient?.id === patient.id ? 'selected' : ''}`}
                onClick={() => setSelectedPatient(patient)}
              >
                <strong>{patient.patient_id}</strong>
                <span className="badge">{patient.stage || 'Unknown Stage'}</span>
              </div>
            ))}
          </div>
        ) : (
          <p>No patients in this cohort yet.</p>
        )}
      </div>
      
      {/* Selected Patient Details */}
      {selectedPatient && (
        <div className="card">
          <h3>Patient: {selectedPatient.patient_id}</h3>
          <div className="patient-details">
            <p><strong>Age:</strong> {selectedPatient.age || 'N/A'}</p>
            <p><strong>Gender:</strong> {selectedPatient.gender || 'N/A'}</p>
            <p><strong>Stage:</strong> {selectedPatient.stage || 'N/A'}</p>
            <p><strong>Status:</strong> {selectedPatient.status}</p>
          </div>
          
          {/* Patient Predictions */}
          <h4>Predictions</h4>
          {predictions.length > 0 ? (
            <table className="predictions-table">
              <thead>
                <tr>
                  <th>Gene</th>
                  <th>Prediction</th>
                  <th>Confidence</th>
                  <th>Date</th>
                </tr>
              </thead>
              <tbody>
                {predictions.map((pred, idx) => (
                  <tr key={idx}>
                    <td>N/A</td>
                    <td>{pred.is_driver ? 'Driver' : 'Passenger'}</td>
                    <td>{(pred.confidence * 100).toFixed(2)}%</td>
                    <td>{new Date(pred.created_at).toLocaleDateString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p>No predictions yet for this patient.</p>
          )}
        </div>
      )}
    </div>
  );
}
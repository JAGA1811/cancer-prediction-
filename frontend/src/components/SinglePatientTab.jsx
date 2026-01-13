import React from 'react';
export function SinglePatientAnalysis({ onCreatePatient, onMakePrediction, selectedCancer, cancerTypes }) {
  const [formData, setFormData] = React.useState({
    patient_id: '',
    age: '',
    gender: '',
    stage: '',
    mut: 0,
    rna: 0,
    cosmic: 0
  });
  const [prediction, setPrediction] = React.useState(null);
  
  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: ['mut', 'rna', 'cosmic'].includes(name) ? parseFloat(value) || 0 : value
    }));
  };
  
  const handleCreateAndPredict = async (e) => {
    e.preventDefault();
    
    // Create patient
    const patientData = {
      patient_id: formData.patient_id,
      cancer_type: selectedCancer,
      age: formData.age ? parseInt(formData.age) : null,
      gender: formData.gender || null,
      stage: formData.stage || null
    };
    
    await onCreatePatient(patientData);
    
    // Make prediction
    const predictionData = {
      patient_id: formData.patient_id,
      cancer_type: selectedCancer,
      mut: formData.mut,
      rna: formData.rna,
      cosmic: formData.cosmic
    };
    
    const result = await onMakePrediction(predictionData);
    setPrediction(result);
    
    // Reset form
    setFormData({
      patient_id: '',
      age: '',
      gender: '',
      stage: '',
      mut: 0,
      rna: 0,
      cosmic: 0
    });
  };
  
  return (
    <div className="single-patient">
      <h2>Single Patient Analysis</h2>
      
      <div className="form-container">
        <form onSubmit={handleCreateAndPredict} className="patient-form">
          <div className="form-section">
            <h3>Patient Information</h3>
            <div className="form-group">
              <label>Patient ID</label>
              <input
                type="text"
                name="patient_id"
                value={formData.patient_id}
                onChange={handleInputChange}
                placeholder="e.g., TCGA-BR-001"
                required
              />
            </div>
            
            <div className="form-row">
              <div className="form-group">
                <label>Age</label>
                <input
                  type="number"
                  name="age"
                  value={formData.age}
                  onChange={handleInputChange}
                  placeholder="Age"
                />
              </div>
              
              <div className="form-group">
                <label>Gender</label>
                <select name="gender" value={formData.gender} onChange={handleInputChange}>
                  <option value="">Select</option>
                  <option value="M">Male</option>
                  <option value="F">Female</option>
                </select>
              </div>
              
              <div className="form-group">
                <label>Stage</label>
                <select name="stage" value={formData.stage} onChange={handleInputChange}>
                  <option value="">Select</option>
                  <option value="I">Stage I</option>
                  <option value="II">Stage II</option>
                  <option value="III">Stage III</option>
                  <option value="IV">Stage IV</option>
                </select>
              </div>
            </div>
          </div>
          
          <div className="form-section">
            <h3>Genomic Features</h3>
            <div className="form-row">
              <div className="form-group">
                <label>Mutation (Mut)</label>
                <input
                  type="number"
                  name="mut"
                  min="0"
                  max="1"
                  step="0.1"
                  value={formData.mut}
                  onChange={handleInputChange}
                />
              </div>
              
              <div className="form-group">
                <label>RNA Expression</label>
                <input
                  type="number"
                  name="rna"
                  step="0.01"
                  value={formData.rna}
                  onChange={handleInputChange}
                />
              </div>
              
              <div className="form-group">
                <label>COSMIC</label>
                <input
                  type="number"
                  name="cosmic"
                  min="0"
                  max="1"
                  step="0.1"
                  value={formData.cosmic}
                  onChange={handleInputChange}
                />
              </div>
            </div>
          </div>
          
          <button type="submit" className="btn btn-primary">
            Create Patient & Predict
          </button>
        </form>
      </div>
      
      {prediction && (
        <div className="card prediction-result">
          <h3>Prediction Result</h3>
          <div className="result-content">
            <div className={`prediction ${prediction.is_driver ? 'driver' : 'passenger'}`}>
              <span className="label">Classification:</span>
              <strong>{prediction.is_driver ? '🔴 DRIVER MUTATION' : '🟢 PASSENGER MUTATION'}</strong>
            </div>
            <div className="metric">
              <span>Confidence:</span>
              <strong>{(prediction.confidence * 100).toFixed(2)}%</strong>
            </div>
            <div className="metric">
              <span>Probability:</span>
              <strong>{(prediction.probability * 100).toFixed(2)}%</strong>
            </div>
          </div>
          <p className="explanation">
            {prediction.is_driver
              ? 'This mutation is predicted to be a driver mutation, indicating it likely contributes to cancer development.'
              : 'This mutation is predicted to be a passenger mutation, indicating it likely does not contribute to cancer development.'}
          </p>
        </div>
      )}
    </div>
  );
}
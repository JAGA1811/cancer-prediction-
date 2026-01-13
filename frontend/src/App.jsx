

import React, { useState, useEffect } from 'react';
import axios from 'axios';
import LoginPage from './components/LoginPage';
import Sidebar from './components/Sidebar';
import Dashboard from './components/Dashboard';
import {CohortAnalysis }from './components/CohortTab';
import {SinglePatientAnalysis} from './components/SinglePatientTab';
import {AdminPanel} from './components/AdminPanel';
import './App.css';

const API_BASE_URL = 'http://localhost:8000/api';

function App() {
  // ==================== State Management ====================
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [currentUser, setCurrentUser] = useState(null);
  const [currentTab, setCurrentTab] = useState('dashboard');
  const [loading, setLoading] = useState(false);
  
  // Data states
  const [cancerTypes, setCancerTypes] = useState([]);
  const [patients, setPatients] = useState([]);
  const [models, setModels] = useState([]);
  const [predictions, setPredictions] = useState([]);
  const [statistics, setStatistics] = useState(null);
  const [ablationStudies, setAblationStudies] = useState([]);
  const [selectedCancer, setSelectedCancer] = useState(null);
  
  // ==================== API Calls ====================
  
  const fetchCancerTypes = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/cancer-types`);
      setCancerTypes(response.data);
      if (response.data.length > 0) {
        setSelectedCancer(response.data[0].name);
      }
    } catch (error) {
      console.error('Error fetching cancer types:', error);
    }
  };
  
  const fetchPatients = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/patients`, {
        params: { cancer_type: selectedCancer }
      });
      setPatients(response.data);
    } catch (error) {
      console.error('Error fetching patients:', error);
    }
  };
  
  const fetchModels = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/models`, {
        params: { cancer_type: selectedCancer }
      });
      setModels(response.data);
    } catch (error) {
      console.error('Error fetching models:', error);
    }
  };
  
  const fetchStatistics = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/stats`);
      setStatistics(response.data);
    } catch (error) {
      console.error('Error fetching statistics:', error);
    }
  };
  
  const fetchAblationStudies = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/ablation-studies`);
      setAblationStudies(response.data);
    } catch (error) {
      console.error('Error fetching ablation studies:', error);
    }
  };
  
  const trainModels = async () => {
    try {
      setLoading(true);
      const response = await axios.post(`${API_BASE_URL}/train`);
      console.log('Training job started:', response.data);
      alert('Model training started! Check job status for progress.');
      // Refresh models and ablation studies
      setTimeout(() => {
        fetchModels();
        fetchAblationStudies();
      }, 2000);
    } catch (error) {
      console.error('Error training models:', error);
      alert('Error training models: ' + error.message);
    } finally {
      setLoading(false);
    }
  };
  
  const makePrediction = async (patientData) => {
    try {
      setLoading(true);
      const response = await axios.post(`${API_BASE_URL}/predictions`, patientData);
      setPredictions([...predictions, response.data]);
      return response.data;
    } catch (error) {
      console.error('Error making prediction:', error);
      alert('Error making prediction: ' + error.message);
    } finally {
      setLoading(false);
    }
  };
  
  const createPatient = async (patientData) => {
    try {
      const response = await axios.post(`${API_BASE_URL}/patients`, patientData);
      setPatients([...patients, response.data]);
      return response.data;
    } catch (error) {
      console.error('Error creating patient:', error);
      alert('Error creating patient: ' + error.message);
    }
  };
  
  // ==================== Effects ====================
  
  useEffect(() => {
    if (isAuthenticated) {
      fetchCancerTypes();
      fetchStatistics();
    }
  }, [isAuthenticated]);
  
  useEffect(() => {
    if (selectedCancer && isAuthenticated) {
      fetchPatients();
      fetchModels();
      fetchAblationStudies();
    }
  }, [selectedCancer, isAuthenticated]);
  
  // ==================== Render ====================
  
  if (!isAuthenticated) {
    return (
      <LoginPage
        onLogin={(user) => {
          setCurrentUser(user);
          setIsAuthenticated(true);
        }}
      />
    );
  }
  
  return (
    <div className="app-container">
      <Sidebar
        currentTab={currentTab}
        onTabChange={setCurrentTab}
        currentUser={currentUser}
        onLogout={() => {
          setIsAuthenticated(false);
          setCurrentUser(null);
          setCurrentTab('dashboard');
        }}
      />
      
      <div className="main-content">
        {/* Header */}
        <div className="app-header">
          <h1>Cancer Genomics Analysis Platform</h1>
          <div className="header-actions">
            <select
              value={selectedCancer || ''}
              onChange={(e) => setSelectedCancer(e.target.value)}
              className="cancer-selector"
            >
              <option value="">Select Cancer Type</option>
              {cancerTypes.map(ct => (
                <option key={ct.id} value={ct.name}>{ct.name}</option>
              ))}
            </select>
            
            {currentUser?.role === 'admin' && (
              <button
                onClick={trainModels}
                disabled={loading}
                className="btn btn-primary"
              >
                {loading ? 'Training...' : 'Train Models'}
              </button>
            )}
          </div>
        </div>
        
        {/* Content Area */}
        <div className="tab-content">
          {currentTab === 'dashboard' && (
            <Dashboard
              statistics={statistics}
              ablationStudies={ablationStudies}
              models={models}
              selectedCancer={selectedCancer}
            />
          )}
          
          {currentTab === 'cohort' && (
            <CohortAnalysis
              patients={patients}
              predictions={predictions}
              selectedCancer={selectedCancer}
              onMakePrediction={makePrediction}
            />
          )}
          
          {currentTab === 'patient' && (
            <SinglePatientAnalysis
              onCreatePatient={createPatient}
              onMakePrediction={makePrediction}
              selectedCancer={selectedCancer}
              cancerTypes={cancerTypes}
            />
          )}
          
          {currentTab === 'admin' && currentUser?.role === 'admin' && (
            <AdminPanel
              statistics={statistics}
              models={models}
              ablationStudies={ablationStudies}
              onRefresh={() => {
                fetchStatistics();
                fetchModels();
                fetchAblationStudies();
              }}
            />
          )}
        </div>
      </div>
    </div>
  );
}

export default App;

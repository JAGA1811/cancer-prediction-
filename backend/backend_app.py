import logging
import uuid
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import asyncio

from backend_config import settings
from backend_models import (
    init_db, get_db, SessionLocal,
    CancerType, Patient, Mutation, MLModel, Prediction, AblationStudy, AnalysisJob
)
from ml_pipeline import GenomicsMLPipeline

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize database
init_db()

# Create FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    debug=settings.DEBUG
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ML pipeline
ml_pipeline = GenomicsMLPipeline()


# ==================== Pydantic Models ====================

class CancerTypeResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    total_patients: int
    total_mutations: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class PatientResponse(BaseModel):
    id: int
    patient_id: str
    cancer_id: int
    age: Optional[int]
    gender: Optional[str]
    stage: Optional[str]
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class MutationResponse(BaseModel):
    id: int
    patient_id: int
    cancer_id: int
    gene: str
    variant_classification: str
    is_driver: bool
    is_cosmic: bool
    expression_level: Optional[float]
    created_at: datetime
    
    class Config:
        from_attributes = True


class PredictionRequest(BaseModel):
    patient_id: Optional[str]
    cancer_type: str
    mut: float
    rna: float
    cosmic: float


class PredictionResponse(BaseModel):
    prediction: int
    probability: float
    is_driver: bool
    confidence: float


class MLModelResponse(BaseModel):
    id: int
    cancer_id: int
    model_name: str
    model_type: str
    accuracy: float
    auc_score: float
    f1_score: float
    precision: float
    recall: float
    training_samples: int
    test_samples: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class AblationStudyResponse(BaseModel):
    id: int
    cancer_id: int
    cancer_name: str
    dna_only_auc: float
    multi_omic_auc: float
    improvement: float
    created_at: datetime
    
    class Config:
        from_attributes = True


class AnalysisJobResponse(BaseModel):
    job_id: str
    cancer_type: str
    job_type: str
    status: str
    progress: float
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== Health & Info ====================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "Cancer Genomics Analysis API"}


@app.get("/info")
async def info():
    """API information"""
    return {
        "name": "Cancer Genomics Analysis API",
        "version": settings.API_VERSION,
        "description": "Multi-omic cancer driver mutation prediction"
    }


# ==================== Cancer Types ====================

@app.get("/api/cancer-types", response_model=List[CancerTypeResponse])
async def get_cancer_types(db=Depends(get_db)):
    """Get all cancer types"""
    try:
        cancer_types = db.query(CancerType).all()
        return cancer_types
    except Exception as e:
        logger.error(f"Error getting cancer types: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/cancer-types/{cancer_name}", response_model=CancerTypeResponse)
async def get_cancer_type(cancer_name: str, db=Depends(get_db)):
    """Get specific cancer type"""
    try:
        cancer_type = db.query(CancerType).filter(
            CancerType.name == cancer_name
        ).first()
        if not cancer_type:
            raise HTTPException(status_code=404, detail="Cancer type not found")
        return cancer_type
    except Exception as e:
        logger.error(f"Error getting cancer type: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/cancer-types")
async def create_cancer_type(name: str, description: Optional[str] = None, db=Depends(get_db)):
    """Create new cancer type"""
    try:
        # Check if exists
        existing = db.query(CancerType).filter(CancerType.name == name).first()
        if existing:
            return existing
        
        cancer_type = CancerType(
            name=name,
            description=description
        )
        db.add(cancer_type)
        db.commit()
        db.refresh(cancer_type)
        return cancer_type
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating cancer type: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Patients ====================

@app.get("/api/patients", response_model=List[PatientResponse])
async def get_patients(cancer_type: Optional[str] = None, db=Depends(get_db)):
    """Get all patients or filter by cancer type"""
    try:
        query = db.query(Patient)
        if cancer_type:
            cancer = db.query(CancerType).filter(CancerType.name == cancer_type).first()
            if cancer:
                query = query.filter(Patient.cancer_id == cancer.id)
        return query.all()
    except Exception as e:
        logger.error(f"Error getting patients: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/patients")
async def create_patient(
    patient_id: str,
    cancer_type: str,
    age: Optional[int] = None,
    gender: Optional[str] = None,
    stage: Optional[str] = None,
    db=Depends(get_db)
):
    """Create new patient"""
    try:
        # Get or create cancer type
        cancer = db.query(CancerType).filter(CancerType.name == cancer_type).first()
        if not cancer:
            cancer = CancerType(name=cancer_type)
            db.add(cancer)
            db.commit()
            db.refresh(cancer)
        
        patient = Patient(
            patient_id=patient_id,
            cancer_id=cancer.id,
            age=age,
            gender=gender,
            stage=stage
        )
        db.add(patient)
        db.commit()
        db.refresh(patient)
        return patient
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating patient: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Predictions ====================

@app.post("/api/predictions", response_model=PredictionResponse)
async def predict_driver_mutation(
    request: PredictionRequest,
    db=Depends(get_db)
):
    """Predict if mutation is driver"""
    try:
        # Make prediction using ML pipeline
        patient_data = {
            'Mut': request.mut,
            'RNA': request.rna,
            'COSMIC': request.cosmic
        }
        
        result = ml_pipeline.predict_patient(request.cancer_type, patient_data)
        
        if not result:
            raise HTTPException(status_code=400, detail="Could not make prediction")
        
        # Store prediction in database
        if request.patient_id:
            patient = db.query(Patient).filter(
                Patient.patient_id == request.patient_id
            ).first()
            
            cancer = db.query(CancerType).filter(
                CancerType.name == request.cancer_type
            ).first()
            
            model = db.query(MLModel).filter(
                MLModel.cancer_id == cancer.id
            ).first()
            
            if patient and model:
                prediction = Prediction(
                    model_id=model.id,
                    patient_id=patient.id,
                    predicted_label=result['prediction'],
                    predicted_probability=result['probability'],
                    input_features={
                        'Mut': request.mut,
                        'RNA': request.rna,
                        'COSMIC': request.cosmic
                    }
                )
                db.add(prediction)
                db.commit()
        
        return PredictionResponse(**result)
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error making prediction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/predictions/patient/{patient_id}")
async def get_patient_predictions(patient_id: str, db=Depends(get_db)):
    """Get all predictions for a patient"""
    try:
        patient = db.query(Patient).filter(Patient.patient_id == patient_id).first()
        if not patient:
            raise HTTPException(status_code=404, detail="Patient not found")
        
        predictions = db.query(Prediction).filter(
            Prediction.patient_id == patient.id
        ).all()
        
        return [
            {
                "id": p.id,
                "prediction": p.predicted_label,
                "probability": p.predicted_probability,
                "confidence": p.predicted_probability,
                "input_features": p.input_features,
                "created_at": p.created_at
            }
            for p in predictions
        ]
    except Exception as e:
        logger.error(f"Error getting predictions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== ML Models ====================

@app.get("/api/models", response_model=List[MLModelResponse])
async def get_models(cancer_type: Optional[str] = None, db=Depends(get_db)):
    """Get all trained models"""
    try:
        query = db.query(MLModel)
        if cancer_type:
            cancer = db.query(CancerType).filter(CancerType.name == cancer_type).first()
            if cancer:
                query = query.filter(MLModel.cancer_id == cancer.id)
        return query.all()
    except Exception as e:
        logger.error(f"Error getting models: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/models/{cancer_type}")
async def get_cancer_models(cancer_type: str, db=Depends(get_db)):
    """Get models for specific cancer type"""
    try:
        cancer = db.query(CancerType).filter(CancerType.name == cancer_type).first()
        if not cancer:
            raise HTTPException(status_code=404, detail="Cancer type not found")
        
        models = db.query(MLModel).filter(MLModel.cancer_id == cancer.id).all()
        return {
            "cancer_type": cancer_type,
            "models": [
                {
                    "id": m.id,
                    "model_name": m.model_name,
                    "model_type": m.model_type,
                    "accuracy": m.accuracy,
                    "auc_score": m.auc_score,
                    "f1_score": m.f1_score,
                    "precision": m.precision,
                    "recall": m.recall,
                    "training_samples": m.training_samples,
                    "test_samples": m.test_samples,
                    "created_at": m.created_at
                }
                for m in models
            ]
        }
    except Exception as e:
        logger.error(f"Error getting cancer models: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Training ====================

@app.post("/api/train")
async def train_all_models(background_tasks: BackgroundTasks):
    """Train models for all cancer types"""
    try:
        job_id = str(uuid.uuid4())
        
        # Create job record
        db = SessionLocal()
        job = AnalysisJob(
            job_id=job_id,
            cancer_type="all",
            job_type="train",
            status="pending"
        )
        db.add(job)
        db.commit()
        db.close()
        
        # Schedule training
        background_tasks.add_task(run_training_pipeline, job_id)
        
        return AnalysisJobResponse(
            job_id=job_id,
            cancer_type="all",
            job_type="train",
            status="pending",
            progress=0.0,
            created_at=datetime.utcnow()
        )
    
    except Exception as e:
        logger.error(f"Error starting training: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


async def run_training_pipeline(job_id: str):
    """Background task to run training"""
    db = SessionLocal()
    try:
        job = db.query(AnalysisJob).filter(AnalysisJob.job_id == job_id).first()
        job.status = "running"
        job.started_at = datetime.utcnow()
        db.commit()
        
        # Run pipeline
        results = ml_pipeline.run_complete_pipeline()
        
        # Store results in database
        for i, result in enumerate(results):
            cancer = db.query(CancerType).filter(
                CancerType.name == result['cancer_type']
            ).first()
            
            if not cancer:
                cancer = CancerType(name=result['cancer_type'])
                db.add(cancer)
                db.commit()
                db.refresh(cancer)
            
            # Store multi-omic model
            model = MLModel(
                cancer_id=cancer.id,
                model_name=f"{result['cancer_type']}_multi_omic",
                model_type="RandomForest",
                file_path=result['multi_omic']['model_path'],
                accuracy=result['multi_omic']['accuracy'],
                auc_score=result['multi_omic']['auc'],
                f1_score=result['multi_omic']['f1'],
                precision=result['multi_omic']['precision'],
                recall=result['multi_omic']['recall'],
                training_samples=result['training_samples'],
                test_samples=result['test_samples'],
                features=['Mut', 'RNA', 'COSMIC']
            )
            db.add(model)
            
            # Store ablation study results
            ablation = AblationStudy(
                cancer_id=cancer.id,
                cancer_name=result['cancer_type'],
                dna_only_auc=result['dna_only']['auc'],
                multi_omic_auc=result['multi_omic']['auc'],
                improvement=result['improvement']['auc_gain'],
                dna_features=['Mut', 'COSMIC'],
                multi_omic_features=['Mut', 'RNA', 'COSMIC']
            )
            db.add(ablation)
            
            job.progress = (i + 1) / len(results) * 100
            db.commit()
        
        job.status = "completed"
        job.completed_at = datetime.utcnow()
        job.result = {"message": f"Trained models for {len(results)} cancer types"}
        db.commit()
        
        logger.info(f"✅ Training completed for job {job_id}")
    
    except Exception as e:
        logger.error(f"Error in training pipeline: {str(e)}")
        job.status = "failed"
        job.error_message = str(e)
        db.commit()
    
    finally:
        db.close()


@app.get("/api/train/{job_id}")
async def get_training_status(job_id: str, db=Depends(get_db)):
    """Get training job status"""
    try:
        job = db.query(AnalysisJob).filter(AnalysisJob.job_id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        return job
    except Exception as e:
        logger.error(f"Error getting job status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Ablation Studies ====================

@app.get("/api/ablation-studies", response_model=List[AblationStudyResponse])
async def get_ablation_studies(db=Depends(get_db)):
    """Get all ablation study results"""
    try:
        return db.query(AblationStudy).all()
    except Exception as e:
        logger.error(f"Error getting ablation studies: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/ablation-studies/{cancer_type}")
async def get_cancer_ablation(cancer_type: str, db=Depends(get_db)):
    """Get ablation study for specific cancer"""
    try:
        ablation = db.query(AblationStudy).filter(
            AblationStudy.cancer_name == cancer_type
        ).first()
        if not ablation:
            raise HTTPException(status_code=404, detail="Ablation study not found")
        return ablation
    except Exception as e:
        logger.error(f"Error getting ablation study: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Statistics ====================

@app.get("/api/stats")
async def get_statistics(db=Depends(get_db)):
    """Get overall statistics"""
    try:
        total_patients = db.query(Patient).count()
        total_mutations = db.query(Mutation).count()
        total_predictions = db.query(Prediction).count()
        total_models = db.query(MLModel).count()
        cancer_types = db.query(CancerType).count()
        
        # Calculate average metrics
        models = db.query(MLModel).all()
        avg_auc = sum(m.auc_score for m in models) / len(models) if models else 0
        avg_f1 = sum(m.f1_score for m in models) / len(models) if models else 0
        
        return {
            "total_patients": total_patients,
            "total_mutations": total_mutations,
            "total_predictions": total_predictions,
            "total_models": total_models,
            "cancer_types": cancer_types,
            "average_auc": float(avg_auc),
            "average_f1": float(avg_f1)
        }
    except Exception as e:
        logger.error(f"Error getting statistics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

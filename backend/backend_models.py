"""
Database Models for Cancer Genomics Analysis
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, JSON, ForeignKey, create_engine, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from datetime import datetime
from backend_config import settings

Base = declarative_base()


class CancerType(Base):
    """Cancer type information"""
    __tablename__ = "cancer_types"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)  # BRCA, LUNG, COLON, etc.
    description = Column(String, nullable=True)
    total_patients = Column(Integer, default=0)
    total_mutations = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    patients = relationship("Patient", back_populates="cancer_type")
    models = relationship("MLModel", back_populates="cancer_type")
    mutations = relationship("Mutation", back_populates="cancer_type")
    
    class Config:
        from_attributes = True


class Patient(Base):
    """Patient information"""
    __tablename__ = "patients"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String, unique=True, index=True)  # Tumor_Sample_Barcode
    cancer_id = Column(Integer, ForeignKey("cancer_types.id"))
    age = Column(Integer, nullable=True)
    gender = Column(String, nullable=True)
    stage = Column(String, nullable=True)
    status = Column(String, default="active")  # active, deceased, lost_to_followup
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    cancer_type = relationship("CancerType", back_populates="patients")
    mutations = relationship("Mutation", back_populates="patient")
    predictions = relationship("Prediction", back_populates="patient")
    
    class Config:
        from_attributes = True


class Mutation(Base):
    """Genetic mutation data"""
    __tablename__ = "mutations"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    cancer_id = Column(Integer, ForeignKey("cancer_types.id"))
    gene = Column(String, index=True)  # Hugo_Symbol
    variant_classification = Column(String)  # Missense, Nonsense, etc.
    is_driver = Column(Boolean, default=False)
    is_cosmic = Column(Boolean, default=False)
    expression_level = Column(Float, nullable=True)  # RNA expression
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    patient = relationship("Patient", back_populates="mutations")
    cancer_type = relationship("CancerType", back_populates="mutations")
    
    class Config:
        from_attributes = True


class MLModel(Base):
    """Trained ML models"""
    __tablename__ = "ml_models"
    
    id = Column(Integer, primary_key=True, index=True)
    cancer_id = Column(Integer, ForeignKey("cancer_types.id"))
    model_name = Column(String, unique=True, index=True)
    model_type = Column(String)  # RandomForest, GradientBoosting, etc.
    file_path = Column(String)
    accuracy = Column(Float)
    auc_score = Column(Float)
    f1_score = Column(Float)
    precision = Column(Float)
    recall = Column(Float)
    training_samples = Column(Integer)
    test_samples = Column(Integer)
    features = Column(JSON)  # List of feature names
    class_weights = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    cancer_type = relationship("CancerType", back_populates="models")
    predictions = relationship("Prediction", back_populates="model")
    
    class Config:
        from_attributes = True


class Prediction(Base):
    """Predictions made by models"""
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("ml_models.id"))
    patient_id = Column(Integer, ForeignKey("patients.id"))
    predicted_label = Column(Integer)  # 0 or 1 (Non-Driver or Driver)
    predicted_probability = Column(Float)  # Confidence score
    actual_label = Column(Integer, nullable=True)
    is_correct = Column(Boolean, nullable=True)
    input_features = Column(JSON)  # Features used for prediction
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    model = relationship("MLModel", back_populates="predictions")
    patient = relationship("Patient", back_populates="predictions")
    
    class Config:
        from_attributes = True


class AblationStudy(Base):
    """Results from ablation studies"""
    __tablename__ = "ablation_studies"
    
    id = Column(Integer, primary_key=True, index=True)
    cancer_id = Column(Integer, ForeignKey("cancer_types.id"), index=True)
    cancer_name = Column(String)
    dna_only_auc = Column(Float)
    multi_omic_auc = Column(Float)
    improvement = Column(Float)
    dna_features = Column(JSON)
    multi_omic_features = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    class Config:
        from_attributes = True


class AnalysisJob(Base):
    """Track analysis jobs"""
    __tablename__ = "analysis_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String, unique=True, index=True)
    cancer_type = Column(String)
    job_type = Column(String)  # train, predict, ablation
    status = Column(String)  # pending, running, completed, failed
    progress = Column(Float, default=0.0)
    result = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    class Config:
        from_attributes = True


# Database initialization
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Dependency for database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

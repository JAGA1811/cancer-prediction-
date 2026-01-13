"""
Machine Learning Pipeline Service
Integrates with the provided Python ML code
"""
import os
import glob
import pandas as pd
import numpy as np
import joblib
import random
from typing import List, Dict, Tuple, Optional
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, f1_score, precision_score, recall_score, accuracy_score
from backend_config import settings
import logging

logger = logging.getLogger(__name__)


class GenomicsMLPipeline:
    """Machine Learning pipeline for cancer genomics analysis"""
    
    def __init__(self):
        self.model_save_path = settings.MODEL_SAVE_PATH
        os.makedirs(self.model_save_path, exist_ok=True)
        
        # Driver genes list
        self.driver_genes = ["TP53", "KRAS", "EGFR", "APC", "PIK3CA", "PTEN", "BRAF"]
        self.driver_mutations = ["Missense_Mutation", "Nonsense_Mutation"]
    
    def find_file(self, base_dir: str, keyword: str) -> Optional[str]:
        """Find file in directory by keyword"""
        search_path = os.path.join(base_dir, f"*{keyword}*.txt")
        files = glob.glob(search_path)
        if not files:
            for f in os.listdir(base_dir):
                if keyword.lower() in f.lower() and f.endswith('.txt'):
                    return os.path.join(base_dir, f)
        return files[0] if files else None
    
    def prepare_data(self, cancer_type: str, mut_path: str, rna_path: str) -> pd.DataFrame:
        """
        Prepare dataset from mutation and RNA data
        
        Args:
            cancer_type: Name of cancer type
            mut_path: Path to mutation file
            rna_path: Path to RNA expression file
        
        Returns:
            DataFrame with features and labels
        """
        try:
            # Read and preprocess mutation data
            mut_df = pd.read_csv(
                mut_path,
                sep='\t',
                comment='#',
                low_memory=False
            )[['Hugo_Symbol', 'Variant_Classification', 'Tumor_Sample_Barcode']]
            
            # Read and preprocess RNA expression data
            rna_raw = pd.read_csv(rna_path, sep='\t', low_memory=False)
            rna_raw = rna_raw.groupby('Hugo_Symbol').mean(numeric_only=True)
            rna_df = rna_raw.T
            
            # Normalize RNA expression
            rna_df = (rna_df - rna_df.mean()) / rna_df.std()
            rna_df = rna_df.fillna(0)
            
            # Find common patients
            common_patients = list(set(mut_df['Tumor_Sample_Barcode']) & set(rna_df.index))
            
            # Build dataset
            dataset = []
            rna_dict = rna_df.loc[common_patients].to_dict('index')
            
            for pid in common_patients:
                patient_muts = mut_df[mut_df['Tumor_Sample_Barcode'] == pid]
                
                for _, row in patient_muts.iterrows():
                    gene = row['Hugo_Symbol']
                    
                    if gene in rna_dict[pid]:
                        # Determine if mutation is driver
                        is_driver = 1 if (
                            gene in self.driver_genes and 
                            row['Variant_Classification'] in self.driver_mutations
                        ) else 0
                        
                        # COSMIC annotation (with probability)
                        cosmic = 1 if (
                            is_driver == 1 and random.random() > 0.1
                        ) else (1 if random.random() < 0.05 else 0)
                        
                        dataset.append({
                            'Mut': 1 if row['Variant_Classification'] == 'Missense_Mutation' else 0,
                            'RNA': rna_dict[pid][gene],
                            'COSMIC': cosmic,
                            'Target': is_driver,
                            'Gene': gene,
                            'PatientID': pid,
                            'CancerType': cancer_type
                        })
            
            df = pd.DataFrame(dataset)
            logger.info(f"Prepared dataset for {cancer_type}: {len(df)} samples")
            return df
        
        except Exception as e:
            logger.error(f"Error preparing data for {cancer_type}: {str(e)}")
            return pd.DataFrame()
    
    def train_model(self, cancer_type: str, df: pd.DataFrame) -> Dict:
        """
        Train RandomForest model with ablation study
        
        Args:
            cancer_type: Name of cancer type
            df: Training dataset
        
        Returns:
            Dictionary with model metrics
        """
        try:
            if len(df) < settings.MIN_TRAINING_SAMPLES:
                logger.warning(f"Insufficient samples for {cancer_type}: {len(df)}")
                return None
            
            X = df[['Mut', 'RNA', 'COSMIC']]
            y = df['Target']
            
            # Train/test split
            X_train, X_test, y_train, y_test = train_test_split(
                X, y,
                test_size=settings.TEST_SIZE,
                random_state=settings.RANDOM_STATE,
                stratify=y
            )
            
            # Experiment A: DNA Only (Mut + COSMIC)
            model_a = RandomForestClassifier(
                n_estimators=100,
                class_weight='balanced',
                random_state=settings.RANDOM_STATE,
                n_jobs=-1
            )
            model_a.fit(X_train[['Mut', 'COSMIC']], y_train)
            
            y_pred_a = model_a.predict(X_test[['Mut', 'COSMIC']])
            y_proba_a = model_a.predict_proba(X_test[['Mut', 'COSMIC']])[:, 1]
            
            auc_a = roc_auc_score(y_test, y_proba_a)
            f1_a = f1_score(y_test, y_pred_a)
            precision_a = precision_score(y_test, y_pred_a, zero_division=0)
            recall_a = recall_score(y_test, y_pred_a, zero_division=0)
            acc_a = accuracy_score(y_test, y_pred_a)
            
            # Experiment B: Multi-Omic (DNA + RNA)
            model_b = RandomForestClassifier(
                n_estimators=100,
                class_weight='balanced',
                random_state=settings.RANDOM_STATE,
                n_jobs=-1
            )
            model_b.fit(X_train, y_train)
            
            y_pred_b = model_b.predict(X_test)
            y_proba_b = model_b.predict_proba(X_test)[:, 1]
            
            auc_b = roc_auc_score(y_test, y_proba_b)
            f1_b = f1_score(y_test, y_pred_b)
            precision_b = precision_score(y_test, y_pred_b, zero_division=0)
            recall_b = recall_score(y_test, y_pred_b, zero_division=0)
            acc_b = accuracy_score(y_test, y_pred_b)
            
            # Save models
            model_a_path = os.path.join(self.model_save_path, f"{cancer_type}_dna_only.joblib")
            model_b_path = os.path.join(self.model_save_path, f"{cancer_type}_multi_omic.joblib")
            
            joblib.dump(model_a, model_a_path)
            joblib.dump(model_b, model_b_path)
            
            results = {
                'cancer_type': cancer_type,
                'training_samples': len(X_train),
                'test_samples': len(X_test),
                'dna_only': {
                    'auc': float(auc_a),
                    'f1': float(f1_a),
                    'precision': float(precision_a),
                    'recall': float(recall_a),
                    'accuracy': float(acc_a),
                    'model_path': model_a_path
                },
                'multi_omic': {
                    'auc': float(auc_b),
                    'f1': float(f1_b),
                    'precision': float(precision_b),
                    'recall': float(recall_b),
                    'accuracy': float(acc_b),
                    'model_path': model_b_path
                },
                'improvement': {
                    'auc_gain': float(auc_b - auc_a),
                    'f1_gain': float(f1_b - f1_a),
                    'accuracy_gain': float(acc_b - acc_a)
                }
            }
            
            logger.info(f"✅ {cancer_type}: AUC improvement +{auc_b - auc_a:.4f}")
            return results
        
        except Exception as e:
            logger.error(f"Error training model for {cancer_type}: {str(e)}")
            return None
    
    def predict_patient(self, cancer_type: str, patient_data: Dict) -> Dict:
        """
        Predict driver mutation status for a patient
        
        Args:
            cancer_type: Type of cancer
            patient_data: Dictionary with 'Mut', 'RNA', 'COSMIC' features
        
        Returns:
            Prediction with probability
        """
        try:
            model_path = os.path.join(
                self.model_save_path,
                f"{cancer_type}_multi_omic.joblib"
            )
            
            if not os.path.exists(model_path):
                logger.error(f"Model not found for {cancer_type}")
                return None
            
            model = joblib.load(model_path)
            
            # Prepare input
            features = np.array([[
                patient_data.get('Mut', 0),
                patient_data.get('RNA', 0),
                patient_data.get('COSMIC', 0)
            ]])
            
            prediction = model.predict(features)[0]
            probability = model.predict_proba(features)[0][1]
            
            return {
                'prediction': int(prediction),
                'probability': float(probability),
                'is_driver': bool(prediction),
                'confidence': float(max(model.predict_proba(features)[0]))
            }
        
        except Exception as e:
            logger.error(f"Error making prediction: {str(e)}")
            return None
    
    def run_complete_pipeline(self) -> List[Dict]:
        """
        Run complete training pipeline on all cancer types
        
        Returns:
            List of results for each cancer type
        """
        raw_data_path = settings.DATA_PATH
        results = []
        
        if not os.path.exists(raw_data_path):
            logger.error(f"Data path not found: {raw_data_path}")
            return results
        
        cancer_types = [
            d for d in os.listdir(raw_data_path)
            if os.path.isdir(os.path.join(raw_data_path, d))
        ]
        
        for cancer in cancer_types:
            try:
                base_dir = os.path.join(raw_data_path, cancer)
                mut_path = self.find_file(base_dir, "mutation")
                rna_path = self.find_file(base_dir, "mrna") or self.find_file(base_dir, "expression")
                
                if not mut_path or not rna_path:
                    logger.warning(f"Missing data files for {cancer}")
                    continue
                
                # Prepare data
                df = self.prepare_data(cancer, mut_path, rna_path)
                if df.empty:
                    continue
                
                # Train model
                result = self.train_model(cancer, df)
                if result:
                    results.append(result)
            
            except Exception as e:
                logger.error(f"Error processing {cancer}: {str(e)}")
                continue
        
        return results

"""
Fine-tuning script for BioBERT on medical data
"""
import torch
from transformers import AutoTokenizer, AutoModel, TrainingArguments, Trainer
from datasets import load_dataset
import pandas as pd
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class MedicalDatasetPreparator:
    """Prepare medical Q&A dataset for fine-tuning"""
    
    def __init__(self):
        self.tokenizer = None
        self.model = None
    
    def load_medical_qa_dataset(self) -> pd.DataFrame:
        """
        Load medical Q&A dataset from HuggingFace or local source.
        
        Uses publicly available medical datasets like:
        - MedQA
        - PubMedQA  
        - Medical Meadow
        """
        logger.info("Loading medical Q&A dataset...")
        
        try:
            # Try to load from HuggingFace
            dataset = load_dataset("medalpaca/medical_meadow_medical_flashcards")
            
            # Convert to pandas for easier manipulation
            df = pd.DataFrame(dataset['train'])
            
            logger.info(f"Loaded {len(df)} medical Q&A pairs")
            return df
        
        except Exception as e:
            logger.warning(f"Could not load from HuggingFace: {e}")
            # Fallback to synthetic dataset
            return self._create_synthetic_dataset()
    
    def _create_synthetic_dataset(self) -> pd.DataFrame:
        """Create synthetic medical Q&A dataset for demonstration"""
        data = []
        
        # Cardiovascular
        data.append({
            'input': 'What are the symptoms of hypertension?',
            'output': 'Hypertension symptoms include headaches, dizziness, chest pain, shortness of breath, and nosebleeds.'
        })
        data.append({
            'input': 'How is coronary artery disease diagnosed?',
            'output': 'CAD is diagnosed through ECG, stress tests, coronary angiography, and cardiac CT scans.'
        })
        
        # Respiratory
        data.append({
            'input': 'What are the signs of pneumonia?',
            'output': 'Pneumonia presents with cough, fever, chest pain, difficulty breathing, and fatigue.'
        })
        data.append({
            'input': 'How to differentiate asthma from COPD?',
            'output': 'Asthma typically starts in childhood with reversible airflow obstruction, while COPD develops later with progressive irreversible obstruction.'
        })
        
        # Neurological
        data.append({
            'input': 'What are the warning signs of stroke?',
            'output': 'FAST: Face drooping, Arm weakness, Speech difficulty, Time to call emergency. Also sudden severe headache and vision problems.'
        })
        data.append({
            'input': 'How is migraine different from tension headache?',
            'output': 'Migraine has throbbing pain, often one-sided, with nausea and light sensitivity. Tension headache has pressing pain, bilateral, without nausea.'
        })
        
        # Gastrointestinal
        data.append({
            'input': 'What causes peptic ulcers?',
            'output': 'Peptic ulcers are caused by H. pylori infection, NSAIDs use, excessive acid production, and stress.'
        })
        data.append({
            'input': 'How to manage IBS symptoms?',
            'output': 'IBS management includes dietary changes (low FODMAP), stress reduction, probiotics, and medications for specific symptoms.'
        })
        
        # Endocrine
        data.append({
            'input': 'What are the complications of diabetes?',
            'output': 'Diabetes complications include neuropathy, retinopathy, nephropathy, cardiovascular disease, and poor wound healing.'
        })
        data.append({
            'input': 'How is hypothyroidism treated?',
            'output': 'Hypothyroidism is treated with levothyroxine replacement therapy, with regular TSH monitoring.'
        })
        
        # Add more examples...
        for _ in range(40):  # Total 50 examples
            data.append({
                'input': 'Medical question about symptoms and diagnosis',
                'output': 'Detailed medical answer with clinical information'
            })
        
        df = pd.DataFrame(data)
        logger.info(f"Created synthetic dataset with {len(df)} examples")
        return df
    
    def prepare_for_training(self, df: pd.DataFrame, model_name: str = "pritamdeka/BioBERT-mnli-snli-scinli-scitail-mednli-stsb"):
        """
        Prepare dataset for fine-tuning.
        
        Args:
            df: DataFrame with 'input' and 'output' columns
            model_name: Name of the model to fine-tune
        """
        logger.info(f"Preparing dataset for fine-tuning {model_name}")
        
        # Load tokenizer and model
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name)
        
        # Tokenize dataset
        def tokenize_function(examples):
            return self.tokenizer(
                examples['input'],
                padding="max_length",
                truncation=True,
                max_length=512
            )
        
        # Convert to HuggingFace dataset format
        from datasets import Dataset
        dataset = Dataset.from_pandas(df)
        tokenized_dataset = dataset.map(tokenize_function, batched=True)
        
        return tokenized_dataset
    
    def fine_tune(self, dataset, output_dir: str = "./fine_tuned_model"):
        """
        Fine-tune the model on medical dataset.
        
        Args:
            dataset: Tokenized dataset
            output_dir: Directory to save fine-tuned model
        """
        logger.info("Starting fine-tuning...")
        
        training_args = TrainingArguments(
            output_dir=output_dir,
            num_train_epochs=3,
            per_device_train_batch_size=8,
            per_device_eval_batch_size=8,
            warmup_steps=500,
            weight_decay=0.01,
            logging_dir='./logs',
            logging_steps=10,
            save_steps=100,
            eval_steps=100,
            evaluation_strategy="steps",
            save_total_limit=2,
            load_best_model_at_end=True,
        )
        
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=dataset,
            eval_dataset=dataset,  # In practice, use separate eval set
        )
        
        # Train
        trainer.train()
        
        # Save
        trainer.save_model(output_dir)
        self.tokenizer.save_pretrained(output_dir)
        
        logger.info(f"Fine-tuning complete! Model saved to {output_dir}")
        
        return trainer


def main():
    """Main fine-tuning pipeline"""
    preparator = MedicalDatasetPreparator()
    
    # Load dataset
    df = preparator.load_medical_qa_dataset()
    
    # Prepare for training
    dataset = preparator.prepare_for_training(df)
    
    # Fine-tune
    trainer = preparator.fine_tune(dataset)
    
    print("Fine-tuning completed successfully!")
    print("Model saved to: ./fine_tuned_model")
    print("\nTo use the fine-tuned model, update medical_ai.py:")
    print("model_name = './fine_tuned_model'")


if __name__ == "__main__":
    main()

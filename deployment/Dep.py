from fastapi import FastAPI
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import re

def clean_text(text: str) -> str:
    text = re.sub(r"http\S+|www\S+|https\S+", " ", text, flags=re.MULTILINE)
    text = re.sub(r"@\w+", " ", text)
    text = re.sub(r"#(\w+)", r"\1", text)
    emoji_pattern = re.compile(
        "["
        u"\U0001F600-\U0001F64F" 
        u"\U0001F300-\U0001F5FF" 
        u"\U0001F680-\U0001F6FF" 
        u"\U0001F1E0-\U0001F1FF"  
        u"\U00002700-\U000027BF"
        u"\U0001F900-\U0001F9FF"
        u"\U00002600-\U000026FF"
        u"\U00002B00-\U00002BFF"
        "]+", flags=re.UNICODE
    )
    text = emoji_pattern.sub(r'', text)
    text = re.sub(r"\s+", " ", text).strip()
    
    return text
MODEL_PATH = "final_model/hf_model"  
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, local_files_only=True)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH, local_files_only=True)
model.eval()

app = FastAPI(title="RoBERTa Text Classification API")

class TextInput(BaseModel):
    text: str

@app.post("/predict")
def predict(input_data: TextInput):
    cleaned = clean_text(input_data.text)
    
    inputs = tokenizer(
        cleaned,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=128
    )
    
    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.softmax(outputs.logits, dim=1).tolist()[0]
        pred_class = int(torch.argmax(outputs.logits, dim=1))
        confidence = probs[pred_class] 

    return {
        "original_text": input_data.text,
        "cleaned_text": cleaned,
        "prediction": pred_class,
        "confidence": confidence
    }


# Placeholder for real-time inference API using FastAPI
from fastapi import FastAPI
import torch
from src.models.pdw_1dcnn import PDW1DCNN
import numpy as np
import uvicorn

app = FastAPI()

# Load model (example for 1D-CNN)
input_dim = 5  # Adjust as needed
num_classes = 10
model = PDW1DCNN(input_dim=input_dim, num_classes=num_classes)
model.load_state_dict(torch.load('outputs/1dcnn_pdw_model.pth', map_location='cpu'))
model.eval()

@app.post("/predict")
def predict_pdw(sequence: list):
    x = np.array(sequence, dtype=np.float32)
    x = torch.tensor(x).unsqueeze(0)  # (1, seq_len, input_dim)
    with torch.no_grad():
        out = model(x)
        pred = out.argmax(dim=1).item()
    return {"predicted_emitter": pred}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

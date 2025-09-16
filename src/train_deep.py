# Training script for deep learning models (1D-CNN, LSTM, Transformer)
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import numpy as np
from src.data_processing.advanced_pipeline import AdvancedDataPipeline
from src.models.pdw_1dcnn import PDW1DCNN
from src.models.pdw_lstm import PDWLSTM
from src.models.pdw_transformer import PDWTransformer

MODEL_MAP = {
    '1dcnn': PDW1DCNN,
    'lstm': PDWLSTM,
    'transformer': PDWTransformer
}

def train_model(model_name='1dcnn', num_classes=10, seq_len=32, batch_size=16, epochs=10, lr=1e-3, device='cpu'):
    # Data pipeline
    pipeline = AdvancedDataPipeline(filepath='./data/MockUp-Dist-2.csv')
    pipeline.load_and_preprocess()
    X, lengths = pipeline.get_sequences(seq_len=seq_len)
    # Dummy labels for unsupervised (replace with true emitter labels if available)
    y = np.zeros((X.shape[0],), dtype=int)
    X_tensor = torch.tensor(X, dtype=torch.float32)
    y_tensor = torch.tensor(y, dtype=torch.long)
    dataset = TensorDataset(X_tensor, y_tensor)
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

    # Model
    input_dim = X.shape[2]
    model = MODEL_MAP[model_name](input_dim=input_dim, num_classes=num_classes)
    model = model.to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=lr)

    # Training loop
    for epoch in range(epochs):
        model.train()
        total_loss = 0
        for xb, yb in loader:
            xb, yb = xb.to(device), yb.to(device)
            out = model(xb)
            loss = criterion(out, yb)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            total_loss += loss.item() * xb.size(0)
        print(f"Epoch {epoch+1}/{epochs} - Loss: {total_loss/len(loader.dataset):.4f}")
    # Save model
    torch.save(model.state_dict(), f'outputs/{model_name}_pdw_model.pth')
    print(f"Model saved to outputs/{model_name}_pdw_model.pth")

if __name__ == "__main__":
    train_model(model_name='1dcnn', num_classes=10, seq_len=32, batch_size=16, epochs=10, lr=1e-3, device='cpu')

# Transformer model for PDW sequence modeling
import torch
import torch.nn as nn

class PDWTransformer(nn.Module):
    def __init__(self, input_dim, num_classes, nhead=4, num_layers=2, hidden_dim=128):
        super(PDWTransformer, self).__init__()
        self.embedding = nn.Linear(input_dim, hidden_dim)
        encoder_layer = nn.TransformerEncoderLayer(d_model=hidden_dim, nhead=nhead)
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        self.fc = nn.Linear(hidden_dim, num_classes)

    def forward(self, x):
        # x: (batch, seq_len, input_dim)
        x = self.embedding(x)
        x = x.permute(1, 0, 2)  # (seq_len, batch, hidden_dim)
        x = self.transformer(x)
        x = x.mean(dim=0)  # (batch, hidden_dim)
        out = self.fc(x)
        return out

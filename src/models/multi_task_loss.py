# Multi-task loss for localization, classification, and DFQ prediction
import torch
import torch.nn as nn

class MultiTaskLoss(nn.Module):
    def __init__(self, alpha=1.0, beta=1.0, gamma=1.0):
        super(MultiTaskLoss, self).__init__()
        self.alpha = alpha  # classification
        self.beta = beta    # localization
        self.gamma = gamma  # DFQ/uncertainty
        self.ce = nn.CrossEntropyLoss()
        self.mse = nn.MSELoss()

    def forward(self, class_pred, class_true, loc_pred, loc_true, dfq_pred, dfq_true):
        loss_class = self.ce(class_pred, class_true)
        loss_loc = self.mse(loc_pred, loc_true)
        loss_dfq = self.mse(dfq_pred, dfq_true)
        return self.alpha * loss_class + self.beta * loss_loc + self.gamma * loss_dfq

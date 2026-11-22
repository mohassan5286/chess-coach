import torch
import torch.nn as nn
from huggingface_hub import PyTorchModelHubMixin


class ChessEncoder(nn.Module, PyTorchModelHubMixin):
    def __init__(self, d_model=256, nhead=8, num_layers=6, dim_feedforward=1024, dropout=0.1):
        super().__init__()
        self.d_model = d_model
        self.nhead = nhead
        self.num_layers = num_layers
        self.dim_feedforward = dim_feedforward
        self.dropout_rate = dropout
        self.patch_embed = nn.Linear(1, d_model)
        self.turn_embed = nn.Embedding(2, d_model)
        self.pos_embed = nn.Parameter(torch.randn(1, 64, d_model) * 0.02)
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model, nhead=nhead, dim_feedforward=dim_feedforward,
            dropout=dropout, batch_first=True, norm_first=True,
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers, norm=nn.LayerNorm(d_model))
        self.layer_norm = nn.LayerNorm(d_model)
        self.dropout = nn.Dropout(dropout)

    def forward(self, board_state, turn):
        batch_size = board_state.size(0)
        x = board_state.view(batch_size, 64, 1).float()
        x = self.patch_embed(x)
        x = x + self.pos_embed
        x = x + self.turn_embed(turn).unsqueeze(1).expand(-1, 64, -1)
        x = self.transformer(x)
        return self.layer_norm(x)
    
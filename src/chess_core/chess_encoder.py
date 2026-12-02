
import torch
from huggingface_hub import PyTorchModelHubMixin
from torch import Tensor, nn

from chess_core.enums import Turn
from core.constants import NUM_SQUARES


class ChessEncoder(nn.Module, PyTorchModelHubMixin):
    def __init__(self, d_model=256, nhead=8, num_layers=6, dim_feedforward=1024, dropout=0.1):
        super().__init__()
        self.patch_embed = nn.Linear(1, d_model)
        self.turn_embed = nn.Embedding(len(Turn), d_model)
        self.pos_embed = nn.Parameter(torch.randn(1, NUM_SQUARES, d_model) * 0.02)

        layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=nhead,
            dim_feedforward=dim_feedforward,
            dropout=dropout,
            batch_first=True,
            norm_first=True,
        )
        self.transformer = nn.TransformerEncoder(layer, num_layers, norm=nn.LayerNorm(d_model), enable_nested_tensor=False)
        self.layer_norm = nn.LayerNorm(d_model)

    def forward(self, board_state: Tensor, turn: Tensor) -> Tensor:
        squares = self.patch_embed(board_state.unsqueeze(-1).float())
        turn_vector = self.turn_embed(turn).unsqueeze(1)
        x = squares + self.pos_embed + turn_vector
        return self.layer_norm(self.transformer(x))

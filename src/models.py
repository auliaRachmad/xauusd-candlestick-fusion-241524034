"""
Apple-to-Apple Neural Architectures for XAU/USD Directional Forecasting:
  - M1: BaselineLSTM (2-layer LSTM on 10 base OHLCV + technical features)
  - M2: Conv1DLSTM (Multi-scale 1D-CNN stem + 2-layer LSTM on 16 features incl. candlestick morphology)
  - M3: CandlestickCNN2D (3-block 2D-CNN reading 48x48x3 Japanese candlestick chart images)
  - M4: CandleFusionNet (Dual-stream 2D-CNN + 1D-CNN-LSTM with Gated Multimodal Unit fusion)
"""
from __future__ import annotations

import torch
import torch.nn as nn


class ClassifierHead(nn.Module):
    def __init__(self, in_dim: int = 64, hidden_dim: int = 32, dropout: float = 0.25) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden_dim),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, 1),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x).squeeze(-1)


class BaselineLSTM(nn.Module):
    """M1: Standard 2-layer LSTM on 10 base features."""

    def __init__(self, in_features: int = 10, hidden_dim: int = 64, dropout: float = 0.25) -> None:
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=in_features,
            hidden_size=hidden_dim,
            num_layers=2,
            batch_first=True,
            dropout=dropout,
        )
        self.norm = nn.LayerNorm(hidden_dim)
        self.head = ClassifierHead(hidden_dim, 32, dropout)

    def forward(self, seq: torch.Tensor, img: torch.Tensor | None = None) -> torch.Tensor:
        out, _ = self.lstm(seq)
        z = self.norm(out[:, -1, :])
        return self.head(z)


class Conv1DLSTMEncoder(nn.Module):
    """Multi-scale 1D-CNN stem (k=3 & k=5) followed by 2-layer LSTM."""

    def __init__(
        self,
        in_features: int = 16,
        stem_ch: int = 32,
        hidden_dim: int = 64,
        dropout: float = 0.25,
    ) -> None:
        super().__init__()
        self.conv_k3 = nn.Conv1d(in_features, stem_ch, kernel_size=3, padding=1)
        self.conv_k5 = nn.Conv1d(in_features, stem_ch, kernel_size=5, padding=2)
        self.bn = nn.BatchNorm1d(stem_ch * 2)
        self.act = nn.GELU()
        self.drop = nn.Dropout(dropout * 0.6)
        self.lstm = nn.LSTM(
            input_size=stem_ch * 2,
            hidden_size=hidden_dim,
            num_layers=2,
            batch_first=True,
            dropout=dropout,
        )
        self.norm = nn.LayerNorm(hidden_dim)

    def forward(self, seq: torch.Tensor) -> torch.Tensor:
        # seq: (B, L, F) -> (B, F, L)
        x = seq.transpose(1, 2)
        x3 = self.conv_k3(x)
        x5 = self.conv_k5(x)
        x = torch.cat([x3, x5], dim=1)
        x = self.drop(self.act(self.bn(x)))
        x = x.transpose(1, 2)  # (B, L, 2*stem_ch)
        out, _ = self.lstm(x)
        return self.norm(out[:, -1, :])


class Conv1DLSTM(nn.Module):
    """M2: 1D-CNN-LSTM reading numeric time-series + candlestick morphology."""

    def __init__(self, in_features: int = 16, hidden_dim: int = 64, dropout: float = 0.25) -> None:
        super().__init__()
        self.encoder = Conv1DLSTMEncoder(in_features=in_features, hidden_dim=hidden_dim, dropout=dropout)
        self.head = ClassifierHead(hidden_dim, 32, dropout)

    def forward(self, seq: torch.Tensor, img: torch.Tensor | None = None) -> torch.Tensor:
        z = self.encoder(seq)
        return self.head(z)


class CandlestickCNN2DEncoder(nn.Module):
    """Compact 3-block 2D-CNN reading 48x48x3 candlestick chart images."""

    def __init__(self, embed_dim: int = 64, dropout: float = 0.25) -> None:
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 24, kernel_size=3, padding=1),
            nn.BatchNorm2d(24),
            nn.GELU(),
            nn.MaxPool2d(2),  # 24x24
            nn.Conv2d(24, 48, kernel_size=3, padding=1),
            nn.BatchNorm2d(48),
            nn.GELU(),
            nn.MaxPool2d(2),  # 12x12
            nn.Conv2d(48, 96, kernel_size=3, padding=1),
            nn.BatchNorm2d(96),
            nn.GELU(),
            nn.AdaptiveAvgPool2d(1),
        )
        self.proj = nn.Sequential(
            nn.Flatten(),
            nn.Dropout(dropout),
            nn.Linear(96, embed_dim),
            nn.GELU(),
            nn.LayerNorm(embed_dim),
        )

    def forward(self, img: torch.Tensor) -> torch.Tensor:
        return self.proj(self.features(img))


class CandlestickCNN2D(nn.Module):
    """M3: Pure Vision 2D-CNN reading Japanese candlestick chart images."""

    def __init__(self, embed_dim: int = 64, dropout: float = 0.25) -> None:
        super().__init__()
        self.encoder = CandlestickCNN2DEncoder(embed_dim=embed_dim, dropout=dropout)
        self.head = ClassifierHead(embed_dim, 32, dropout)

    def forward(self, seq: torch.Tensor | None, img: torch.Tensor) -> torch.Tensor:
        z = self.encoder(img)
        return self.head(z)


class CandleFusionNet(nn.Module):
    """
    M4 (Proposed): Dual-Stream Multimodal Candlestick-LSTM with Gated Multimodal Unit (GMU).
      - Stream A: 2D-CNN Candlestick Encoder -> z_img (64-d)
      - Stream B: 1D-CNN-LSTM Numeric/Morphology Encoder -> z_ts (64-d)
      - Fusion: GMU (or simple concatenation for ablation) -> Residual MLP Head
    """

    def __init__(
        self,
        in_features: int = 16,
        embed_dim: int = 64,
        dropout: float = 0.25,
        fusion_mode: str = "gated",
    ) -> None:
        super().__init__()
        if fusion_mode not in ("gated", "concat"):
            raise ValueError(f"Unsupported fusion_mode: {fusion_mode}")
        self.fusion_mode = fusion_mode
        self.img_enc = CandlestickCNN2DEncoder(embed_dim=embed_dim, dropout=dropout)
        self.ts_enc = Conv1DLSTMEncoder(in_features=in_features, hidden_dim=embed_dim, dropout=dropout)

        if fusion_mode == "gated":
            self.w_img = nn.Linear(embed_dim, embed_dim)
            self.w_ts = nn.Linear(embed_dim, embed_dim)
            self.w_gate = nn.Linear(embed_dim * 2, embed_dim)
            self.fuse_norm = nn.LayerNorm(embed_dim)
            self.head = ClassifierHead(embed_dim, 32, dropout)
        else:
            self.fuse_proj = nn.Sequential(
                nn.Linear(embed_dim * 2, embed_dim),
                nn.GELU(),
                nn.LayerNorm(embed_dim),
            )
            self.head = ClassifierHead(embed_dim, 32, dropout)

    def forward(self, seq: torch.Tensor, img: torch.Tensor) -> torch.Tensor:
        z_img = self.img_enc(img)
        z_ts = self.ts_enc(seq)
        if self.fusion_mode == "gated":
            g = torch.sigmoid(self.w_gate(torch.cat([z_img, z_ts], dim=-1)))
            h_img = torch.tanh(self.w_img(z_img))
            h_ts = torch.tanh(self.w_ts(z_ts))
            z_fused = g * h_img + (1.0 - g) * h_ts
            z_fused = self.fuse_norm(z_fused + 0.5 * (z_img + z_ts))
        else:
            z_fused = self.fuse_proj(torch.cat([z_img, z_ts], dim=-1))
        return self.head(z_fused)


def count_parameters(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)

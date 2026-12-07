"""Models. Step 3: bigram baseline. (GPT is added in step 4.)"""
import torch
import torch.nn as nn
import torch.nn.functional as F


class BigramLM(nn.Module):
    """Predicts the next char from ONLY the current char: a 65x65 lookup table of logits."""

    def __init__(self, vocab_size: int):
        super().__init__()
        self.table = nn.Embedding(vocab_size, vocab_size)  # row = current char, cols = next-char logits

    def forward(self, idx, targets=None):
        logits = self.table(idx)  # [B, T] -> [B, T, V]
        loss = None
        if targets is not None:
            B, T, V = logits.shape
            # cross_entropy wants [N, V] logits and [N] class ids, so flatten batch and time
            loss = F.cross_entropy(logits.view(B * T, V), targets.view(B * T))
        return logits, loss

    @torch.no_grad()
    def generate(self, idx, max_new_tokens: int, temperature: float = 1.0):
        for _ in range(max_new_tokens):
            logits, _ = self(idx)
            probs = F.softmax(logits[:, -1, :] / temperature, dim=-1)  # last position only: [B, V]
            nxt = torch.multinomial(probs, num_samples=1)              # [B, 1]
            idx = torch.cat([idx, nxt], dim=1)                         # [B, T+1]
        return idx

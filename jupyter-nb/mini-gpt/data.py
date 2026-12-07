"""Data loading, character tokenizer, train/val split, batching."""
from pathlib import Path
import torch

DATA_PATH = Path(__file__).parent / "data" / "input.txt"


def load_text() -> str:
    return DATA_PATH.read_text(encoding="utf-8")


class CharTokenizer:
    """Maps each distinct character to an integer id (its index in sorted order)."""

    def __init__(self, text: str):
        self.chars = sorted(set(text))
        self.vocab_size = len(self.chars)
        self.stoi = {c: i for i, c in enumerate(self.chars)}
        self.itos = {i: c for i, c in enumerate(self.chars)}

    def encode(self, s: str) -> list[int]:
        return [self.stoi[c] for c in s]

    def decode(self, ids) -> str:
        return "".join(self.itos[int(i)] for i in ids)


def get_data(train_frac: float = 0.9):
    """Returns tokenizer, train_ids, val_ids (1-D int64 tensors, split in order)."""
    text = load_text()
    tok = CharTokenizer(text)
    ids = torch.tensor(tok.encode(text), dtype=torch.long)  # shape [1115394]
    n = int(train_frac * len(ids))
    return tok, ids[:n], ids[n:]


def get_batch(data: torch.Tensor, batch_size: int, block_size: int):
    """Random windows. x: [B, T] inputs; y: [B, T] targets = x shifted left by one."""
    starts = torch.randint(len(data) - block_size, (batch_size,))
    x = torch.stack([data[s : s + block_size] for s in starts])
    y = torch.stack([data[s + 1 : s + 1 + block_size] for s in starts])
    return x, y


if __name__ == "__main__":
    text = load_text()
    tok, train, val = get_data()
    print(f"vocab_size = {tok.vocab_size}")
    print(f"encode('Hello\\n') = {tok.encode('Hello' + chr(10))}")

    # Check 1: round trip on the whole corpus
    ok = tok.decode(tok.encode(text)) == text
    print(f"round trip on full text identical: {ok}")
    assert ok

    # Check 2: split sizes, in order (not shuffled)
    print(f"ids tensor: train {tuple(train.shape)}, val {tuple(val.shape)}, dtype {train.dtype}")
    print(f"train + val = {len(train) + len(val):,}")
    assert tok.decode(torch.cat([train, val])) == text, "split must preserve order"
    print("train then val concatenates back to the original text: True")
    print(f"val starts with: {tok.decode(val[:60])!r}")

    # Input/target pair
    torch.manual_seed(0)
    x, y = get_batch(train, batch_size=2, block_size=8)
    print(f"\nx shape {tuple(x.shape)}, y shape {tuple(y.shape)}")
    print("first example in batch:")
    print(f"  x ids: {x[0].tolist()}  -> {tok.decode(x[0])!r}")
    print(f"  y ids: {y[0].tolist()}  -> {tok.decode(y[0])!r}")
    print("  what the model is asked to predict at each position:")
    for t in range(8):
        print(f"    context {tok.decode(x[0, : t + 1])!r:12} -> target {tok.decode(y[0, t : t + 1])!r}")
    assert torch.equal(x[0, 1:], y[0, :-1])

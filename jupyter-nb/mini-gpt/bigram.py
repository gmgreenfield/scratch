"""Step 3: train and sample the bigram baseline."""
import math
import torch
from data import get_data, get_batch
from model import BigramLM

torch.manual_seed(1337)
tok, train, val = get_data()
V = tok.vocab_size
model = BigramLM(V)
print(f"parameters: {sum(p.numel() for p in model.parameters()):,}  (= {V} x {V})")


@torch.no_grad()
def eval_loss(data, n=200):
    return sum(model(*get_batch(data, 32, 8))[1].item() for _ in range(n)) / n


print(f"initial: train {eval_loss(train):.3f}  val {eval_loss(val):.3f}  (ln(65) = {math.log(V):.3f})")
print("--- sample BEFORE training ---")
print(repr(tok.decode(model.generate(torch.zeros(1, 1, dtype=torch.long), 120)[0])))

opt = torch.optim.AdamW(model.parameters(), lr=1e-2)
for step in range(1, 5001):
    x, y = get_batch(train, 32, 8)
    _, loss = model(x, y)
    opt.zero_grad(set_to_none=True)
    loss.backward()
    opt.step()
    if step in (1, 100, 500, 1000, 2000, 5000):
        print(f"step {step:5d}  batch loss {loss.item():.3f}")

tr, va = eval_loss(train, 500), eval_loss(val, 500)
print(f"final:   train {tr:.3f}  val {va:.3f}")

# Reference: the best any bigram model could do = conditional entropy from raw counts.
counts = torch.zeros(V, V)
counts.index_put_((train[:-1], train[1:]), torch.ones(len(train) - 1), accumulate=True)
p = counts / counts.sum(1, keepdim=True)
nll = -(counts * torch.log(p.clamp_min(1e-12))).sum() / counts.sum()
print(f"count-based optimal bigram loss on train: {nll.item():.3f}")

print("--- sample AFTER training (start from newline) ---")
print(tok.decode(model.generate(torch.zeros(1, 1, dtype=torch.long), 400)[0]))
torch.save(model.state_dict(), "bigram.pt")

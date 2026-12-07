# mini-gpt

A character-level GPT built from scratch in PyTorch on Tiny Shakespeare, in one notebook.

## Run

Tested with Python 3.12 on an Intel Mac (CPU). torch 2.2.2 has no Python 3.13 build.

    python3.12 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/jupyter lab mini_gpt.ipynb

The notebook downloads the corpus into `data/` and writes `best.pt` and `train_log.txt`.

The saved outputs come from an interactive session. The notebook has not been
re-run top to bottom in a fresh kernel as a single pass.

## Results

4 layers, 4 heads, 128 embedding, context 64, batch 12, 2,000 steps; 816,640 parameters.

| model | validation loss |
|---|---|
| bigram baseline | 2.482 |
| GPT (best, step 1750) | 1.885 |

Training took 168 s on an i7-9750H.

## Status

Covers data, tokenizer, bigram baseline, the GPT, sanity checks, training and sampling.
Experiments and a glossary are not done yet.

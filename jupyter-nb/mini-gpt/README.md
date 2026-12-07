# mini-gpt

A character-level GPT built from scratch in PyTorch on Tiny Shakespeare, in one notebook.

## Run

Needs Python 3.12. `requirements.txt` pins the versions used on an Intel Mac (CPU);
other platforms may need different pins. Run from this directory:

    python3.12 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/jupyter lab mini_gpt.ipynb

Then choose **Run > Restart Kernel and Run All Cells**. The notebook downloads the corpus,
trains, and writes `data/input.txt`, `best.pt` and `train_log.txt`. Training took
under 3 minutes here; the whole notebook takes longer.
Step 0 uses macOS commands (`sysctl`, `system_profiler`) and prints blanks or fails elsewhere.

`data.py`, `model.py` and `bigram.py` are a standalone version of the first three steps.
After the notebook has downloaded the corpus:

    .venv/bin/python bigram.py

Seeds are fixed, but timings and the last digits of losses can differ between machines.
The saved outputs come from an interactive session. The notebook has not been
re-run top to bottom in a fresh kernel as a single pass.

## Results

4 layers, 4 heads, 128 embedding, context 64, batch 12, 2,000 steps; 816,640 parameters.

| model | validation loss |
|---|---|
| bigram baseline | 2.482 |
| GPT (best, step 1750) | 1.885 |

Training took 168 s on an i7-9750H.

## Experiment: dropout 0.2

Same seed and 2,000-step schedule. Prediction: validation loss would improve. It got worse.

| dropout | best val | train at step 2000 | val at step 2000 | gap |
|---|---|---|---|---|
| 0.0 | 1.885 | 1.745 | 1.889 | 0.143 |
| 0.2 | 2.062 | 2.001 | 2.063 | 0.063 |

One run each, so this says nothing about longer training or other dropout rates.

## Status

Covers data, tokenizer, bigram baseline, the GPT, sanity checks, training and sampling.
One experiment (dropout) is done. A glossary is not written yet.

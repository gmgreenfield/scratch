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

4 layers, 4 heads, 128 embedding, context 64, batch 12, 2,000 steps, peak LR 1e-3
(100-step warmup, cosine decay to 1e-4), gradient clipping at 1.0; 816,640 parameters.
Training took 168 s on an i7-9750H.

| check | result |
|---|---|
| corpus | 1,115,394 bytes, 65 unique characters |
| encode then decode | identical to the original |
| changing token 40 | outputs at positions 0-39 changed by 0.0 |
| manual vs built-in attention | max logit difference about 6e-7 |
| initial loss (ln 65 = 4.174) | 4.180 |
| overfit one batch | loss 0.094 after 60 steps |

| model | validation loss |
|---|---|
| bigram baseline | 2.482 |
| GPT (best, step 1750) | 1.885 |

### Sampling

Share of generated words that occur in the training text (2,000 characters, one seed):

| temperature | GPT | GPT, top-k 10 |
|---|---|---|
| 0.5 | 83.4% | 87.4% |
| 0.8 | 67.1% | 73.2% |
| 1.2 | 43.3% | 60.3% |

The bigram at temperature 1.0 scored 29.8%. This measures spelling, not sense.

### Experiment: dropout 0.2

Same seed and schedule. Prediction: validation loss would improve. It got worse.

| dropout | best val | train at step 2000 | val at step 2000 | gap |
|---|---|---|---|---|
| 0.0 | 1.885 | 1.745 | 1.889 | 0.143 |
| 0.2 | 2.062 | 2.001 | 2.063 | 0.063 |

One run each, so this says nothing about longer training or other dropout rates.

## Glossary

- **Token**: the unit the model reads and predicts. Here, one character.
- **Embedding**: a learned vector looked up by token id or position.
- **Logits**: raw scores for each possible next token, before softmax.
- **Softmax**: turns scores into probabilities that sum to 1.
- **Cross-entropy loss**: minus the log of the probability given to the correct token. Lower is better.
- **Attention**: each position takes a weighted mix of information from other positions.
- **Causal mask**: stops a position from seeing later positions.
- **Head**: one independent attention computation. Several run in parallel.
- **MLP**: a small two-layer network applied to each position separately.
- **Residual connection**: adds a layer's input to its output, which helps training deep stacks.
- **LayerNorm**: rescales each position's vector to a stable range.
- **Context length**: how many tokens the model can see at once.
- **Optimizer (AdamW)**: the rule that updates weights from gradients.
- **Learning rate**: the size of each update.
- **Dropout**: randomly zeroes values during training to reduce memorising.
- **Overfitting**: doing much better on training data than on unseen data.
- **Temperature, top-k**: controls on how random generation is.

## What separates this from a chat model

- **Tokenizer**: this reads single characters. Chat models use subword tokens (for example BPE)
  from vocabularies of tens of thousands or more, so a context holds far more text.
- **Data**: this saw about 1 MB of one author's plays. Chat models are pretrained on trillions
  of tokens of varied text and code, and cleaning that data is a large job.
- **Scale**: this has 0.8M parameters and 64 characters of context. Chat models have billions
  of parameters and contexts of many thousands of tokens, trained on GPU clusters.
- **Instruction tuning**: this only continues text. A chat model gets further training on example
  conversations and on human or model feedback, so that it answers requests.

The core loop is the same: predict the next token, measure the loss, update the weights.

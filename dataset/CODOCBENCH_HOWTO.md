# Reproducing the CoDocBench external evaluation

The CoDocBench dataset (~31 MB) is not bundled here. Fetch it and run the harness:

```bash
git clone https://github.com/kunpai/codocbench /tmp/codocbench
python dataset/eval_codocbench.py \
    --data /tmp/codocbench/dataset/test.jsonl \
    --out dataset/RESULTS_CODOCBENCH.md
```

The measured result is committed in `RESULTS_CODOCBENCH.md`. The harness prints
two operating points and does not tune against the test split.

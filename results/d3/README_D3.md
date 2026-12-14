# Addendum D3 (post hoc) - length-controlled question-free baselines

Status: **post hoc**, written after the registered analyses (H1-H4) were complete. It was added in response to reviewer notes on the registered question-free threshold (H3) and on the longest-option baseline.

## What was run
- Models: Qwen2.5-7B-Instruct, Phi-3.5-mini-instruct (registered), Qwen2.5-14B-Instruct, phi-4, OLMo-2-1124-7B-Instruct (post hoc).
- Data: CyberMetric-2000-v1 (n=2000), SecQA v1 (n=110), SecQA v2 (n=100).
- Scoring: next-token log-probability over A-D, prompt A only, **on CPU** (bf16). The earlier GPU runs (`results/`, `results_ext/`) are unchanged. GPU jobs for D3 were queued but cancelled, so the D3 numbers come from the CPU runs.
- Sanity check (Phi-3.5-mini, CPU vs earlier GPU question-free predictions): agreement 99.2% (CyberMetric), 99.1% (SecQA v1), 100% (SecQA v2). Small differences are expected from bf16 on CPU.
- Analysis: `code/n22_d3_analyze.py` (SHA-256 recorded in `protocol/registration_hashes_D3.txt` before it was run). Seed 2211, 4000 item-level bootstrap resamples, Holm across the five models.

## Main findings (see `d3_output.txt` for all numbers)
- The longest-option rule alone reaches 0.406 (CyberMetric), 0.609 (SecQA v1) and 0.77 (SecQA v2). A length-only option-level logistic regression (5-fold CV) reproduces these values, and adding more features barely changes them.
- Paired difference of question-free accuracy minus the longest-option rule: the 95% bootstrap interval excludes zero in the positive direction only for phi-4 on CyberMetric and on SecQA v1. On SecQA v2 no model exceeds the longest-option rule. OLMo-2 is below it on CyberMetric and SecQA v2.
- Consequence: clearing the registered H3 threshold (lower bound > 0.30) does **not** show that question-free accuracy exceeds what an option-length cue gives. The H3 result must not be read as evidence of knowledge-free answering beyond length cues.
- H1 (Cochran's Q over four rotations): after Holm correction across five models, only phi-4 on CyberMetric is significant (adjusted p = 0.0147).
- H4 (canonical-order share): no model is significant after Holm correction.
- Length does not explain everything: on the 140 CyberMetric items whose option lengths are nearly uniform ((max-min)/mean <= 0.15), question-free accuracy is still 0.35-0.41 across the five models (lower 95% bounds 0.29-0.35), above the 0.25 chance level. Other option-level cues (wording, specificity, plausibility) therefore remain; the length rule is a strong but not exhaustive baseline. SecQA subsets of this kind have only 2-4 items and are not informative.
- When the keyed option is the longest one, question-free accuracy is much higher (CyberMetric about 0.43-0.51; SecQA v2 0.78-0.90) than when it is the shortest (about 0.30-0.35 and 0.19-0.31), which shows how strongly the key length rank drives the baseline.
- Limits: SecQA has 110 and 100 items, so many intervals are wide; one prompt only; CPU bf16 scoring.

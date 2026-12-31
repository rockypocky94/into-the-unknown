# Learning new updates with and without protection

`python3 results/forgetting-protection-and-new-learning/191/build.py` recounts everything from `table.csv`. `output.txt` is what it printed.

## The table

One line per study, setting and method, with numbers typed in from the paper with that arXiv number (or ACL 2026 long paper number).

- `no_protection` and `protected`: the average score right after learning each update, rounded. The two `_from` columns show where each comes from:
  - `printed`: the paper gives this average.
  - `mean`: the average of the scores the paper gives for each update.
  - `final ... change ... factor ...`: worked out as final score minus change since learning times factor. The factor is 1 if the paper averages the change over all updates, and (updates - 1) / updates if it leaves out the last one.
- `score_type`: `printed` covers the first two, `worked out` the third.
- `start`: the average score before learning, if we found it in the paper. Empty means not known, and nothing is taken off.
- `size_billion`: parameters in billions, mostly from the model's name. Those for BERT, RoBERTa, BART and T5 are approximate.
- `counted`: `no` marks comparisons where the method and plain training changed different parts of the model.

Scores are on each paper's own scale, 0 to 1 or 0 to 100.

## How studies are counted

- For each study and method: add up the scores with protection over all settings, and divide by the same sum with no protection, after taking off the start scores.
- A method costs little if at least three quarters of its studies reach 97.5%, and a lot if at least three quarters are below 95%. It needs three studies.
- Papers from one team that share runs are one study.
- If a paper tried several strengths, only the one with the best final score is here. CoLES tried three amounts of old examples, and 1% was best on average.
- Methods found in fewer than three fair studies, such as MIGU, SEEKR, SAPT and InfLoRA, are not counted. MIGU is in three, but one adds it to O-LoRA and one trains other parts of the model than plain training does.

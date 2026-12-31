# Do test scores match programmers' choices?

Run `python3 results/test-scores-and-coding-work/50/run.py`. It needs only Python. `output.txt` is a saved run.

`scores.csv` holds numbers copied from published papers. An empty cell means we found no score in a page we could open.

- **`people_score`, `people_margin`:** Table 4 of the 10-model study, https://arxiv.org/pdf/2502.09328v1. The margin is half the 95% range.
- **`general_test`:** MMLU-Pro, in %, from the paper in `general_source`. The papers used different settings, so close scores could swap places. A `?` means the paper doesn't say which version of the model it tested. The script leaves it out of the main result and shows the result with it as well.
- **`coding_place`:** place on LiveCodeBench among the nine models that have one, worked out from the rank changes in the study's Figure 5.

How it works:

- **People's places** use the ties in Figure 5 (1, 1, 2, 3, 3, 3, 4, 4, 9, 9). The LiveCodeBench column then gives -0.10, the same as the paper prints.
- **The 95% range** is the usual formula for a rank correlation (Fisher z, Bonett-Wright error). It treats the models as a random sample and is rough for so few. "Resampling models" is a second way to get it.
- **Choice of tests.** MMLU-Pro is the general test. The paper prints its three coding results beside its ranking, so we had seen them before we picked LiveCodeBench. All three are in the output.

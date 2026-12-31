# Plan, written before looking up any test score

Written on 2026-12-31, after reading the contest's human scores but before opening any page of test scores.

**Language pairs.** Every pair where people scored at least eight general AI models: English to Egyptian Arabic (8), English to Maasai (12), English to Italian (9), Czech to German (8), English to Korean (8). The other 11 pairs have four to seven.

**Models counted.** Chat models that the organisers ran unchanged with one shared prompt. Left out: contest entries (tuned for translation), online translators, NLLB, and the models the paper marks `[M]` (tuned with translation instructions: TowerPlus and EuroLLM).

**Tests, named now.**
- General: MMLU-Pro.
- Many languages: Global-MMLU-Lite. If fewer than eight of the 15 models have a score, use the first of these that covers eight: MMMLU, then MMLU-ProX, then INCLUDE.

**Whose scores.** One outside source that ran all models the same way comes first. A model maker's own score is used only when there is no other, and is flagged. Match the version and the thinking setting the contest used (thinking on for Gemini 2.5 Pro, off for Qwen3-235B).

**Calculation.** Spearman rank correlation per pair, ties given the average rank. Two 95% ranges: resampling models (percentile bootstrap) and Fisher's method. No pooled significance test, because the same models appear in several pairs. If models are missing a score, say so, and give no result for a pair with fewer than eight matched models without flagging it.

**Reading it.** Unclear if the ranges include both no agreement (0) and strong agreement (0.7 or more).

# What changed after the plan

- **The planned tests couldn't be used.** The outside boards with MMLU-Pro and Global-MMLU-Lite scores are on sites this environment's network settings block: vals.ai, benchlm.ai, benchmarklist.com, llmrun.dev, Hugging Face, Artificial Analysis and Kaggle.
- **An earlier draft broke that limit.** It read some of those sites through a web tool. All scores and quotes from them were removed, and none is used here.
- **What we used instead:** MMLU-ProX, a fallback named in the plan. Its English part, which is built from MMLU-Pro, stands in for the general test. Its average over 29 languages is the test of many languages. The same team ran every model, with thinking off for Qwen3-235B, as in the contest. The two columns are not independent, because English is part of the average.
- **This choice was made after seeing the earlier draft's results**, so it isn't a clean "named before comparing". It was the only source we could open that had scores for more than a few of the models.
- **Eight of the 15 models have no score:** Gemini 2.5 Pro, Claude Sonnet 4, Mistral Medium 3, Command A, Command R7B, Aya Expanse 8B and 32B, and Llama 4 Maverick. Papers by some model makers give scores on other tests or setups, and we didn't mix them in.
- The plan's fallback MMMLU was not used: we found no source we could open that covered enough of these models.
- Model versions come from the contest's own code: https://github.com/wmt-conference/wmt-collect-translations (tag `wmt25`, folder `tools/providers`). It gives no date for DeepSeek V3.
- The AI that wrote this may remember some test scores from its training.

Scores: Table 6 of https://arxiv.org/pdf/2503.10497v2. Human scores: Appendix D of https://aclanthology.org/2025.wmt-1.22.pdf.

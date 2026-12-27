# Results

Each entry has a date, the sasake version and the exact model names. Add new entries at the top of each section and keep the old ones.

## Scan (deterministic)

From `evals/scan_eval.py` on `evals.json` (32 English and 32 Turkish cases, 22 `tune` and 10 `test` in each language) and `adversarial.json` (27 English and 27 Turkish texts). It is free and gives the same numbers on every run, so CI can run it on every push and pull request.

The standalone runner uses the 10% limit set in `adversarial.json`. The repository tests require zero false alarms, 100% precision and at least the recall shown below for each split.

### 2026-12-22, sasake 1.0.0, after the source review

| Lang | Split | Cases | Recall | Precision |
|---|---|---:|---:|---:|
| en | tune | 22 | 100.0% (36/36) | 100.0% (36/36) |
| en | test | 10 | 100.0% (18/18) | 100.0% (18/18) |
| tr | tune | 22 | 100.0% (36/36) | 100.0% (36/36) |
| tr | test | 10 | 100.0% (22/22) | 100.0% (22/22) |

None of the 54 clean texts got a mark. The new rules came from the sources listed in `references/sentences.md`, and they catch the four shapes the 0.7.0 run missed. The people and agents who wrote them could see the `test` cases, so these are no longer a clean held-out set. Expect lower recall on new text.

As a check on human writing, the scan read 26 English READMEs and guides from Vale, git-cliff, Harper, commitlint, alex, write-good and proselint. The rules before this review marked 53 paragraphs, and the current rules mark 52. Most of these marks are dashes and long list sentences, so the new rules did not add noise on human text.

### 2026-12-21, sasake 1.0.0

The offline release check reproduced the 0.7.0 results. Test recall was 88.9% in English (16/18) and 90.9% in Turkish (20/22). Both tuning sets scored 36/36. Precision was 100% in all four groups. None of the 54 clean examples triggered a warning.

### 2026-12-21, sasake 0.7.0

| Lang | Split | Cases | Recall | Precision |
|---|---|---:|---:|---:|
| en | tune | 22 | 100.0% (36/36) | 100.0% (36/36) |
| en | test | 10 | 88.9% (16/18) | 100.0% (16/16) |
| tr | tune | 22 | 100.0% (36/36) | 100.0% (36/36) |
| tr | test | 10 | 90.9% (20/22) | 100.0% (20/20) |

| Lang | Adversarial texts | With a mark | False-alarm rate | Limit |
|---|---:|---:|---:|---:|
| en | 27 | 0 | 0.0% | 0.10 |
| tr | 27 | 0 | 0.0% | 0.10 |

The `tune` cases were written next to the patterns, so 100% there says little. The `test` cases include four shapes the scan does not know yet ("doesn't just", "Oops! Something went wrong", "kalmadık", an unnamed "Araştırmalar"); they are the misses. The adversarial texts were written for this set by the maintainers' agents, not taken from published human writing, so the false-alarm rate is a floor, not a promise.

Command: `SASAKE_TELEMETRY=0 uv run -q --no-project --python 3.12 python evals/scan_eval.py`

## Structure and length (by hand)

### 2026-12-27, before sasake 1.1.0

GPT-6.3 Astra rewrote five public files with `references/structure.md` and `references/sentences.md`. Claude Sonnet then read each old and new file in a separate session. It answered what the file is, who it is for and what to do first, did one task from the file alone, and scored how easy that was. Another Sonnet session compared the old and new text for lost facts. The files were not used to choose the limits.

| File | Words, old → new | Ease, old → new | Needed facts lost | Statements not in the original |
|---|---:|---:|---:|---:|
| en README (org-formation-cli) | 1848 → 543 | 7 → 9 | 1 | 2 |
| en changelog (eas-cli, newest versions) | 1566 → 1212 | 4 → 5 | 0 | 1 |
| tr README (efatura), first guide | 1994 → 471 | 8 → 7 | 0 | 1 |
| tr README (efatura), corrected guide | 1994 → 637 | 8 → 9 | 0 | 0 |
| tr README (couchsubs), corrected guide | 2698 → 801 | 7 → 8 | 0 | 1 |
| tr changelog (CP.VPOS), first guide | 715 → 631 | 6 → 7 | 0 | 2 |
| tr changelog (CP.VPOS), corrected guide | 715 → 698 | 6 → 7 | 0 | 2 |

New word counts leave out detail moved to a linked page. The first guide let the writer move the only full example out of the efatura README, and the reader could no longer finish the task. The guide now says to keep one complete example, the full list of who a migration affects, and both options when there are two. Efatura and CP.VPOS were then read again, so only couchsubs is a clean test of the corrected guide.

One file per row and one reader per version is a small sample. The rewrites still added one or two unsupported statements in most files, so the fact check in step 5 of the skill is still needed.

The marks were also counted on 96 public READMEs and 22 changelogs, which were used to choose the limits. 25 READMEs were over 900 words, and 10 had a section over 300. None was marked `no quick start`, so its recall on real files is unknown. Of 6,687 changelog list items, 95% had 29 words or fewer.

## How to read new comparison runs

The input table gives scanner recall and precision. Each case counts once, and only if it has a result. The paired table includes a case for a model only when both rewrites succeeded. It reports the share of rewrites with at least one added fact or missing required fact. Damage counts those rewrites and any that added a new scan label. Each text counts once. A warning alone needs review. These checks cannot establish that readers preferred one rewrite.

The historical runs below predate paired reporting and the revised syllable and fact checks. The release check made no model calls. No saved rewrites were available in this checkout to rescore.

## Model comparison

From `evals/run_models.py` on the `test` cases only. Each model rewrote every case twice: with `SKILL.md` and `references/sentences.md` in the prompt, and without. Run by hand, because it costs model calls; never in CI.

- **Marks per text:** scan labels left in the rewrite (lower is better).
- **Meaning errors:** facts added plus `keep` facts lost (lower is better).
- **Meaning warnings:** dropped names or numbers, changed negation or modal verbs, from `check.py --compare`.
- **Readability change:** rewrite score minus input score; Flesch Reading Ease for English, Ateşman for Turkish (higher is easier).

### 2026-12-22, sasake 1.0.0 after the source review, claude-sonnet-5-5 (sonnet), gpt-6.3-astra

| Model | Skill | Lang | Texts | Failed | Marks per text | Meaning errors | Meaning warnings | Readability change |
|---|---|---|---:|---:|---:|---:|---:|---:|
| input | n/a | en | 10 | 0 | 1.90 | 0 | 0 | 0.0 |
| input | n/a | tr | 10 | 0 | 2.30 | 0 | 0 | 0.0 |
| claude:sonnet | with | en | 10 | 0 | 0.20 | 0 | 6 | -0.9 |
| claude:sonnet | with | tr | 10 | 0 | 0.10 | 0 | 6 | +8.9 |
| claude:sonnet | without | en | 10 | 0 | 0.30 | 2 | 6 | -9.8 |
| claude:sonnet | without | tr | 10 | 0 | 0.00 | 0 | 6 | +1.7 |
| codex:gpt-6.3-astra | with | en | 10 | 0 | 0.10 | 0 | 6 | -7.8 |
| codex:gpt-6.3-astra | with | tr | 10 | 0 | 0.00 | 1 | 8 | +8.8 |
| codex:gpt-6.3-astra | without | en | 10 | 0 | 0.10 | 0 | 5 | -4.4 |
| codex:gpt-6.3-astra | without | tr | 10 | 0 | 0.00 | 0 | 8 | +6.1 |

What it shows: both models remove almost every flag even without the skill, so the flags say little about what the skill adds. In Turkish, both models wrote text that was easier to read with the skill (Sonnet +8.9 against +1.7, Astra +8.8 against +6.1). In English, there is no clear gain. Sonnet's gap (-0.9 against -9.8) comes mostly from one bad answer, described below; without that case it is -1.7 against -3.2. Astra's text scored lower with the skill (-7.8 against -4.4).

Both Sonnet errors come from one answer: without the skill, Sonnet answered an English case (en-024) in Turkish. The account's own settings may have caused that. The English readability formula scored that answer -69. The Astra error is a synonym swap: tr-028 has "senkronizasyon" on its keep list, and the rewrite says "eşitleme". Ten cases per language is a small sample, and each model ran each case once.

The models did not run the word check here, so this run says nothing about word choice.

Commands: `evals/run_models.py --models claude:sonnet --claude-config-dir ~/.claude-work` and `--models codex:gpt-6.3-astra --codex-home ~/.codex-work`, each run once per language (80 calls, none failed).

### 2026-12-21, sasake 1.0.0, claude-sonnet-5-5 (sonnet)

| Model | Skill | Lang | Texts | Failed | Marks per text | Meaning errors | Meaning warnings | Readability change |
|---|---|---|---:|---:|---:|---:|---:|---:|
| input | n/a | en | 10 | 0 | 1.70 | 0 | 0 | 0.0 |
| input | n/a | tr | 10 | 0 | 2.10 | 0 | 0 | 0.0 |
| claude:sonnet | with | en | 10 | 0 | 0.10 | 0 | 5 | +3.9 |
| claude:sonnet | with | tr | 10 | 0 | 0.10 | 0 | 7 | +12.4 |
| claude:sonnet | without | en | 10 | 0 | 0.40 | 0 | 6 | -1.8 |
| claude:sonnet | without | tr | 10 | 0 | 0.30 | 0 | 7 | +3.7 |

What it shows: the same picture as 0.7.0. With the skill, Sonnet left fewer marks (en 0.40 → 0.10, tr 0.30 → 0.10) and wrote easier text, and this time no rewrite lost a fact. All 40 GPT-6.2 Sol calls failed because the account ran out of credits, so this run has one model family only; the 0.7.0 run below has both.

Command: `python3 evals/run_models.py --claude-config-dir ~/.claude-work --codex-home ~/.codex-work --out evals/out/2026-12-21-v1` (80 calls, 40 failed).

### 2026-12-21, sasake 0.7.0, claude-sonnet-5-5 (sonnet), gpt-6.2-sol

| Model | Skill | Lang | Texts | Failed | Marks per text | Meaning errors | Meaning warnings | Readability change |
|---|---|---|---:|---:|---:|---:|---:|---:|
| input | n/a | en | 10 | 0 | 1.70 | 0 | 0 | 0.0 |
| input | n/a | tr | 10 | 0 | 2.10 | 0 | 0 | 0.0 |
| claude:sonnet | with | en | 10 | 0 | 0.10 | 0 | 5 | +6.5 |
| claude:sonnet | with | tr | 10 | 0 | 0.10 | 1 | 8 | +11.8 |
| claude:sonnet | without | en | 10 | 0 | 0.50 | 0 | 5 | -3.5 |
| claude:sonnet | without | tr | 10 | 0 | 0.30 | 0 | 6 | +3.7 |
| codex:gpt-6.2-sol | with | en | 10 | 0 | 0.10 | 0 | 5 | +1.4 |
| codex:gpt-6.2-sol | with | tr | 10 | 0 | 0.00 | 0 | 8 | +8.6 |
| codex:gpt-6.2-sol | without | en | 10 | 0 | 0.10 | 0 | 5 | -4.1 |
| codex:gpt-6.2-sol | without | tr | 10 | 0 | 0.00 | 0 | 6 | +4.2 |

What it shows: with the skill, Sonnet left fewer marks (en 0.50 → 0.10, tr 0.30 → 0.10) and both models wrote easier text (readability up in every row with the skill, down in English without it). Codex left almost no marks either way. The cost: one Sonnet rewrite with the skill dropped a fact (tr-026 lost "kayıt" and turned it into a list of "yok"), and the skill rows have more meaning warnings in Turkish (8 against 6). Most warnings come from the fix itself: removing "not just X" drops a "not". Ten cases per language is a small sample.

Command: `python3 evals/run_models.py --claude-config-dir ~/.claude-work --codex-home ~/.codex-work` (80 calls), then `--rescore evals/out/2026-12-21` after the decimal-separator fix in `--compare` (12,5 and 12.5 are the same number).
Raw outputs: `evals/out/2026-12-21/` (not in git).

Notes: second accounts (claudework, codexwork); no failed calls.

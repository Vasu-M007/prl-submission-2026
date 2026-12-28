# Re-addressing original states: How vision-language models answer about scenes that changed

Code, prompts, stored model answers and test log for the paper of the same title (manuscript for *Pattern Recognition
Letters*, 2026).

**Question.** A vision-language model sees a 3×3 grid of tiles, is told that some tiles were swapped, and must say at once
what is in one cell. What does it compute? In four open models (InternVL3.5-8B, Qwen2.5-VL-7B, Qwen2.5-VL-32B and
Gemma-3-27B), the typical error is *stale*: the answer is the original content of the cell. Interventions inside the models
show that the answers are read from the original scene.

## Reproduce the numbers (CPU only)

The stored answers are included, so no GPU and no model weights are needed. Run from the root of the repository:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-lock.txt           # exact versions
export PYTHONPATH=$PWD
.venv/bin/python paper/spl/scripts/letter_numbers.py     # task, knockouts, patching, moved tags, over-updates, from the raw answers
.venv/bin/python paper/spl/scripts/letter_tests.py       # the tests behind these results
.venv/bin/python paper/prl/scripts/prl_numbers.py        # adds new layouts, answer formats and the pilot; pools all 94 tests (Holm)
.venv/bin/python paper/prl/scripts/recheck.py            # second implementation of 45 results
.venv/bin/python paper/prl/scripts/hand_check.py         # headline numbers by plain counting, with sample rows
```

`paper/prl/scripts/make_tables.py`, `make_supp_tables.py` and `make_figs.py` write the tables and figures from these values
(the figures need LaTeX). `verify.py` compares every number in the text with them. It needs `manuscript.tex` and
`supplement.tex`, which are not part of this repository.

## Where the data of each section are

| Section of the paper | Raw answers (`results/<model>/`) |
|---|---|
| 4.1 Errors are stale | `p1_labelled.jsonl`, `p8_paint.jsonl` |
| 4.2 Answers are read from the original scene | `p3c_knockout.jsonl`, `p3f_pointer.jsonl`, `p11_split.jsonl`, `p10_*.jsonl` |
| 4.3 The question acts as an address | `p12_address.jsonl` |
| 4.4 Moved tags; new layouts | `p23g_routes_conf.jsonl`; `p25_routes_conf.jsonl` with `data/clevr/p25_pairs.json` |
| 4.5 Over-updates | `esc_feature_conf.jsonl`, `esc_featctl_conf.jsonl`, `esc_p16_conf.jsonl` |
| 4.6 Answer format | `p22_conf.jsonl`, `p24_conf.jsonl` |
| 5 Pilot with a latent-reasoning model | `results/lvr-7b/esc_lvr_controls_pilot.jsonl` |

Each line is one scored item. The fields are explained in [results/README.md](results/README.md).

## Contents

| Folder | Content |
|---|---|
| `gridsim/` | Task, prompts, model harness with pinned model revisions, interventions, statistics |
| `experiments/` | One script per experiment (these need a GPU; one NVIDIA A100 40 GB was used) |
| `analysis/` | Analyses, decision rules, and validators that rebuild prompts and correct answers from the seeds |
| `results/` | All stored model answers, including pilots and experiments that the paper does not report |
| `data/clevr/` | Metadata of the selected CLEVR scenes (CC BY 4.0); images are not redistributed |
| `docs/PREREG.md` | The test log |
| `paper/prl/` | Scripts, numbers, tables and figures of the paper |
| `paper/spl/` | Number scripts that the scripts in `paper/prl/` build on |
| `tests/`, `tools/` | Unit tests; selection and download of scenes |

## The test log

[docs/PREREG.md](docs/PREREG.md) records each confirmatory test and its decision rule before the data of this test were
collected. It is an internal log, not an external registry, and it is copied here unchanged. Tests that failed are included.

This repository was made in December 2026 as a copy of the files that belong to the paper, so its own history does not show
when the entries were written. The commit times and commit ids named in the log are those of the
[development repository](https://github.com/Vasu-M007/LVR-WACV-WORKSHOP-2027). Some notes in the log, in `results/MANIFEST.json`
and in the folder READMEs also name files that exist only there.

## Earlier version

A longer version of this work was accepted as a poster at the workshop "Latent Visual Reasoning" at WACV 2027 and withdrawn
by the authors before publication. It has not been published.

## Authors' work and use of an AI tool

Vasu Mahajan, Saarthak Gupta, Vedant Krish Shanker and Arjun Kumar Tomar chose the research question, decided which studies
to pursue or drop, and directed the work. They checked the code, the results and the references, compared the headline
numbers with a separate count of the stored answers, and reviewed and edited the paper. They are responsible for every claim.
The paper lists the contribution of each author.

Under their direction, Claude Code (Anthropic), an AI coding assistant, was used to help plan the experiments, to write a
significant part of the code for the experiments, the analysis and the figures, and to run the experiments on the authors'
hardware. Section 3.5 of the paper, the declaration before its references, and the supplement describe the use of the tool.

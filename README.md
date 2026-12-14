# Aegis V1

Aegis is a local benchmarking tool for comparing small language models on short-answer tasks. It records candidate responses and latency, applies four scoring methods, and compares automated verdicts with human labels on a small reference set.

## What V1 includes

- A command-line runner for two Qwen2.5 models on a 20-question GSM8K sample, with overall and per-category summaries.
- A Streamlit dashboard with model and dataset selection, per-question scores, and charts for judge-assessed accuracy and response latency.
- JSON run artifacts, a rescoring script for saved responses, and read-only scripts for measuring agreement with human labels and inspecting judge disagreements.
- A five-question basic benchmark and a bundled GSM8K mathematics sample.

## Architecture and technology

| Layer | Files | Role |
| --- | --- | --- |
| Entry points | `main.py`, `app.py` | Run evaluations through the CLI or the Streamlit dashboard. The dashboard uses pandas to display per-question results. |
| Evaluation | `evaluator.py`, `metrics.py`, `judge.py` | Load benchmark JSON, call a candidate model, calculate string and NumPy cosine scores, and parse the judge verdict. |
| Model access | `model_client.py`, `embeddings.py` | Use Requests to call the local Ollama `/api/generate` and `/api/embed` endpoints. |
| Artifacts and analysis | `storage.py`, `rescore.py`, `validate_metrics.py`, `analyze_errors.py` | Save runs, rescore existing responses, measure agreement, and print disagreements. |
| Data preparation and tests | `prepare_dataset.py`, `test_evaluator.py`, `test_metrics.py` | Prepare the sample with Hugging Face Datasets and test the evaluator and metrics with pytest. |

## Installation and execution

Use Python 3.12 and run the commands from the project root. The release audit used Python 3.12.16 and Ollama 0.40.22. The Python manifest pins direct dependencies, including the packages needed for sample preparation and tests.

```sh
python -m venv .venv
```

Activate the environment with `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` in PowerShell. Then install the Python dependencies.

```sh
python -m pip install -r requirements.txt
```

Install Ollama and start its service at `http://localhost:11434`. Run `ollama serve` in a separate terminal if the service is stopped. Pull both candidate models and the embedding model. The judge uses `qwen2.5:1.5b`, so that model is required even when evaluating only `qwen2.5:0.5b`. [Ollama installation](https://ollama.com/download) · [Qwen2.5 tags](https://ollama.com/library/qwen2.5/tags) · [Nomic embeddings](https://ollama.com/library/nomic-embed-text)

```sh
ollama pull qwen2.5:0.5b
ollama pull qwen2.5:1.5b
ollama pull nomic-embed-text
ollama list
```

Run the CLI or dashboard.

```sh
python main.py
python -m streamlit run app.py
```

The CLI runs both models on GSM8K. The dashboard initially selects the basic benchmark and `qwen2.5:0.5b`. To compare the same setup across entry points, select **GSM8K Mathematics** and both models in the dashboard. Both write timestamped JSON files under `results/`. The dashboard displays the current session's evaluations.

Use the bundled datasets to run benchmarks without downloading from Hugging Face. Optional sample regeneration with `python prepare_dataset.py` fetches GSM8K and rewrites `data/gsm8k_benchmark.json`.

Review the archived annotations or run the tests without a running Ollama service.

```sh
python validate_metrics.py
python analyze_errors.py
python -m pytest
```

Run `python rescore.py` with Ollama running to add scores to saved responses without generating the candidate answers again. Rescored copies go to `rescored_results/`. Existing output files are skipped, including the two annotated archives. The save operation also refuses an existing path if two rescoring processes reach it concurrently. The release retains the annotated archives and selected source runs through explicit Git ignore exceptions. Add an exception when archiving any new annotations for Git.

## Evaluation methodology

The basic benchmark has five questions across mathematics, general knowledge, programming, and science. The bundled GSM8K benchmark uses 20 questions from the `main` configuration's test split, sampled after shuffling with seed 42. Aegis extracts the final answer after the `####` delimiter and asks for the final numerical answer.

Each candidate answer receives four scores.

| Score | Method |
| --- | --- |
| `exact_match` | Compares strings after trimming surrounding whitespace and converting to lowercase. |
| `normalized_match` | Lowercases both strings, removes punctuation, and collapses whitespace. |
| `semantic_similarity` | Computes cosine similarity between the candidate and reference answer embeddings. This is a continuous similarity score. |
| `llm_judge` | Asks Qwen2.5 1.5B to compare the question, expected answer, and candidate answer. The parser accepts `CORRECT` or `INCORRECT` after case and whitespace normalization and records any other output as an invalid verdict. |

For fresh runs, `correct` stores the judge verdict. **Judge-assessed accuracy** is the number of `CORRECT` verdicts divided by all evaluated questions. Invalid verdicts contribute to the denominator and are counted separately from incorrect verdicts. This score measures the judge's decisions. Independent factual verification would require a separate reference assessment. Average latency measures the wall-clock duration of the candidate HTTP request, including any model loading during the call. Embedding and judge requests run after that measurement.

## Experimental findings

### Human agreement on the basic benchmark

The archived [0.5B](rescored_results/qwen2.5_0.5b_20261213_011742_191966_rescored.json) and [1.5B](rescored_results/qwen2.5_1.5b_20261213_011800_041204_rescored.json) runs contain ten candidate responses, nine with human verdicts. The validation script compares each binary metric with `human_verified` and skips the unlabeled response. The archived `correct` field carries the earlier exact-match decision, so the comparison reads the rescored verdict from `scores.llm_judge`.

| Method | Agreements | Agreement rate |
| --- | ---: | ---: |
| Exact match | 5/9 | 55.6% |
| Normalized match | 5/9 | 55.6% |
| LLM judge | 8/9 | 88.9% |

The judge accepted “Delhi.” for the expected “New Delhi,” while the human annotation rejected it. The judge also agreed with the human labels on several correct answers wrapped in explanatory text that both string methods rejected.

### GSM8K judge-assessed runs

The following saved runs matched all 20 prompts and reference answers in the bundled sample. They used the recorded `qwen2.5:1.5b` judge. The sample has no archived human labels.

| Candidate | Earlier archived run | Later archived run |
| --- | ---: | ---: |
| `qwen2.5:0.5b` | [18/20 (90%)](results/qwen2.5_0.5b_20261214_194740_699475.json) | [16/20 (80%)](results/qwen2.5_0.5b_20261214_202427_634872.json) |
| `qwen2.5:1.5b` | [5/20 (25%)](results/qwen2.5_1.5b_20261214_195044_330098.json) | [8/20 (40%)](results/qwen2.5_1.5b_20261214_202738_278871.json) |

The verdict counts varied between runs. These four artifacts show how the configured judge scored the sample and provide limited evidence for comparing model performance.

## Known limitations

- The human agreement study covers nine labels, and the GSM8K results cover 20 questions. Both samples are too small to support broad reliability claims.
- Qwen2.5 1.5B judges its own model family, including its own model tag. Verdicts depend on judge behavior, formatting, and the precision of the prompt and reference answer.
- Punctuation removal can erase distinctions such as a minus sign. Embedding similarity measures closeness in vector space and can score text with different numerical or factual meanings as similar.
- Ollama may update the requested model tags over time. Run artifacts record model names, judge names, a timestamp, and a scoring label. Dataset identity, model digests, generation settings, and the Ollama version are absent from the artifacts.
- Paths are relative to the project root. A request failure can stop the CLI evaluation for the current and subsequent models. The dashboard catches failures per model and displays summaries for successful models. Its dataset is loaded before that error handling begins.

## Future development

Potential follow-up work includes a larger human-labeled evaluation set, deterministic numerical answer checks for math, a judge from a separate model family, and reproducible run metadata with dataset revisions, model digests, and generation settings.

## GSM8K attribution

The [bundled mathematics sample](data/gsm8k_benchmark.json) is adapted from GSM8K by Karl Cobbe et al. (2021), *Training Verifiers to Solve Math Word Problems*. Aegis appends an answer-format instruction and uses the reference solutions' final answers. Copyright © 2021 OpenAI. The upstream dataset uses the MIT License, reproduced with the sample. [Dataset card](https://huggingface.co/datasets/openai/gsm8k) · [Paper](https://arxiv.org/abs/2110.14168) · [Dataset license notice](data/GSM8K-LICENSE)

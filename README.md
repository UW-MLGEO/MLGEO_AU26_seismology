# MLGEO_AU26_seismology
This repository provides an end-to-end pipeline to acquire, clean, document, and partition a 3-component ground motion seismic dataset from the Pacific Northwest Seismic Network (PNSN). The dataset is formatted to satisfy rigorous benchmark specifications for machine learning workflows in geophysics and earth observation.

---

## Data Sources & Citations

- **Source Catalog:** Pacific Northwest Seismic Network (PNSN) / University of Washington Seismology Lab.
- **Data Access:** PNSN / IRIS Web Services & PNWML HDF5 event catalog.
- **License:** Creative Commons Attribution 4.0 International (CC-BY-4.0).
- **Citation:** Code and documentation preserved in `data/ai_ready/description.yml`.
- **Retrieval Date** 10/20/2026 from SeisBench

---

## Installing the Repository

This code will install and prepare the code to be run. 

Clone and prepare the repository:

```bash
git clone [https://github.com/UW-MLGEO/MLGEO_AU26_seismology.git](https://github.com/UW-MLGEO/MLGEO_AU26_seismology.git)
cd MLGEO_AU26_seismology
git pull
```

## Setting up the Environment

This project uses Pixi for environment and dependency management. 

```
# Install environment dependencies via Pixi and register Jupyter kernel
pixi install
pixi run python -m ipykernel install --user --name MLGEO_AU26_seismology --display-name "Python (Pixi MLGEO)"
```
Legacy setup via Conda can also be initialized using:

```
conda env create --file environment.yml
conda activate MLGEO_AU26_seismology
python -m ipykernel install --user --name MLGEO_AU26_seismology --display-name "Python (Pixi MLGEO)"
```

## Repository Structure

| Path | Purpose |
| :--- | :--- |
| `notebooks/` | Data download, cleaning, exploratory analysis, classical ML (`Model_Training_Assessment.ipynb`), and deep learning (`DL_1`–`DL_3`) notebooks |
| `scripts/` | CLI wrappers (`download_data.py`, `clean_data.py`), notebook runner (`run_notebook.py`), and environment smoke test (`smoke_test.py`) |
| `data/` | Staged local data directories (`raw/`, `clean/`, `ai_ready/`); raw HDF5/Parquet files are gitignored due to size (6.3 GB) |
| `results/dl/` | Saved 5-seed PyTorch model weights, test metrics, learning curves, and evaluation figures |
| `AI_logs/` | Agentic AI repository reviews (`final_repo_review.md`, `agent_eval.md`) and session documentation |


## Running the Code

To run the pipeline notebooks:
1. Open the desired notebook in VS Code or Jupyter
2. Select the Python (Pixi MLGEO) kernel
3. Run cells sequentially across the core workflow notebooks:
    - notebooks/Download_Data.ipynb
    - notebooks/data_cleaning.ipynb
    - notebooks/prepare_ai_ready_data.ipynb
    - notebooks/EDA.ipynb
    - notebooks/dimensionality_reduction.ipynb
    - the modeling notebooks, ending with notebooks/conclusions.ipynb (order and run times are in the Final Project section below)
4. Smoke Test
    - /scripts/smoke_test.py

The download and cleaning steps can also be run from the terminal. These scripts run the code in `Download_Data.ipynb` and `data_cleaning.ipynb`:

```
pixi run python scripts/download_data.py
pixi run python scripts/clean_data.py
```

## Final Project: Classical Machine Learning (CML)

The CML part of the project predicts earthquake magnitude (regression) from single-station PNSN recordings. The repository version for this submission is recorded in `VERSION.txt`.

### Reproducing the analyses

Run the data notebooks first (`Download_Data.ipynb` and `data_cleaning.ipynb`, see above), then run these notebooks top to bottom with the Python (Pixi MLGEO) kernel:

| Order | Notebook | What it does | Approx. run time* |
| :--- | :--- | :--- | :--- |
| 1 | `notebooks/Clustering_Analysis.ipynb` | PCA + K-means clustering of the waveforms, compared with magnitude | not timed |
| 2 | `notebooks/AutoML_Hyperparameter_Tuning.ipynb` | Mean baseline, then Ridge, Random Forest, Extra Trees, HistGradientBoosting and MLP compared and tuned with `RandomizedSearchCV` | ~20 min |
| 3 | `notebooks/Model_Training_Assessment.ipynb` | Feature extraction, cross-validation scheme comparison, model selection, learning curves, bootstrapping, bagging, subset/generality tests and the single test-set evaluation; writes `data/ai_ready/waveform_features.parquet` | ~10 min (longer the first time, while features are extracted) |
| 4 | `notebooks/Computational_Time_Analysis.ipynb` | Training/prediction timing, hyperparameter speed sweeps, time vs. accuracy, deployment estimates; Section 6 needs the feature file from notebook 3 | ~20 min |
| 5 | `notebooks/DL_1_Data_Prep.ipynb` | Preparing data for deep learning. | ~9 sec |
| 6 | `notebooks/DL_2_Model_Training.ipynb` | Mean baseline, then MLP, then CNN, then LSTM | ~2 hours | 
| 7 | `notebooks/DL_3_Evaluation.ipynb` | Evaluated all models on test set and final time analysis. | ~1 min | 
| 8 | `notebooks/conclusions.ipynb` | Refits the final model and plots test-set error by epicenter (interactive map), signal-to-noise ratio and magnitude; also times single-recording predictions. Reuses the feature file from notebook 3, and the map background needs internet access | ~1-5 min |


\*On a 6-core desktop CPU with 8 GB RAM. Close other notebooks while running notebook 4, since it measures wall-clock time.

### Key findings

- **The input window matters more than the model.** The first 300 samples (3 s) of each trace come before the P arrival (the earliest P pick is at sample 5,006), so models trained on that raw window barely beat the mean baseline. In `AutoML_Hyperparameter_Tuning.ipynb`, with a train-on-M < 2, test-on-M ≥ 2 split, the best model (Extra Trees) reached a test RMSE of 1.34, against 1.39 for the mean baseline.
- **Features measured around the P and S picks work much better.** `Model_Training_Assessment.ipynb` uses 23 features: amplitudes, coda duration, band powers, S-P time and channel type. With these, the selected HistGradientBoosting model reaches a test RMSE of **0.415** magnitude units per recording (R² 0.66) and 0.400 per event, against 0.716 for the mean baseline. The validation estimate (0.413) matched the test result.
- **The cross-validation scheme changes the reported score.** Random K-fold was about 10% optimistic (0.374 vs 0.413), mostly because of instrument changes over time. Blocked, event-grouped cross-validation gave an accurate estimate.
- **Bootstrapping and bagging.**
  - Resampling events instead of rows gives about 2x wider, more honest confidence intervals.
  - Bagging helps high-variance learners (deep trees: 0.571 → 0.424) and does nothing for Ridge, kNN or the MLP.
- **Remaining weak spots.**
  - Large (M ≥ 3) events are under-predicted.
  - Broadband (BH) channels, networks other than UW, and stations never seen in training have higher error.
  - Amplitudes are in raw counts, without instrument-response correction.
- **Computation is not the bottleneck.**
  - The final model trains in about 1 s and predicts in about 6 ms per recording, and the full catalog can be reprocessed in under a minute.
  - In real time, the main delay is waiting for data: the features need about 60 s of signal after the P arrival.

## Final Project: Deep Learning (DL)

The DL part predicts the same target (earthquake magnitude) on the same time-based test set as the CML part, using an MLP, a 1-D CNN and an LSTM.

### Reproducing the analyses

First run the data notebooks and `notebooks/Model_Training_Assessment.ipynb` (it writes `data/ai_ready/waveform_features.parquet`). Then run these notebooks top to bottom, in order:

| Order | Notebook | What it does | Approx. run time* |
| :--- | :--- | :--- | :--- |
| 1 | `notebooks/DL_1_Data_Prep.ipynb` | Time split, waveform windows around the P pick, scaling, LSTM envelopes, MLP features; writes `dl_inputs.npz`, `dl_meta.parquet` and `dl_config.json` to `data/ai_ready/` | ~1 min |
| 2 | `notebooks/DL_2_Model_Training.ipynb` | Three networks, hyperparameter search, learning curves, one failed run, ablation, physics-informed loss and 5 seeds per network | ~10 min on a GPU; estimated 2-3 hours on a CPU |
| 3 | `notebooks/DL_3_Evaluation.ipynb` | Comparison with HistGradientBoosting (HGB), M ≥ 3 and unseen stations, ensemble uncertainty, figures and compute cost | ~1 min |

\*On a 6-core desktop with 8 GB RAM and a GTX 1660 SUPER. `DL_2` uses a GPU if PyTorch finds one and the CPU otherwise. The Pixi and Conda environments above normally install a CPU-only PyTorch, so GPU training needs a CUDA build of PyTorch. Scores can differ slightly between CPU and GPU.

Weights, training logs and metrics are saved in `results/dl/`.

### Key findings

| Model | Test RMSE |
| :--- | ---: |
| MLP on the 23 CML features (5-seed ensemble) | 0.409 |
| HGB, trained on train + validation (the CML result) | 0.415 |
| HGB, trained on train only (same recordings as the networks) | 0.426 |
| 1-D CNN on the waveform (5-seed ensemble) | 0.483 |
| LSTM on the envelope (5-seed ensemble) | 0.541 |
| Always guessing the training mean | 0.717 |

- **The MLP and the CML model are tied.** The MLP is slightly better when both learn from the same recordings, but the difference from the 0.415 CML result is within the bootstrap range.
- **Features beat raw waveforms here.** The CNN and LSTM see only 30 s after the P arrival, while the features also use later signal and the S pick.
- **Weak spots.** Every model underestimates M ≥ 3 events (49 test recordings from 12 events) and has higher error at unseen stations.
- **Labels to check.** The 115 test recordings cataloged as exactly M 0.0 cause 32% of the MLP's squared error. Some may be missing magnitudes, which is not confirmed.

The code and draft text in the DL notebooks were written with Claude Code; see the disclosure at the end of `DL_3_Evaluation.ipynb`.

## Favorite Earth Science Topics:

- Volcanology
- Seismology

# AI Agent Repository Evaluation Report

## Evaluation Matrix

| Criterion | Score | Evidence Quoted | Notes / Missing Elements |
| :--- | :---: | :--- | :--- |
| **1.1 Environment and setup** | 5.0 / 5 | `README.md` (lines 28–43), `pixi.toml` (lines 8, 11–24), `pixi.lock`, `environment.yml` (lines 1–19) | Pixi and Conda environments declared with lockfile; `pixi run smoke` passed. Minor README copy-paste issues (nested Markdown link in clone command; missing `pixi run smoke` command). |
| **1.2 Run instructions and sequence** | 4.0 / 5 | `README.md` (lines 45–56, 71–84, 109–117), `notebooks/DL_1_Data_Prep.ipynb` (lines 21–23), `scripts/run_notebook.py` (lines 9–22) | Clear notebook run order tables and CLI wrappers for download/cleaning; lacks a single end-to-end `pixi` pipeline target across all 13 notebooks. |
| **1.3 Data access and provenance** | 3.5 / 5 | `data/ai_ready/description.yml` (lines 1–39), `notebooks/Download_Data.ipynb` (lines 93–113), `data/clean/DATASET_SUMMARY.md` (lines 7–9) | PNSN/UW provenance, CC-BY-4.0 license, and automated Drive download script present; raw 6.3 GB HDF5 is gitignored and lacks SHA-256 checksum verification. |
| **1.4 Complete notebooks and scripts** | 3.5 / 5 | `notebooks/Model_Training_Assessment.ipynb` (lines 176–182, 409–421), `notebooks/DL_1_Data_Prep.ipynb` (lines 596–604), `notebooks/DL_2_Model_Training.ipynb` (lines 2309–2323) | Full classical and deep-learning pipelines with cached intermediate artifacts and saved 5-seed weights; earlier EDA/prep notebooks rely on manual execution order without an automated dependency graph. |
| **1.5 Reproducible outputs** | 4.0 / 5 | `results/dl/`, `notebooks/DL_2_Model_Training.ipynb` (lines 2309–2325), `notebooks/DL_3_Evaluation.ipynb` (lines 1089–1093) | Seeded multi-seed weights, CSV/JSON metrics, learning curves, evaluation plots, and hardware metadata saved; lacks a single run manifest tying commit hashes to output files. |
| **2.1 Clear folder structure** | 5.0 / 5 | `notebooks/`, `scripts/`, `data/` (`raw/`, `clean/`, `ai_ready/`), `results/dl/`, `AI_logs/` | Clean separation of code, staged datasets, model outputs, and AI audit logs; README lacked a concise top-level directory map. |
| **2.2 Intuitive file and folder names** | 4.0 / 5 | `notebooks/DL_1_Data_Prep.ipynb`, `notebooks/DL_2_Model_Training.ipynb`, `notebooks/DL_3_Evaluation.ipynb`, `results/dl/` | Sequential DL notebooks and output filenames clearly reflect workflow order; minor casing inconsistency between earlier lowercase notebooks (`data_cleaning.ipynb`) and later title-case notebooks. |
| **2.3 Clear README overview** | 3.0 / 5 | `README.md` (lines 1–12, 71–137), `AI_logs/README.md` (lines 11–16) | Thorough setup, run-order tables, and modeling findings; lacked a short repository map and still contained the Phase 1 dataset-only evaluation report. |
| **3.1 README project and setup docs** | 4.5 / 5 | `README.md` (lines 1–12, 28–43, 71–137), `pixi.toml` (lines 11–24), `environment.yml` (lines 5–19) | Explains scientific objective, data source, dependencies, runtimes, and hardware caveats; could add Pixi installation link and explicit 6.3 GB disk requirement. |
| **3.2 Code and notebook commentary** | 3.5 / 5 | `notebooks/DL_1_Data_Prep.ipynb` (lines 7–23), `notebooks/Model_Training_Assessment.ipynb` (lines 126–181), `scripts/run_notebook.py` (lines 1–18) | Detailed section headers and geophysical rationale in `Model_Training_Assessment.ipynb` and `DL_1`–`DL_3`; earlier Phase 1 notebooks have sparse Markdown commentary. |
| **3.3 Functions have docstrings** | 2.0 / 5 | `scripts/run_notebook.py` (lines 9–10), `notebooks/DL_2_Model_Training.ipynb` (lines 591–594), `notebooks/Model_Training_Assessment.ipynb` (line 126) | Module docstrings present in CLI scripts and `set_seed`; core notebook helper functions (`trace_features`, `bootstrap_metrics`, `make_time_split`, `cut_window`) lack formal docstrings. |

## Lowest Scores / Author Recommendations
1. **3.3 Function Docstrings (2.0 / 5):** Add Google- or NumPy-style docstrings specifying inputs, shapes, and units to core helper functions (`trace_features`, `bootstrap_metrics`, `make_time_split`, `cut_window`, and `run_smoke_test`).
2. **2.3 README Overview & Discoverability (3.0 / 5):** Add a concise repository directory map at the top of `README.md`, fix the Markdown-formatted `git clone` link in the setup block, and replace the Phase 1 dataset evaluation with this full-repository review.
3. **1.3 & 1.4 End-to-End Automation and Checksums (3.5 / 5):** Add SHA-256 checksum verification to `scripts/download_data.py` for the 6.3 GB `waveforms.hdf5` file and define staged `pixi` tasks (`download`, `clean`, `cml`, `dl`) so the full workflow can be triggered from the CLI.

## AI Agent Critique & AI-Use Disclosure

### AI Tools & Usage Disclosure
- **Tools Used:** Claude Code (Anthropic), GitHub Copilot (VS Code Agent Mode), and Gemini.
- **Tasks Automated:** Initial notebook scaffolding and PyTorch training/evaluation boilerplate (`DL_1`–`DL_3`), vectorized event-grouped bootstrap and CPU inference latency benchmarking helpers, independent repository rubric auditing (`AI_logs/final_repo_review.md`), and README/report formatting.
- **Verification Performed:** All generated code was executed locally in our WSL2 Pixi environment; data splits were verified with hard `assert` statements enforcing disjoint `event_id` sets and strict chronological boundaries; P/S waveform window indices were checked against catalog pick metadata; saved multi-seed PyTorch checkpoints were reloaded in evaluation mode to confirm numerical parity; and all final README and report metrics were cross-audited directly against executed notebook outputs.

### Critique of Agent Evaluation Report
The full unedited agent evaluation report is saved in `AI_logs/final_repo_review.md` (with the earlier Phase 1 dataset readiness report preserved in `AI_logs/agent_eval.md`).

Upon auditing the agent's evaluation, the agent claimed in Section 1.2 that `notebooks/DL_1_Data_Prep.ipynb` explicitly requires `notebooks/Model_Training_Assessment.ipynb` to generate features first, and warned that later notebooks depend on untracked prerequisite artifacts from earlier notebooks. This claim is factually incorrect. By directly inspecting the data-loading and feature-extraction cells in `DL_1_Data_Prep.ipynb`, we verified that `DL_1` is completely self-contained: it reads directly from `data/clean/metadata_clean.parquet` and `data/raw/waveforms.hdf5`, computes its own waveform tensors and summary features, and saves them to `data/ai_ready/dl_prep/`. The only link to `Model_Training_Assessment.ipynb` is that `DL_3_Evaluation.ipynb` uses the tuned classical hyperparameters reported in `Model_Training_Assessment.ipynb` when refitting classical baselines (`Ridge`, `kNN`, `Random Forest`, and `HistGradientBoosting`) for side-by-side comparison.

In addition, the agent omitted our primary scientific reproducibility safeguard in Sections 1.4 and 1.5. While the review focused heavily on software-engineering wrappers (`pixi` tasks, SHA-256 checksums, and docstrings), it failed to note that both `Model_Training_Assessment.ipynb` and `DL_1_Data_Prep.ipynb` explicitly audit and reject the legacy `data/ai_ready/partitions.parquet` split—which leaked 1,230 shared earthquake events across train and test—and enforce hard assertions guaranteeing zero `event_id` overlap and strict temporal separation (`2002–May 8, 2007` development vs. `May 9, 2007–2008` test). Finally, the agent accurately identified that `README.md` lacked a top-level repository map and still displayed the Phase 1 dataset-only evaluation matrix, both of which were corrected in this update.


## Reflections and Future Directions

1. What did you learn from this exercise?
I learned how earth science domain constraints dictate machine learning pipeline design. In notebooks/prepare_ai_ready_data.ipynb , partitioning data by station ID rather than random row splitting prevents models from memorizing specific site responses and subsurface path features, ensuring true evaluation on unseen geographic location.

2. What did you learn from interacting with agents or chatbots?
I asked the assistant to generate EDA scripts, PCA dimensionality reduction routines, and rubric score tables. The tool excelled at syntax generation and data formatting, however, it struggled with directory nesting. Duplicate data/ai_ready/data/ai_ready/ paths were created and a score of 2 on criteria B3 was given without verifying wheteher instrumental noise models actually existed  in the repository. I discovered this by inspecting the filesystem and reading the code line by line.

3. What would you suggest to improve this assignment so it meets its learning goals?
I recommend providing explicit guidelines early on regarding how raw HDF5 binary data interacts with tabular Parquet metadata would reduce initial pathing and datatype confusion.


## Licensing

We chose to use the MIT license due to how it allows others to replicate, edit, and duplicate our work with few restrictions. 


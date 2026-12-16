# Independent Repository Review

**Repository:** UW-MLGEO/MLGEO_AU26_seismology  
**Review date:** 2026-12-16  
**Scope:** `README.md`, `pixi.toml`, `environment.yml`, `notebooks/`, `scripts/`, `data/`, `results/`, and `AI_logs/`  
**Rubric weights:** Reproducibility 25%, Organization & Structure 15%, Documentation 15%  
**Scoring scale:** 5 = complete, 4 = strong with minor gaps, 3 = partially complete, 2 = substantial gaps, 1 = mostly absent.

## Executive Summary

| Criterion | Weighted score | Main assessment |
|---|---:|---|
| Reproducibility | 19.5 / 25 | Strong environment and data pipeline support, but the repository lacks a single end-to-end run target and complete fresh-clone verification |
| Organization & Structure | 12.0 / 15 | Clear domain-oriented folders and mostly clear names; the README lacks an explicit repository map |
| Documentation | 10.0 / 15 | README and several DL/classical notebooks are well described; many notebook functions lack docstrings and several notebooks have little prose |
| **Total for the three rubric criteria** | **41.5 / 55** | **Good foundation, with reproducibility and documentation gaps as the main issues** |

## Review Method

I checked repository structure and tracked files, read setup/data manifests and scripts, parsed every notebook's cell structure, and ran the repository smoke task plus the download and cleaning entry points. The smoke test passed. The download script skipped both existing raw files; I did not transfer the 6.3 GB file again. The cleaning script reran successfully and produced the existing clean metadata and summary.

---

## 1. Reproducibility — 19.5 / 25

### 1.1 Environment and setup — 5.0 / 5

**Strengths**
- The README gives both Pixi and Conda setup commands, including kernel registration: [README.md lines 28-43](/home/collin/MLGEO_AU26_seismology/README.md:28).
- [pixi.toml lines 11-24](/home/collin/MLGEO_AU26_seismology/pixi.toml:11) declares the Python packages, and [pixi.lock](/home/collin/MLGEO_AU26_seismology/pixi.lock) provides a resolved environment.
- [environment.yml lines 1-19](/home/collin/MLGEO_AU26_seismology/environment.yml:1) supplies a Conda/Python 3.13 alternative with matching package ranges.
- A smoke task is declared in [pixi.toml line 8](/home/collin/MLGEO_AU26_seismology/pixi.toml:8). I ran `pixi run smoke`, and it passed, including a model forward pass.

**Omissions / issues**
- The README smoke-test instruction is incomplete: [README.md line 57-58](/home/collin/MLGEO_AU26_seismology/README.md:57) says `/scripts/smoke_test.py` rather than showing the declared `pixi run smoke` command.
- The clone block in [README.md lines 22-26](/home/collin/MLGEO_AU26_seismology/README.md:22) places a Markdown-style link inside a shell code block, which may be copied literally and fail.

**Sub-item score:** 5.0 / 5.

### 1.2 Run instructions and complete analysis sequence — 4.0 / 5

**Strengths**
- The README gives a core notebook sequence: [README.md lines 45-56](/home/collin/MLGEO_AU26_seismology/README.md:45).
- The final classical and deep-learning orders are explicit in two tables: [README.md lines 71-84](/home/collin/MLGEO_AU26_seismology/README.md:71) and [README.md lines 109-117](/home/collin/MLGEO_AU26_seismology/README.md:109).
- The DL workflow itself states its dependency chain in [notebooks/DL_1_Data_Prep.ipynb lines 21-23](/home/collin/MLGEO_AU26_seismology/notebooks/DL_1_Data_Prep.ipynb:21).
- Terminal wrappers exist for download and cleaning in [scripts/download_data.py lines 1-10](/home/collin/MLGEO_AU26_seismology/scripts/download_data.py:1) and [scripts/clean_data.py lines 1-10](/home/collin/MLGEO_AU26_seismology/scripts/clean_data.py:1).
- [scripts/run_notebook.py lines 9-22](/home/collin/MLGEO_AU26_seismology/scripts/run_notebook.py:9) provides a reusable notebook runner that shares one namespace across code cells.

**Omissions / issues**
- There is no one-command `pixi` task that runs the whole or staged pipeline; a reader must manually execute 13 notebooks and later notebooks also have untracked/prerequisite generated data.
- The README's combined “modeling notebooks” language can obscure the exact prerequisite order: for example, DL 1 explicitly requires `Model_Training_Assessment.ipynb` to create features, at [notebooks/DL_1_Data_Prep.ipynb line 21](/home/collin/MLGEO_AU26_seismology/notebooks/DL_1_Data_Prep.ipynb:21).
- `pixi run python scripts/download_data.py` and `pixi run python scripts/clean_data.py` were validated in this environment, but the multi-hour/full-training workflow was not. Saved outputs exist but do not replace a clean-machine end-to-end run.

**Sub-item score:** 4.0 / 5.

### 1.3 Data access and provenance — 3.5 / 5

**Strengths**
- `description.yml` documents PNSN/UW provenance, CC-BY-4.0 licensing, label source, missing-data policy, units, and array shape: [data/ai_ready/description.yml lines 1-39](/home/collin/MLGEO_AU26_seismology/data/ai_ready/description.yml:1).
- The download notebook has direct Google Drive URLs and skips existing files: [notebooks/Download_Data.ipynb lines 93-113](/home/collin/MLGEO_AU26_seismology/notebooks/Download_Data.ipynb:93).
- The cleaning script overwrites clean outputs and was successfully rerun; its behavior is documented in [scripts/clean_data.py lines 1-5](/home/collin/MLGEO_AU26_seismology/scripts/clean_data.py:1).
- Raw and clean layout is described in [data/clean/DATASET_SUMMARY.md lines 7-9](/home/collin/MLGEO_AU26_seismology/data/clean/DATASET_SUMMARY.md:7).

**Omissions / issues**
- The README cites PNSN/IRIS/PNWML but does not give a stable public download page or checksum: [README.md lines 6-12](/home/collin/MLGEO_AU26_seismology/README.md:6).
- The download flow relies on Google Drive file IDs and has no fresh-download verification or SHA-256 hashes.
- The 6.3 GB raw HDF5 and raw/clean metadata are not tracked in Git. The repository's `.gitignore` ignores `data/`, [`.gitignore` lines 5-7](/home/collin/MLGEO_AU26_seismology/.gitignore:5); reproducibility therefore depends on successful transfer and the local script.
- The cleaning summary is a single final-state summary and does not preserve per-rule drop counts or a cleaning log.

**Sub-item score:** 3.5 / 5.

### 1.4 All notebooks/scripts needed to recreate analysis — 3.5 / 5

**Strengths**
- Thirteen notebooks cover download, cleaning, AI-ready preparation, EDA, dimensionality reduction, CML, DL, timing, and conclusions.
- Feature extraction writes a cached Parquet file in [notebooks/Model_Training_Assessment.ipynb lines 176-182](/home/collin/MLGEO_AU26_seismology/notebooks/Model_Training_Assessment.ipynb:176).
- DL 1 saves the inputs and metadata in [notebooks/DL_1_Data_Prep.ipynb lines 596-604](/home/collin/MLGEO_AU26_seismology/notebooks/DL_1_Data_Prep.ipynb:596).
- The split seed and cross-validation choices are explicit in [notebooks/prepare_ai_ready_data.ipynb line 156-184](/home/collin/MLGEO_AU26_seismology/notebooks/prepare_ai_ready_data.ipynb:156) and [notebooks/Model_Training_Assessment.ipynb lines 409-421](/home/collin/MLGEO_AU26_seismology/notebooks/Model_Training_Assessment.ipynb:409).
- DL training saves five seeds and per-run products in [notebooks/DL_2_Model_Training.ipynb lines 2309-2323](/home/collin/MLGEO_AU26_seismology/notebooks/DL_2_Model_Training.ipynb:2309).

**Omissions / issues**
- Several notebooks are not self-contained: 3 have only one code cell or rely on hidden prerequisite state, for example `EDA.ipynb`, `dimensionality_reduction.ipynb`, and `prepare_ai_ready_data.ipynb`.
- There is no automated notebook test or dependency graph. The runner executes code cells literally, with no environment/checkpoint validation or clear failure if a prerequisite file is missing.
- The README's CML table includes DL 1-3 under “CML” order, although DL has a separate run order later; this is confusing for first-time users.
- The repository does not provide a script to regenerate every classical figure/table; only download and cleaning have wrappers.

**Sub-item score:** 3.5 / 5.

### 1.5 Reproducible outputs — 4.0 / 5

**Strengths**
- Seeded DL runs are visible and produce weights, metrics, predictions, learning curves, and an evaluation figure, at [notebooks/DL_2_Model_Training.ipynb lines 2309-2323](/home/collin/MLGEO_AU26_seismology/notebooks/DL_2_Model_Training.ipynb:2309) and [notebooks/DL_3_Evaluation.ipynb lines 1089-1093](/home/collin/MLGEO_AU26_seismology/notebooks/DL_3_Evaluation.ipynb:1089).
- `results/dl/` contains 16 CSV/JSON/PNG artifacts plus five seeds for each of three network families.
- Multiple classical and DL notebooks have saved execution output, so key results can be inspected without rerunning expensive analyses.
- Hardware and compute context is explicitly captured in the DL notebook at [notebooks/DL_2_Model_Training.ipynb lines 2320-2325](/home/collin/MLGEO_AU26_seismology/notebooks/DL_2_Model_Training.ipynb:2320).

**Omissions / issues**
- CPU/GPU and timing differences are acknowledged in [README.md line 119](/home/collin/MLGEO_AU26_seismology/README.md:119), but there is no exact rerun comparison, tolerance policy, or machine-profile requirements.
- There is no run manifest linking input file hashes, package versions, notebook commit, outputs, and result timestamps.
- Some final README numeric claims may depend on a particular hardware/run, for example the prediction timing in [README.md lines 101-103](/home/collin/MLGEO_AU26_seismology/README.md:101); the AI log itself flags timing uncertainty.
- `.gitignore` ignores CSV files except for `results/dl/*.csv`; generated classical outputs are not clearly managed or identified.

**Sub-item score:** 4.0 / 5.

**Reproducibility weighted result:** `(5.0 + 4.0 + 3.5 + 3.5 + 4.0) / 25 * 25 = 19.5 / 25`.

---

## 2. Organization & Structure — 12.0 / 15

### 2.1 Clear folder structure — 5.0 / 5

**Strengths**
- Data, notebooks, scripts, results, and AI logs are separated into intuitive top-level folders.
- Data is staged as `raw/`, `clean/`, and `ai_ready/`, and DL artifacts are contained in `results/dl/`.
- Scripts and results are easy to locate; only executable source and environment config remain at the repository root.

**Omissions / issues**
- A local `.pixi/` environment directory is present but ignored; it is not project source and should not be treated as deliverable content.
- The root contains many README/final-project-level documents; an explicit repository map would reduce search effort.

**Sub-item score:** 5.0 / 5.

### 2.2 Intuitive file and folder names — 4.0 / 5

**Strengths**
- Notebook names mostly describe order and purpose (`DL_1_Data_Prep`, `DL_2_Model_Training`, `DL_3_Evaluation`) and script names match actions.
- `data/raw`, `data/clean`, `data/ai_ready`, and `results/dl` names accurately describe contents.
- DL output names are descriptive, including `weights/`, `test_metrics.csv`, and `learning_curves.csv`.

**Omissions / issues**
- Lowercase/case inconsistencies include `conclusions.ipynb`, `data_cleaning.ipynb`, `prepare_ai_ready_data.ipynb`, and uppercase/lowercase project names. The names remain understandable, but a consistent convention is absent.
- `AI_logs/agent_eval.md` is useful but is not named as a dated session log and conflicts with the naming guidance in [AI_logs/README.md lines 11-16](/home/collin/MLGEO_AU26_seismology/AI_logs/README.md:11).
- `scripts/__pycache__/run_notebook.cpython-313.pyc` is a generated cache in the working tree; the related `.gitignore` rule should keep it out, and the repository should not preserve it as source.

**Sub-item score:** 4.0 / 5.

### 2.3 Clear README overview and discoverability — 3.0 / 5

**Strengths**
- The README clearly explains project purpose and data source at [README.md lines 1-12](/home/collin/MLGEO_AU26_seismology/README.md:1).
- Setup and execution are given with separate sections and ordered tables.
- The README identifies DL result location at [README.md line 121](/home/collin/MLGEO_AU26_seismology/README.md:121).

**Omissions / issues**
- There is no concise repository tree or table mapping folders to their purpose.
- The README is very large and interleaves setup, CML findings, DL findings, and an unrelated dataset evaluation report. This makes a short start-here overview difficult to find.
- AI log discovery is delegated to `AI_logs/README.md`, but the main README does not link to that index or to the AI disclosure policy.

**Sub-item score:** 3.0 / 5.

**Organization weighted result:** `(5.0 + 4.0 + 3.0) / 15 * 15 = 12.0 / 15`.

---

## 3. Documentation — 10.0 / 15

### 3.1 README explains project, dependencies, and setup — 4.5 / 5

**Strengths**
- Project purpose, PNSN data source, license, and retrieval source are stated in [README.md lines 1-12](/home/collin/MLGEO_AU26_seismology/README.md:1).
- Both environment systems and kernel setup are documented at [README.md lines 28-43](/home/collin/MLGEO_AU26_seismology/README.md:28).
- Dependencies are declared concretely in [pixi.toml lines 11-24](/home/collin/MLGEO_AU26_seismology/pixi.toml:11) and [environment.yml lines 5-19](/home/collin/MLGEO_AU26_seismology/environment.yml:5).
- Run order, expected run time, data prerequisites, hardware caveats, and key findings are described in [README.md lines 71-137](/home/collin/MLGEO_AU26_seismology/README.md:71).

**Omissions / issues**
- Pixi installation itself is assumed rather than linked; for example, no link or OS-specific install command for Pixi is provided.
- Setup does not document disk requirements for the 6.3 GB HDF5 file or GPU/CUDA requirements beyond a brief DL note.
- The README clone command needs correction as noted above.
- The AI disclosure/discoverability is added to `AI_logs/`, but setup/run documentation does not explain that folder from the main overview.

**Sub-item score:** 4.5 / 5.

### 3.2 Code and notebooks have clear comments/key-section explanations — 3.5 / 5

**Strengths**
- The DL notebooks use extensive section headings and explanatory Markdown, for example [DL_1_Data_Prep.ipynb lines 7-23](/home/collin/MLGEO_AU26_seismology/notebooks/DL_1_Data_Prep.ipynb:7).
- DL 2 has Step 1-12 headings, and the network/training code includes comments near architecture and seed setup.
- The classical feature notebook explains key feature extraction and CV choices in [notebooks/Model_Training_Assessment.ipynb lines 126-181](/home/collin/MLGEO_AU26_seismology/notebooks/Model_Training_Assessment.ipynb:126).
- Script comments and module docstrings explain wrapping behavior in [scripts/run_notebook.py lines 1-18](/home/collin/MLGEO_AU26_seismology/scripts/run_notebook.py:1).

**Omissions / issues**
- `Download_Data.ipynb`, `data_cleaning.ipynb`, `EDA.ipynb`, `dimensionality_reduction.ipynb`, and `prepare_ai_ready_data.ipynb` have little or no Markdown commentary, although the code can be technically clear.
- Many notebook functions, such as `trace_features` and `group_variance_share` in [notebooks/Model_Training_Assessment.ipynb lines 126-238](/home/collin/MLGEO_AU26_seismology/notebooks/Model_Training_Assessment.ipynb:126), have inline logic but no explanatory docstring or algorithm rationale.
- The smoke test has numbered comments but only a short overview; [scripts/smoke_test.py lines 18-40](/home/collin/MLGEO_AU26_seismology/scripts/smoke_test.py:18) has no docstring describing scope or intended use.

**Sub-item score:** 3.5 / 5.

### 3.3 Functions have docstrings — 2.0 / 5

**Strengths**
- `run_notebook` has a concise docstring: [scripts/run_notebook.py lines 9-10](/home/collin/MLGEO_AU26_seismology/scripts/run_notebook.py:9).
- `set_seed` has a useful repeatability docstring: [notebooks/DL_2_Model_Training.ipynb lines 591-594](/home/collin/MLGEO_AU26_seismology/notebooks/DL_2_Model_Training.ipynb:591).
- Download and cleaning scripts have module-level usage documentation.

**Omissions / issues**
- `run_smoke_test` has no docstring, and `SeismicConvNet1D.forward` has no docstring: [scripts/smoke_test.py lines 6-18](/home/collin/MLGEO_AU26_seismology/scripts/smoke_test.py:6).
- Notebook functions used for core analysis, including `trace_features`, `bootstrap_metrics`, `cv_rmse`, `make_time_split`, `cut_window`, `standardize`, and `log_envelope`, have no docstrings. Representative locations are [notebooks/Model_Training_Assessment.ipynb line 126](/home/collin/MLGEO_AU26_seismology/notebooks/Model_Training_Assessment.ipynb:126) and [notebooks/DL_1_Data_Prep.ipynb line 107](/home/collin/MLGEO_AU26_seismology/notebooks/DL_1_Data_Prep.ipynb:107).
- Function documentation is especially inconsistent across the classical and timing notebooks.

**Sub-item score:** 2.0 / 5.

**Documentation weighted result:** `(4.5 + 3.5 + 2.0) / 15 * 15 = 10.0 / 15`.

---

## Strengths Summary

1. The repository has a real Pixi environment and lock file, plus a synchronized Conda fallback.
2. It has a working download wrapper, cleaning wrapper, smoke test, and reusable notebook runner.
3. Data and model behavior are organized into staged folders and a clear data manifest.
4. The README provides extensive setup, run order, findings, and caveats.
5. The main DL pipeline has seeded runs, saved weights, tables, plots, and hardware metadata.
6. AI use and existing repository adjustments are disclosed in `AI_logs/`.

## Omissions and Reproducibility Risks

1. **No verified fresh-clone full rerun:** a 6.3 GB download was not redownloaded, and the two-hour CPU DL estimate was not executed from a clean state.
2. **No single pipeline entry point:** 13 notebooks plus CML/DL dependencies require manual sequencing.
3. **No dataset checksums or transfer validation:** download URLs are Google file IDs with no hashes or versioned manifest.
4. **Raw/clean files are outside normal Git tracking:** `.gitignore` ignores `data/`, so a clone's data state depends on rerunning downloads.
5. **No generated-output manifest:** run input commit, hashes, seed, package versions, and environment are not tied together in one machine-readable file.
6. **Mixed or missing notebook narrative:** some core notebooks are code-only or have sparse Markdown explanations.
7. **Weak function documentation:** most notebook functions lack docstrings and several notebook-side APIs do not describe inputs/outputs.

## Prioritized Recommendations

1. **High — Add staged end-to-end Pixi tasks.** Implement tasks for `download`, `clean`, `prepare`, `cml`, `dl`, and `all`, with clear prerequisite paths and a single README command for smoke/reproduction.
2. **High — Add data integrity and provenance.** Pin a versioned data release, record SHA-256 hashes and 6.3 GB size, document stable source URLs, and validate downloaded HDF5/CSV against the manifest.
3. **High — Add a clean-clone verification workflow.** Execute all stages in a disposable environment or CI test subset, capture notebook/command failures, and report exact hardware/CPU/GPU caveats.
4. **Medium — Add an output/run manifest.** Generate JSON or CSV containing repository commit, Pixi lock hash, input hashes, seeds, notebook names, runtime, package versions, output paths, and command exit status.
5. **Medium — Add a repository map to the README.** Include a short table for `notebooks/`, `scripts/`, `data/`, `results/`, and `AI_logs/`, and put setup/run/finding sections before the full report.
6. **Medium — Improve notebook documentation.** Add Markdown introductions and step summaries to `EDA`, `dimensionality_reduction`, `prepare_ai_ready_data`, `Download_Data`, and `data_cleaning`, including required inputs and outputs.
7. **Medium — Add docstrings to core functions.** Start with `trace_features`, `metrics`, `bootstrap_metrics`, `make_time_split`, `cut_window`, `standardize`, `log_envelope`, `run_smoke_test`, and timing helpers.
8. **Low — Fix README copyability.** Replace the nested clone Markdown link with a plain URL, document the `pixi run smoke` command, add Pixi installation guidance and approximate disk/GPU requirements.
9. **Low — Standardize naming and AI-log structure.** Rename mixed-case notebook files only where backward compatibility permits, and add an index entry for `final_repo_review.md` without modifying `agent_eval.md`.

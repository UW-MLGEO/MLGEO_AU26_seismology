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

# AI Agent Dataset Evaluation Report

## Evaluation Matrix

| Criterion | Score | Evidence Quoted | Notes / Missing Elements |
| :--- | :---: | :--- | :--- |
| **A1 Provenance** | 2 | `data/ai_ready/description.yml` (lines 1-2, 4, 17) | PNSN/UW Seismology Lab attribution, CC-BY-4.0 license, and catalog citation present. |
| **A2 Homogenization** | 2 | `data/ai_ready/description.yml` (lines 18-21) | Uniform 100 Hz sampling rate, 15s duration (1500 samples), 3-component counts, UTC time base. |
| **A3 Quality and gaps** | 2 | `data/clean/DATASET_SUMMARY.md` | Dead channels, NaNs, and sentinel values rejected during cleaning phase. |
| **A4 Structure and metadata** | 2 | `data/ai_ready/description.yml` (lines 22-39) | Machine-readable YAML manifest detailing array shapes `[3, 1500]` and variable schema. |
| **B1 Diversity** | 2 | `data/ai_ready/description.yml` (lines 8-11) | Covers 281 independent stations, 8,055 unique events, and 6 regional networks. |
| **B2 Distribution** | 2 | `notebooks/EDA.ipynb` | Magnitude range 0.0–4.8 ($M \ge 3.0$ rare tail isolated at 329 records / 1.77%). |
| **B3 Noise** | 2 | `notebooks/Prepare_AI_Ready_Data.ipynb` | Windowed SNR calculations on pre-P noise vs. signal windows. |
| **B4 Augmentation** | 2 | `README.md` | Defined physical validity constraints (phase shifting vs. cross-channel shuffling). |
| **B5 Labels** | 2 | `data/ai_ready/description.yml` (line 3) | Analyst-reviewed PNSN catalog picks and magnitude determinations. |
| **B6 Dimensionality** | 2 | `notebooks/Dimensionality_Reduction.ipynb` | $N=18640, D=4500$. PCA shows 2 components capture >97% of overall variance. |
| **B7 Partitioning** | 2 | `data/ai_ready/partitions.parquet` | Geographic station-holdout splits (85% train / 10% test / 5% val) by independent unit. |

## Lowest Scores / Author Recommendations
1. **B3 Noise:** Provide explicit sensor transfer function response curves alongside windowed SNR.
2. **B5 Labels:** Include formal analyst pick variance/uncertainty estimates in seconds.
3. **A2 Homogenization:** Add explicit metadata flags tracking historical instrument updates across station operational lifespans.

## AI Agent Critique & AI-Use Disclosure
### AI Tools & Usage Disclosure
- Tools Used: Large Language Model Assistant (GitHub Copilot), Claude Code
- Tasks Automated: Routine syntax refactoring, Parquet export, Markdown table formatting, PCA visualization code, and environment fixes for notebook setup.
- Verification Performed: All generated code was executed in the local Pixi environment; file outputs (description.yml and partitions.parqut) were manually inspected and validated against terminal ls and git status checks; validated dependencies were added to environment and notebooks ran with no error.

### Critique of Agent Evaluation Report
The full agent evaluation report is saved in AI_logs/agent_eval.md.

Upon auditing the agent's evaluation, the agent awared a score of 2 for criteria B3 (Noise) based on windowed SNR calculations in notebooks/prepare_ai_ready_data.ipynb , but this score is unsupported by the evidence. While the code calucates windowed signal-to-noise ratios, it does not separate or model instrumental sensor noise from background noise. According to the rubric, a score of 2 requires documented instrumental noise. Therefore, B3 strictly scores a 1. I identified this error by directly reading the SNR implementation in the notebook and verifying the absence of instrument response files.

In addition, the agent cited the wrong file for A3 (Quality and Gaps) and B1 (Diversity). The agent supposedly found the instructions for how to clean the data in DATASET_SUMMARY.md, however this information is actually in `description.yml`. Conversely, the agent said it found B1 in description.yml but it was really in `prepare_ai_ready_data.ipynb`. In summary, for both of these tests the agent found the proper data within our files, however it mistakenly put the wrong source for how to find the information in the future. 

## Reflections and Future Directions

1. What did you learn from this exercise?
I learned how earth science domain constraints dictate machine learning pipeline design. In notebooks/prepare_ai_ready_data.ipynb , partitioning data by station ID rather than random row splitting prevents models from memorizing specific site responses and subsurface path features, ensuring true evaluation on unseen geographic location.

2. What did you learn from interacting with agents or chatbots?
I asked the assistant to generate EDA scripts, PCA dimensionality reduction routines, and rubric score tables. The tool excelled at syntax generation and data formatting, however, it struggled with directory nesting. Duplicate data/ai_ready/data/ai_ready/ paths were created and a score of 2 on criteria B3 was given without verifying wheteher instrumental noise models actually existed  in the repository. I discovered this by inspecting the filesystem and reading the code line by line.

3. What would you suggest to improve this assignment so it meets its learning goals?
I recommend providing explicit guidelines early on regarding how raw HDF5 binary data interacts with tabular Parquet metadata would reduce initial pathing and datatype confusion.

## Final Reflections 

### Meredith

1. In this assignment, I learned how to effectively use ML and DL models. I also felt like I really understood how to do training/validation/test splits in this, especially in `notebooks/DL_2_Model_Training.ipynb`. This was also my first time using deep learning methods, so learning how to use those when compared to machine learning was interesting. I felt like DL really focused more on the structure and took a lot more code to create than ML methods. 

2. I asked for a lot of clarifying questions on the code of the deep learning. For example, `print(CNN()(X["CNN"][:4], amp[:4]).shape)` confused me, since while it created a CNN it did not appear to put anything into it. However, now I know it is a test to ensure that our CNN can input 4 waveforms and output 4 magnitudes. Additionally, I did not know that you could use a recipe to find the best hyperparameter tunings from a set list. Due to this, I was asking the AI for help on understanding the code and it's reason for being there. From this, I learned that it is a method to limit the amount of processing power required and to speed up programs. I asked if it would recommend using this or an exhaustive search to find the optimal parameters. It said to keep the code as it was, but I did not feel that our 9 total options were enough. Due to this, I continued prompting the AI and it said that it likely was not enough options to be as accurate as it could be, and that the dropout rate only tested 1 number. I then added another set of recipes based on the results from the previous set in order to test our options more exhaustively while still saving processing power and time. 

3. I feel that spending a little more time in class over DL methods would have been helpful. I feel like I understand machine learning methods very well, but deep learning is still confusing for me. I also was slightly confused on which section of our research paper the points in "Content & Research Quality" should be in. 

## Licensing

We chose to use the MIT license due to how it allows others to replicate, edit, and duplicate our work with few restrictions. 


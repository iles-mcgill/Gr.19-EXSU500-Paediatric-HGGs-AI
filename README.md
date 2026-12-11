# EXSU500-Paediatric-HGGs-AI
Automated 3D Segmentation of Paediatric High-Grade Gliomas from Multiparametric Magnetic Resonance Imaging (MRI), with Potential Applications in Treatment Planning.


**Team Members (Group 19):** Itzel Priscilla Aguilar-Valdez, Steven Gill, Iles Ousmer, Ansar Tlemussov


**Problem:**
Paediatric central nervous system tumours, particularly high-grade gliomas, have a dismal prognosis, with a five-year survival rate below 20% (TCIA, 2025). These tumours are diffuse and highly infiltrative. Many cases in BraTS-PEDs are diffuse midline gliomas, including diffuse intrinsic pontine gliomas, for which surgical resection is generally not feasible; for selected non-pontine high-grade gliomas, resection remains an option, but precise tumour margins are difficult to identify and injury to healthy functional brain tissue can cause severe neurological deficits.

Accurate delineation of tumor extent and its heterogeneous subregions on magnetic resonance imaging (MRI) is thus crucial for tumor characterization and treatment planning. However, manual three-dimensional tumor segmentation requires expert input, is time-consuming, and is susceptible to inter-observer variability (Odland et al., 2015).

Our project therefore focuses on the automated 3D segmentation of paediatric high-grade gliomas on MRI. Patient-specific tumour delineations could potentially support treatment planning, radiotherapy planning, response assessment and, where appropriate, biopsy or surgical planning. The project evaluates segmentation accuracy only; it does not test any clinical use.


**Task Type:**
3D Image Segmentation. Primary target: whole tumour (the union of ET, NET, CC and ED). Secondary targets: the individual subregions.

Input: Multiparametric brain MRI (T1, contrast-enhanced T1, T2, and T2-FLAIR).  

Output: Voxel-wise whole-tumour segmentation (primary) and, as a secondary analysis, segmentation of the subregions: enhancing tumour (ET), non-enhancing tumour (NET), cystic component (CC) and peritumoral edema (ED).


**Data Set:**

Name: BraTS-PEDs - The Brain Tumor Segmentation in Pediatric Magnetic Resonance Imaging 

Source: The Cancer Imaging Archive (TCIA)

Subjects: 457 in the full cohort (257 training, 91 validation, 109 hidden test); the TCIA image download covers 348 training/validation subjects.

Dataset Size: 32.7 GB (TCIA training/validation image download)


**Link to Data Set:** [TCIA BraTS-PEDs Collection](https://www.cancerimagingarchive.net/collection/brats-peds/)

**Dataset licence and attribution:** BraTS-PEDs (Version 1, 2025), hosted by TCIA, is licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Data DOI: [10.7937/DX5C-TJ86](https://doi.org/10.7937/DX5C-TJ86). See [DATA_LICENSE.md](DATA_LICENSE.md) for the required dataset citation and usage links. This dataset licence does not license this repository's code.


**Repository structure:**

| Folder / file | Contents |
| --- | --- |
| `scripts/` | Cohort description, patient-level split and label-volume scripts |
| `notebooks/` | `04_nnunet.ipynb` (nnU-Net training and test prediction) and `03_baseline_and_random_forest.ipynb` (threshold, random forest, and test evaluation of all three models) |
| `interface/` | Gradio interface source, dependencies, and deployment notes (no MRI data or model weights) |
| `splits/` | Patient-level train/validation/test ID lists (fixed seed) |
| `results/` | Cohort and label summaries; validation and per-patient test metrics, results table, paired comparisons and inference times (no images, no model weights) |
| `figures/` | Figures used in the reports |
| `docs/model_card.md` | Model card for nnU-Net (best model): intended use, data, evaluation, limitations |
| `requirements.txt` | Core Python dependencies, pinned to the training environment |
| `environment/requirements_colab_freeze.txt` | Complete `pip freeze` of the Google Colab environment used for training |
| `LICENSE` | MIT licence for the code (the data keep their own CC BY 4.0 licence) |

MRI data are never committed; download them directly from TCIA (see the link above).

**Reproducing the cohort description and split:** download `BraTS-PEDs_metadata.tsv` and `BraTS-PEDs_Imaging_Info.tsv` from the TCIA page into `data/`, then run

```
python scripts/describe_cohort.py   # results/cohort_summary.md, figures/cohort_overview.png
python scripts/make_splits.py       # splits/train.txt, val.txt, test.txt (seed 42)
```

The split, agreed by the team before any model was trained, is patient-level (one baseline scan per subject) and stratified by data source. It uses the 257 TCIA training subjects, the only ones released with expert masks (the 91 validation subjects have no `seg` files).

`python scripts/label_volumes.py --root <path to BraTS-PEDs-v1/Training>` summarises subregion volumes from the masks (`results/label_volume_summary.md`).

**Reproducing the models and evaluation.** All modelling runs in Google Colab, reading the data from Google Drive; both notebooks read the patient split from `splits/` on the `main` branch.

1. Download the BraTS-PEDs training images from TCIA and place them in Google Drive at `MyDrive/BraTS-PEDs-full/Training/` (one folder per patient, files ending in `t1n`, `t1c`, `t2w`, `t2f`, `seg`). Paths at the top of each notebook may need editing for another Drive.
2. `notebooks/04_nnunet.ipynb` (GPU runtime, Tesla T4): converts the data to nnU-Net format, writes our split as `splits_final.json`, trains nnU-Net v2 (`3d_fullres`, `nnUNetTrainer_100epochs`, fold 0 = our 179 / 39 split) and predicts the 39 test patients (about 13 s per patient on a T4).
3. `notebooks/03_baseline_and_random_forest.ipynb` (CPU runtime): threshold baseline (cut-off tuned on the training set) and random forest (trained on voxels from 60 training patients); model choices are made on the validation set only, then a single run on the test set. Cell 15 computes all test metrics (Dice, HD95, 1,000-sample bootstrap 95% CIs, paired Wilcoxon tests) for all three models.
4. Outputs are written to Google Drive and copied into `results/` (CSVs) and `figures/` (figures).
5. From the repository root, run `python scripts/05_volume_and_present_only.py` to reproduce Table IV (`results/test_present_only.csv`) and Fig. 6 (`figures/fig_volume_vs_dice.png`) from the saved test results.

The internal test set was evaluated once, after all models were fixed. Software versions: `requirements.txt`; full Colab environment in `environment/`.

## Results (internal test set, n = 39)

Whole-tumour segmentation; mean and median over patients with 95% bootstrap confidence intervals (`results/test_results_table.csv`).

| Model | Mean Dice [95% CI] | Median Dice [95% CI] | Mean HD95, mm [95% CI] |
| --- | --- | --- | --- |
| nnU-Net (3D full resolution) | **0.863** [0.776-0.924] | **0.933** [0.919-0.955] | **14.4** [2.7-37.6] |
| Random forest | 0.459 [0.357-0.553] | 0.446 [0.319-0.586] | 46.4 [37.6-55.1] |
| T2-FLAIR threshold | 0.256 [0.152-0.361] | 0.000 [0.000-0.183] | 56.7 [45.1-67.0] |

nnU-Net outperformed the random forest (mean paired difference 0.404 [0.318-0.503], Wilcoxon p = 1.1 × 10⁻⁷), which outperformed the threshold (0.203 [0.075-0.336], p = 0.011). nnU-Net failed completely (Dice 0) in 2 of 39 patients, and subregion accuracy is lower than whole-tumour accuracy; see the [model card](docs/model_card.md) for subregion results and limitations.

## Interface

[Live demo on Hugging Face Spaces](https://huggingface.co/spaces/ANSAR181818/exsu500-phgg-segmentation)

The interface runs the team's trained nnU-Net on four co-registered MRI sequences and displays the tumour segmentation, subregion volumes, and a voxel-wise tumour-probability map. Version 2 adds an interactive slice viewer, error maps against the expert reference for example cases, and a 3D tumour model with GLB download.

**Course prototype for research and educational purposes only. Not a medical device. Not for clinical use.**

Source code and deployment requirements are in [`interface/`](interface/). Model weights and MRI data are supplied separately for deployment and are not included in this repository.

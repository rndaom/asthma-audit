# Synthetic Kaggle asthma dataset reuse audit

Checked on 28 December 2026 against public PubMed and PMC XML records (NCBI E-utilities) and the local `data/direct` (223,698 unique records) and `data/broad` (733,039 unique records) indexes.

## Source dataset

- **Kaggle dataset:** [rabieelkharoua/asthma-disease-dataset](https://www.kaggle.com/datasets/rabieelkharoua/asthma-disease-dataset) (version 1, released 12 June 2024, CC BY 4.0, 518,540 bytes).
- **Structure:** 2,392 rows with `PatientID` values `5034` to `7425`, demographic/lifestyle/environmental/allergy/symptom columns, `LungFunctionFEV1` (1.0–4.0 L), `LungFunctionFVC` (1.5–6.0 L), `Diagnosis`, and `DoctorInCharge` set to `"Dr_Confid"` for all rows.
- **Explicit synthetic disclosure on the Kaggle data card:** *"This dataset is synthetic and was generated for educational purposes, making it ideal for data science and machine learning projects."*

## Reuse findings in PubMed and PMC

Targeted queries for `"rabieelkharoua"`, `"El Kharoua" AND asthma`, `"Asthma Disease Dataset" AND Kaggle`, and `("2392" OR "2,392") AND asthma AND Kaggle` returned **1 confirmed paper explicitly citing this synthetic dataset** and **1 potential/unverified 2,392-row Kaggle reuse citing a different URL** (both present in `data/direct/index-0000.csv` and `data/broad/index-0000.csv`), plus **1 unrelated Kaggle audio benchmark paper** recorded as an exclusion in [reuse_audit.csv](reuse_audit.csv).

| Paper | Citation to Kaggle dataset | Discloses source dataset is synthetic? | Use of the word "synthetic" |
|---|---|---|---|
| [PMC12561413](https://pmc.ncbi.nlm.nih.gov/articles/PMC12561413/) (*Bioengineering* 2025, `10.3390/bioengineering12101127`) | Ref. 42 cites `Rabie El Kharoua Asthma Disease Dataset. Kaggle 2024` (`https://www.kaggle.com/dsv/8669080`) | No | Used for SMOTE class balancing (3 times) and one generic future-work note on *"possible differences between synthetic and real-world data"*. |
| [PMC13145070](https://pmc.ncbi.nlm.nih.gov/articles/PMC13145070/) (*J Int Med Res* 2026, `10.1177/03000605261440309`) | Describes *"2392 patient records"* (15 attributes), but Ref. 25 cites `ShannuAI. Asthma_Dataset_2021, Comprehensive Health Data for Asthma Diagnosis in Indian Patients` (`https://www.kaggle.com/datasets/shaannuai/asthma-dataset-2021`, 2021), **not** `rabieelkharoua/asthma-disease-dataset` | No | Exact word `synthetic` appears 4 times, all referring to SMOTE oversampling. Potential/unverified reuse pending inspection of `shaannuai/asthma-dataset-2021`. |

An additional 12 PMC papers returned by `"rabieelkharoua"` cite other synthetic datasets by the same Kaggle creator (Alzheimer's disease, chronic kidney disease, diabetes, Parkinson's disease, and student performance) and are outside the asthma scope.

## Exclusion

- [PMC13462964](https://pmc.ncbi.nlm.nih.gov/articles/PMC13462964/) (*Scientific Reports* 2026, `PMID:42225794`, `10.1038/s41598-026-54803-7`) matched `"Asthma Disease Dataset" AND Kaggle` in PubMed but uses the separate *AIRS – AI in Respiratory Sounds* Kaggle competition dataset rather than `rabieelkharoua/asthma-disease-dataset`.

## Caveats

- These checks cover papers indexed in PubMed/PMC with searchable full text or metadata terms matching the queries above; preprints, paywalled articles, and papers citing the dataset under generic wording ("public asthma dataset") can escape detection.
- Absence of a synthetic-origin disclosure describes the published text as retrieved and does not imply deliberate misrepresentation.

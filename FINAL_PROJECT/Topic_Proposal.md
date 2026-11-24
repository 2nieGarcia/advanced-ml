# CCADMACL Topic Proposal

**Assigned focus:** SDG 13 Climate Action (Climate, Weather & Environmental Quality)
**Prepared by:** Antonio B. Garcia Jr., for the group
**Date:** 24 November 2026

| | Topic 1 (Priority) | Topic 2 (Backup) |
|---|---|---|
| **In one line** | Learn what a healthy leaf looks like for each species, then rank plants by how far they drift from it under heat and drought | Test, station by station across the Philippines, whether a single-variable heat indicator misses days that are unusual in temperature *and* humidity together |
| **Learning type** | One-class anomaly detection (trained on healthy controls, no stress labels) | Unsupervised anomaly detection (no labels at all) |
| **Data** | 3 public leaf-spectra experiments: 12 crop and tree species, with a 13th (apple) to be confirmed | 31 Philippine NOAA weather stations, 1991–2024, plus 12 international cities as contrast |
| **Consultation feedback addressed** | "Why so few species?" (see 1.4) | "Is the dataset sufficient?" and "Prove it on local data" (see 2.4 and 2.5) |

---

# Topic 1 (Priority)

## Title
**One-Class Anomaly Scoring of Drought and Heat Stress from Leaf Reflectance Spectra across Crop and Tree Species using Machine Learning**

## Objectives
**General objective:** To develop and evaluate a one-class anomaly scoring model, trained only on healthy controls, that ranks plants by drought and heat stress from leaf reflectance spectra across crop and tree species.

**Specific objectives:**
1. **Data preparation:** To collect, clean and preprocess public leaf-spectra experiments (about 3,700 spectra, 400–2400 nm) into binned log reflectance, grouped by plant or plot, with a healthy reference set for each species and measurement date.
2. **Analysis:** To analyse how stressed and healthy spectra differ by species, plant type, time and treatment using PCA, and how they relate to measured air dryness (VPD) and soil moisture.
3. **Model development:** To build one-class models on healthy controls (PCA with Mahalanobis distance and reconstruction error, Isolation Forest, autoencoder) and compare them with a fully label-free robust-PCA model and k-means clustering.
4. **Model evaluation:** To evaluate the stress score against the NDVI and NDWI indices using plant- or plot-level validation, AUC with bootstrap confidence intervals, corrected permutation tests, and detection at a fixed 10% false-alarm rate.

## Dataset Link

| Dataset | Source | Link | What it adds |
|---|---|---|---|
| Burnett et al. 2021, drought vs watered, greenhouse | EcoSIS | https://doi.org/10.21232/UTK8zaW4 | 7 species (pepper, courgette, sunflower, radish, foxtail millet, sorghum, hybrid poplar), 8–12 plants per treatment, 350–2500 nm |
| B4WarmED, Stefanski et al. 2025, open-air warming × reduced rain | Data Repository for the University of Minnesota (DRUM) | https://doi.org/10.13020/5jj1-8040 | 5 tree species, 36 plots, 3 summers, hourly plot climate (CC BY-SA 4.0) |
| Cullinan et al. 2026, combined drought and heat in apple *(to confirm)* | Mendeley Data | https://doi.org/10.17632/jw3jc4x4mv.1 | 1 more species, 12 trees in climate chambers, drought × heat, 350–2500 nm (CC BY 4.0) |

Paper links: Burnett et al. 2021, *J. Exp. Bot.* 72(18): 6474, https://doi.org/10.1093/jxb/erab255 · Stefanski et al. 2025, *Ecology*, https://doi.org/10.1002/ecy.70048

## 1.1 Problem and SDG 13 link
Heat waves and dry spells are the climate stresses that farms and forests feel first. Adaptation trials need to know which plants and varieties cope with them. Current tools fall short:
- Visible symptoms appear late.
- Lab tests are destructive and slow.
- Two-band indices such as NDVI apply one threshold to every species.
- Supervised models need labelled stressed leaves for each species, and those labels rarely exist.

Every trial already has healthy control plots, so the model learns "healthy" from them and scores everything else.
- **Target 13.1:** finds which plants and varieties hold up under heat and drought.
- **Target 13.3:** gives trial stations a cheap, non-destructive measure of climate impact.

## 1.2 Models

| Role | Model | What it does |
|---|---|---|
| **Primary** | PCA (5 components) + Ledoit-Wolf Mahalanobis distance + reconstruction error, per species and day | Asks whether a leaf is unusual *within* healthy patterns, and how much of it those patterns *cannot explain* |
| Non-linear one-class | Isolation Forest on healthy controls | No assumed shape for "normal" |
| Deep one-class | Autoencoder on healthy spectra; score = reconstruction error | Learns non-linear healthy structure |
| Water-focused | Primary model on water-sensitive shortwave infrared bands only | Tests whether a targeted reference beats NDWI |
| Label-free comparison | Robust PCA (Minimum Covariance Determinant), no reference group | Shows what is lost without healthy controls |
| Cluster check | k-means, k = 2 | Do stressed and healthy plants separate on their own? |
| Baselines | NDVI (800/670 nm), NDWI (860/1240 nm) | The simple indices the score must beat |

![Topic 1 pipeline](figures/fig1_leaf_pipeline.png)

## 1.3 Validation-phase evidence (2 datasets, 12 species)

![Topic 1 validation results](figures/fig2_leaf_results.png)

- **Greenhouse drought:**
  - After 3+ weeks: AUC 0.87 [0.79, 0.93], beating NDVI by +0.11 [0.01, 0.20].
  - Near chance in the first 2 weeks, so **no early-warning claim**.
- **Open-air field:**
  - Heat plus less rain: AUC 0.65 [0.59, 0.70], level with NDWI (0.62).
  - The score rises with the warming dose.

## 1.4 Why these species, and why not more (consultation feedback)

**Short answer:** the number of species is limited by how few public experiments have what this method needs, not by our choice. Within those limits, the 12 species cover the main plant types.

**A dataset must have all four of these to be usable:**

| Requirement | Why we need it |
|---|---|
| 1. Full-range leaf spectra (about 400–2400 nm) | Water, pigment and structure signals sit across the whole range |
| 2. A controlled heat or drought treatment *with untreated controls* | The model learns "healthy" from controls; the treatment is the ground truth for evaluation |
| 3. Plant or plot identifiers | So leaves from one plant never appear in both training and testing |
| 4. An open licence | So the data can be used and shared |

**What we screened:**

| Candidate | Result |
|---|---|
| GSTI global spectra-trait compilation (40 datasets) | Rejected: trait datasets with no stress treatment |
| Biosphere 2 tropical plants; Tapajos tropical trees (EcoSIS) | Rejected: tropical, but no stress treatment |
| *Fagus sylvatica* drought saplings (bioRxiv 2024) | Rejected for now: no public data link found |
| Burnett 2021 (EcoSIS) | **Kept**: meets all 4 |
| B4WarmED 2025 (DRUM) | **Kept**: meets all 4, plus real field climate treatments |
| Apple drought × heat 2026 (Mendeley) | **Added, to confirm**: treatment groups still to be checked |

**Why 12–13 species is enough for this question:**
- **The unit of analysis is the plant or plot, not the species.** The results rest on 128 greenhouse plants and 36 field plots × 5 species × 3 years. The model is fitted separately for each species, so more species would not add training data to any one of them.
- **The species cover the main plant types:**
  - crops and trees;
  - herbs and woody plants;
  - C3 and C4 photosynthesis (sorghum and foxtail millet are C4);
  - greenhouse and open-air conditions.
- **Several are grown in the Philippines:** pepper (sili), radish (labanos), sorghum and sunflower, and courgette is a squash in the same genus as kalabasa.
- **We report results per species** and do not claim one model for all plants.

**Limit we state openly:** no open Philippine leaf-spectra stress dataset exists that we could find. Testing on local crops is future work, and the method is designed to be refitted on any trial's own controls.

---

# Topic 2 (Backup)

## Title
**Assessing When Single-Variable Heat Indicators Miss Compound Heat–Humidity Anomalies across Philippine Weather Stations using Unsupervised Machine Learning**

## Objectives
**General objective:** To measure, using unsupervised machine learning, how much information single-variable climate anomaly indicators lose compared with joint models of temperature, humidity, wind and rainfall across Philippine weather stations, and under which conditions that loss is material.

**Specific objectives:**
1. **Data preparation:** To collect and preprocess daily temperature, dewpoint, wind speed and rainfall for 31 Philippine NOAA weather stations (1991–2024), screened for completeness and station changes, with a 1991–2010 baseline and a 2011–2024 test period.
2. **Analysis:** To analyse the seasonal dependence (coupling) between these variables at each station, and how it differs across Philippine climate types and islands.
3. **Model development:** To build seasonally conditioned anomaly detectors (a per-variable marginal rule, Gaussian and Gaussian-mixture joint models, Isolation Forest and an autoencoder), all calibrated to the same alert rate.
4. **Model evaluation:** To evaluate how often the rules disagree beyond a within-season shuffle baseline, with bootstrap confidence intervals, a permutation test of the coupling–disagreement link, and international cities as a contrast group.

## Dataset Link
- **Main dataset (local):** NOAA Global Surface Summary of the Day (GSOD), AWS Open Data Registry
  - Registry: https://registry.opendata.aws/noaa-gsod/
  - Direct files: https://noaa-gsod-pds.s3.amazonaws.com/ (one CSV per station per year, e.g. `2020/98429099999.csv` for NAIA, Manila)
- **Contrast and cross-check:** ERA5 reanalysis via the Open-Meteo Historical Weather API (CC BY 4.0): https://open-meteo.com/en/docs/historical-weather-api · https://doi.org/10.24381/cds.adbb2d47

## 2.1 Problem and SDG 13 link
Many climate indicators flag a day as unusual when one variable leaves its normal range, which treats temperature and humidity as independent. A day can sit inside every single-variable range and still be an unusual *combination*. We measure what that assumption costs at each Philippine station: how many unusual days it misses at the same alert rate, and where the loss matters.
- **Target 13.1:** shows which Philippine areas need joint heat–humidity indicators to monitor climate hazards.
- **Target 13.3:** gives indicator builders a station-by-station check, relevant now during the current El Niño.

## 2.2 Models

| Role | Model | What it does |
|---|---|---|
| Reference rule | Per-variable marginal rule on seasonal z-scores | The standard approach: flags a day if any single variable is extreme |
| Joint model 1 | Seasonal multivariate Gaussian (Mahalanobis distance) | The simplest joint "normal day" |
| Joint model 2 | Gaussian Mixture Model | Several kinds of normal day, such as wet and dry season regimes |
| Joint model 3 | Isolation Forest | Non-parametric; no assumed shape |
| Joint model 4 | Autoencoder on the 4 standardised variables | Non-linear joint structure; score = reconstruction error |
| Null models | Within-season shuffle; bootstrap | Chance level of disagreement, and its uncertainty |

All rules flag the same 5% of baseline days (1991–2010) and are compared on unseen years (2011–2024).

![Topic 2 pipeline](figures/fig3_climate_pipeline.png)

## 2.3 Evidence

**International validation phase (12 cities, ERA5):** the joint rule added signal above chance in 8 of 12 cities. The added signal grew with temperature–humidity coupling (rank correlation 0.82), and was absent in weakly coupled cities.

![International validation](figures/fig4_climate_results.png)

**New local check (31 Philippine stations, NOAA GSOD):** a simplified version of the method, using temperature and dewpoint only.

![Philippine local check](figures/fig5_ph_local_check.png)

- The joint rule beats chance at **28 of 31 Philippine stations**.
- The excess rises with coupling (rank correlation **0.73**), the same pattern as the international cities.
- Coupling differs widely within the country:
  - weakest at Manila (NAIA, 0.27), where the single-variable indicator is adequate;
  - strongest in northern Luzon (Aparri, 0.83).

  So the question gives different, useful answers for different places in the Philippines.

## 2.4 Is the dataset sufficient? (consultation feedback)

**Short answer: yes.** We downloaded and checked it.

| Check | Result |
|---|---|
| Philippine stations with records from 1991 to 2024 | 47 |
| Stations with ≥ 90% complete temperature *and* dewpoint | **31** (16 of them ≥ 95%) |
| Days per station (out of 12,419) | 11,210 to 12,393 |
| Total usable station-days | **366,557** |
| Baseline days available to fit each seasonal window (±15 days × 20 years) | about 620, against at most 14 parameters for a 4-variable Gaussian |
| Expected flagged days per station at a 5% alert rate | about 365 in the baseline, about 255 in the test period |
| Coverage | Luzon, Visayas and Mindanao; from Aparri (18.4° N) to Zamboanga (6.9° N) |

**A data-quality issue we found, and how we handle it:** in 2011–2024 some stations flag far from the 5% calibrated on 1991–2010 (Iba 0.7%, Dumaguete 24%). This points to station changes such as relocation or new instruments. The full study will:
1. test each station for breaks and drop or split broken records;
2. cross-check every station against ERA5 reanalysis at the same coordinates;
3. report each rule's flag rate in the test period alongside the disagreement.

Scripts and results: [data_audit/](data_audit/).

## 2.5 Why this data and design, and not something else

| Decision | Instead of | Why |
|---|---|---|
| NOAA station data as the main source | ERA5 reanalysis only | Stations are real measurements at real Philippine places, and the source is on the AWS Open Data list. ERA5 stays as a cross-check. |
| Dewpoint | Relative humidity | Relative humidity falls with temperature by definition, which would inflate the coupling |
| 31 Philippine stations + 12 world cities | World cities only | Answers the local question; the world cities show that the pattern is general |
| Same 5% alert rate for every rule | Each rule's own threshold | Otherwise a rule could "win" just by flagging more days |
| Subtract a within-season chance level | Raw disagreement | Two rule shapes disagree even on random data; only the excess is real signal |
| NOAA copy of Philippine stations | PAGASA daily records directly | Daily PAGASA records need a formal data request; NOAA redistributes the same synoptic stations openly |

---

## Why Topic 1 is our priority
- It tests models against **real climate treatments**: an open-air warming × reduced-rain field experiment and a greenhouse drought.
- It has a **direct adaptation use**: ranking plants and varieties by how well they hold up under heat and drought.
- Its limits are already known. It works on developed drought and combined heat plus drought, but not as an early warning.

Topic 2 is a strong backup. It is fully local and fully unsupervised, and its data is already checked.

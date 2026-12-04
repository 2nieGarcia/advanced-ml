# CCADMACL Topic Proposal

**Assigned field:** Climate, Weather & Environmental Quality (SDG 13 Climate Action)
**Prepared by:** Antonio B. Garcia Jr., for the group
**Date:** 25 November 2026

## At a glance

| | Topic 1 (Priority) | Topic 2 (Backup) |
|---|---|---|
| **Question** | Do single-variable heat indicators miss days that are unusual in temperature *and* humidity together, and where in the Philippines does that matter? | Can a model that learns what a healthy leaf looks like rank plants by heat and drought stress? |
| **Learning type** | Unsupervised anomaly detection (no labels at all) | One-class anomaly detection (trained on healthy plants only) |
| **Data** | 31 Philippine NOAA weather stations, 1991–2024 (366,557 station-days), plus 12 world cities as contrast | 3 public leaf-spectra experiments, 12 crop and tree species (a 13th to be confirmed) |
| **Data status** | Downloaded and checked | Two datasets tested, one to confirm |
| **Consultation feedback** | "Is the dataset sufficient?" and "Prove it on local data" (see 1.5 and 1.4) | "Why so few species?" (see 2.5) |

---

# Topic 1 (Priority)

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

**Main dataset (Philippine stations)**
- **Dataset title & source:** NOAA Global Surface Summary of the Day (GSOD), AWS Open Data Registry
- **Link:** https://registry.opendata.aws/noaa-gsod/
- **Direct files:** https://noaa-gsod-pds.s3.amazonaws.com/ (one CSV per station per year, e.g. `2020/98429099999.csv` for NAIA, Manila)

**Contrast and cross-check**
- **Dataset title & source:** ERA5 hourly reanalysis (Copernicus Climate Change Service), via the Open-Meteo Historical Weather API (CC BY 4.0)
- **Link:** https://open-meteo.com/en/docs/historical-weather-api
- **Dataset DOI:** https://doi.org/10.24381/cds.adbb2d47

---

## 1.1 The idea in one picture

Most climate indicators flag a day when **one** variable is extreme: too hot, or too humid. That treats temperature and humidity as if they were unrelated. They are not. A day can be normal in each variable and still be a very unusual **combination**.

![The idea on real Aparri data](figures/fig6_idea_aparri.png)

*Real data from Aparri, Cagayan, late April to May, 1991–2010.* Each dot is one day.
- The **orange box** is the single-variable rule. It flags a day only if temperature or humidity alone is extreme.
- The **blue ellipse** is a joint rule. It flags a day if the *pair* of values is rare, given how the two normally move together.
- Both rules flag exactly 5% of days, so neither wins by raising more alarms.
- The **10 blue dots** were missed by the single-variable rule. Each was hot for the season while the air was unusually dry. Neither value was extreme alone, but the pair was rare.

**Our question:** how many days like these do single-variable indicators miss at each Philippine station, and where is that loss large enough to matter?

## 1.2 Why it matters (SDG 13)
Combinations drive real hazards. Hot and humid days cause heat stress. Hot and dry days raise drought and fire risk. If an indicator watches one variable at a time, these compound days go unflagged.
- **Target 13.1 (resilience to climate hazards):** shows which Philippine areas need joint heat–humidity indicators to monitor climate hazards.
- **Target 13.3 (capacity for climate monitoring):** gives indicator builders a station-by-station check of where a single-variable indicator is enough and where it is not.

## 1.3 How it works

![Topic 1 pipeline](figures/fig3_climate_pipeline.png)

| Role | Model | What it does, in plain words |
|---|---|---|
| Reference rule | Per-variable marginal rule on seasonal z-scores | The standard approach: flag a day if any single variable is extreme |
| Joint model 1 | Seasonal multivariate Gaussian (Mahalanobis distance) | The simplest picture of a "normal day" for all variables together |
| Joint model 2 | Gaussian Mixture Model | Allows several kinds of normal day, such as wet-season and dry-season days |
| Joint model 3 | Isolation Forest | Finds rare days without assuming any shape for "normal" |
| Joint model 4 | Autoencoder on the 4 standardised variables | Learns non-linear patterns; a day it cannot rebuild well is unusual |
| Null models | Within-season shuffle; bootstrap | How much the rules disagree by chance alone, and how certain our numbers are |

**Two rules make the comparison fair:**
1. **Same alert budget.** Every model flags the same 5% of baseline days (1991–2010) and is then tested on unseen years (2011–2024).
2. **Credit only what beats chance.** Two different rule shapes disagree even on random data. We subtract that chance level and count only the excess.

**No labels are used anywhere.** The models learn "normal" from the data itself, which is why this is unsupervised learning.

## 1.4 Evidence so far

**Step 1: international validation (12 cities, ERA5).** The joint rule added signal above chance in 8 of 12 cities. The added signal grew with temperature–humidity coupling (rank correlation 0.82) and was absent in weakly coupled cities.

![International validation](figures/fig4_climate_results.png)

**Step 2: local check on Philippine data (31 NOAA stations).** We ran a simplified version (temperature and dewpoint only) on the stations in the map below.

![Philippine stations](figures/fig7_station_map.png)

![Philippine local check](figures/fig5_ph_local_check.png)

- The joint rule beats chance at **28 of 31 Philippine stations**.
- The excess rises with coupling (rank correlation **0.73**), the same pattern as in the world cities.
- Coupling varies widely within the country:
  - weakest at Manila (NAIA, 0.27), where a single-variable indicator is adequate;
  - strongest in northern Luzon (Aparri, 0.83), where it misses the most.

**What this means:** the answer differs from place to place, so a station-by-station study gives useful, local results.

## 1.5 Is the dataset sufficient? (consultation feedback)

**Short answer: yes.** We downloaded the data and checked it.

| Check | Result |
|---|---|
| Philippine stations with records from 1991 to 2024 | 47 |
| Stations with ≥ 90% complete temperature *and* dewpoint | **31** (16 of them ≥ 95%) |
| Days per station (out of 12,419) | 11,210 to 12,393 |
| Total usable station-days | **366,557** |
| Baseline days to fit each seasonal window (±15 days × 20 years) | about 620, against at most 14 parameters for a 4-variable Gaussian |
| Expected flagged days per station at a 5% alert rate | about 365 in the baseline, about 255 in the test period |
| Coverage | Luzon, Visayas and Mindanao; from Aparri (18.4° N) to Zamboanga (6.9° N) |

**A data-quality issue we found, and how we handle it.** In 2011–2024 some stations flag far from the 5% calibrated on 1991–2010 (Iba 0.7%, Dumaguete 24%). This points to station changes such as relocation or new instruments. The full study will:
1. test each station for breaks, and drop or split broken records;
2. cross-check every station against ERA5 reanalysis at the same coordinates;
3. report each rule's flag rate in the test period alongside the disagreement.

Scripts and results: [data_audit/](data_audit/).

## 1.6 Design choices

| We chose | Instead of | Why |
|---|---|---|
| NOAA station data as the main source | ERA5 reanalysis only | Stations are real measurements at real Philippine places, and the source is on the AWS Open Data list. ERA5 stays as a cross-check. |
| NOAA copy of Philippine stations | PAGASA daily records directly | Daily PAGASA records need a formal data request. NOAA redistributes the same synoptic stations openly. |
| Dewpoint | Relative humidity | Relative humidity falls with temperature by definition, which would inflate the coupling |
| 31 Philippine stations + 12 world cities | World cities only | Answers the local question; the world cities show the pattern is general |
| Same 5% alert rate for every rule | Each rule's own threshold | Otherwise a rule could "win" just by flagging more days |
| Subtract a within-season chance level | Raw disagreement | Only the excess over chance is real signal |

## 1.7 Known limits
- The local check is simplified: 2 variables, one shuffle method, 10 shuffles per station. The full study adds wind and rainfall and the full set of models.
- Some stations changed over time (see 1.5). These are tested and handled, not ignored.
- "Unusual" is defined against each station's own 1991–2010 climate. It measures rarity, not damage.

---

# Topic 2 (Backup)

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

| Dataset title | Source | Link | What it adds |
|---|---|---|---|
| Burnett et al. 2021, drought vs watered, greenhouse | EcoSIS | https://doi.org/10.21232/UTK8zaW4 | 7 species (pepper, courgette, sunflower, radish, foxtail millet, sorghum, hybrid poplar), 8–12 plants per treatment, 350–2500 nm |
| B4WarmED, Stefanski et al. 2025, open-air warming × reduced rain | Data Repository for the University of Minnesota (DRUM) | https://doi.org/10.13020/5jj1-8040 | 5 tree species, 36 plots, 3 summers, hourly plot climate (CC BY-SA 4.0) |
| Cullinan et al. 2026, combined drought and heat in apple *(to confirm)* | Mendeley Data | https://doi.org/10.17632/jw3jc4x4mv.1 | 1 more species, 12 trees in climate chambers, drought × heat, 350–2500 nm (CC BY 4.0) |

Papers: Burnett et al. 2021, *J. Exp. Bot.* 72(18): 6474, https://doi.org/10.1093/jxb/erab255 · Stefanski et al. 2025, *Ecology*, https://doi.org/10.1002/ecy.70048

## 2.1 The problem
Heat waves and dry spells are the climate stresses that farms and forests feel first. Adaptation trials need to know which plants cope. Current tools fall short:
- Visible symptoms appear late.
- Lab tests are destructive and slow.
- Two-band indices such as NDVI apply one threshold to every species.
- Supervised models need labelled stressed leaves for each species, and those labels rarely exist.

**Our approach:** every trial already has healthy control plants. The model learns "healthy" from them and scores every other plant by how far it drifts.
- **Target 13.1:** finds which plants and varieties hold up under heat and drought.
- **Target 13.3:** gives trial stations a cheap, non-destructive measure of climate impact.

## 2.2 How it works

![Topic 2 pipeline](figures/fig1_leaf_pipeline.png)

| Role | Model | What it does |
|---|---|---|
| **Primary** | PCA (5 components) + Ledoit-Wolf Mahalanobis distance + reconstruction error, per species and day | Is a leaf unusual *within* healthy patterns, and how much can those patterns *not* explain? |
| Non-linear one-class | Isolation Forest on healthy controls | No assumed shape for "normal" |
| Deep one-class | Autoencoder on healthy spectra | Learns non-linear healthy structure |
| Water-focused | Primary model on water-sensitive shortwave infrared bands only | Tests whether a targeted reference beats NDWI |
| Label-free comparison | Robust PCA (Minimum Covariance Determinant) | Shows what is lost without healthy controls |
| Cluster check | k-means, k = 2 | Do stressed and healthy plants separate on their own? |
| Baselines | NDVI (800/670 nm), NDWI (860/1240 nm) | The simple indices the score must beat |

Stress labels are used **only to evaluate** the score, never to train it.

## 2.3 Evidence so far (2 datasets, 12 species)

![Topic 2 results](figures/fig2_leaf_results.png)

- **Greenhouse drought:** after 3+ weeks, AUC 0.87 [0.79, 0.93], beating NDVI by +0.11 [0.01, 0.20]. Near chance in the first 2 weeks, so **no early-warning claim**.
- **Open-air field:** heat plus less rain gives AUC 0.65 [0.59, 0.70], level with NDWI (0.62). The score rises with the warming dose.

## 2.4 Known limits
- It works on developed drought and combined heat plus drought, not as an early warning.
- The apple dataset's treatment groups are still to be confirmed.
- No open Philippine leaf-spectra stress dataset exists that we could find. Testing on local crops is future work; the method is designed to be refitted on any trial's own controls.

## 2.5 Why these species, and why not more (consultation feedback)

**Short answer:** few public experiments have what this method needs. Within those, the 12 species cover the main plant types.

A dataset must have all four: (1) full-range leaf spectra, about 400–2400 nm; (2) a controlled heat or drought treatment *with untreated controls*; (3) plant or plot identifiers, so one plant never sits in both training and testing; (4) an open licence.

| Candidate | Result |
|---|---|
| GSTI global spectra-trait compilation (40 datasets) | Rejected: no stress treatment |
| Biosphere 2 tropical plants; Tapajos tropical trees (EcoSIS) | Rejected: no stress treatment |
| *Fagus sylvatica* drought saplings (bioRxiv 2024) | Rejected for now: no public data link |
| Burnett 2021 (EcoSIS) | **Kept**: meets all 4 |
| B4WarmED 2025 (DRUM) | **Kept**: meets all 4, plus real field climate treatments |
| Apple drought × heat 2026 (Mendeley) | **Added, to confirm** |

**Why 12–13 species is enough:**
- The unit of analysis is the plant or plot: 128 greenhouse plants and 36 field plots × 5 species × 3 years. The model is fitted per species, so more species would not add training data to any one of them.
- The species span crops and trees, herbs and woody plants, C3 and C4 photosynthesis, greenhouse and open air.
- Several are grown in the Philippines: pepper (sili), radish (labanos), sorghum, sunflower, and courgette (same genus as kalabasa).
- Results are reported per species; we do not claim one model for all plants.

---

# Why Topic 1 is our priority
- **It is fully unsupervised.** No labels are used to train or to define "unusual", which is what the course asks for.
- **It is local.** It uses real measurements from 31 Philippine weather stations, from Aparri to Zamboanga.
- **Its data is ready.** It is downloaded, checked for completeness, and already tested in a simplified run (28 of 31 stations beat chance).
- **It fits the field directly.** It uses NOAA climate and weather data from AWS Open Data, a repository the course lists for this field.

Topic 2 is a strong backup. It has a direct adaptation use, ranking plants by how they cope with heat and drought. But it uses healthy-control plants as a reference, and it has no Philippine data yet.

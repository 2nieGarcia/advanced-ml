# How Our Two Topics Work: A Visual Explainer

**Group CHICKENWINGS · CCADMACL · SDG 13 Climate Action**

This document explains the core ideas behind both topics, step by step, with pictures. Read it before the defense so every member can answer "how does it work?" and "why did you do it that way?".

| | Topic 1 (Priority) | Topic 2 (Backup) |
|---|---|---|
| **One-line idea** | A day can be normal in temperature and normal in humidity, yet rare as a pair. One-variable indicators miss it. | A stressed leaf can look healthy to the eye, but its reflected light changes. |
| **What the model learns** | What a normal *combination* of weather looks like at each station and season | What a *healthy* leaf spectrum looks like, from control plants |
| **What it outputs** | Which days are rare, and how much a one-variable rule misses at each station | A stress score per plant |
| **Labels used** | None, anywhere | None for training; stress labels only to grade the score |
| **Data** | 31 Philippine NOAA stations, 1991–2024, 366,557 station-days | 3 public leaf-spectra experiments, 12 species (a 13th to confirm) |

How to read the figures: **orange** = the simple one-variable rule or index, **blue** = our joint or learned model, **violet** = stressed plants, **grey** = ordinary days or healthy plants.

---

# Topic 1: Compound heat–humidity anomalies

## 1.1 The question

> Do single-variable heat indicators miss days that are unusual in temperature **and** humidity together, and where in the Philippines does that matter?

We answer it with five steps. Each step has its own picture.

```mermaid
flowchart LR
    A["1. Daily weather<br/>31 PH stations<br/>1991–2024"] --> B["2. Seasonal z-scores<br/>'normal for this<br/>time of year'"]
    B --> C["3. Measure coupling<br/>how T and humidity<br/>move together"]
    C --> D["4. Flag 5% rarest days<br/>one-variable rule vs<br/>joint models"]
    D --> E["5. Count disagreement<br/>minus chance level"]
    E --> F["Station map:<br/>where one variable<br/>is not enough"]
```

## 1.2 Step 1: what counts as "normal" depends on the season

A 30 °C day in January is unusual in Aparri. The same 30 °C in June is ordinary. So we never compare raw temperatures. We compare each day with **the same time of year** in the baseline years.

![Seasonal normal and z-scores at Aparri](figures/explainer/t1_a_seasonal_zscore.png)

For every calendar day we take all baseline days (1991–2010) within ±15 days of it. That is 31 days × 20 years, about **620 days**. From those we get a mean and a standard deviation (SD). Then each day gets a **z-score**:

$$z = \frac{\text{today's value} - \text{seasonal mean}}{\text{seasonal SD}}$$

Example from the figure: on 15 May 2004 Aparri reached 31.9 °C. The mid-May mean is 28.6 °C and the SD is 1.1 °C, so z = **+2.9**. That is very hot *for mid-May*.

We do this separately for temperature, dewpoint, wind and rainfall. After this step, every variable is on the same scale, and the season is removed.

**Why dewpoint, not relative humidity?** Relative humidity drops when temperature rises, by definition, even if the air holds the same water. Using it would create a fake temperature–humidity link. Dewpoint measures the water in the air directly.

## 1.3 Step 2: coupling, or how temperature and humidity move together

Plot each day's temperature z-score against its dewpoint z-score. The shape of the cloud shows the **coupling**.

![Coupling at Manila vs Aparri](figures/explainer/t1_b_coupling.png)

- **Aparri:** hot days are also humid days. The cloud is tilted (correlation +0.71 in mid-May).
- **Manila (NAIA):** the cloud is round, and in mid-May slightly tilted the *other* way (−0.28): hot days there tend to be drier.

Both directions count as coupling: what matters is how strong the link is, not its sign. So **coupling** = the average absolute correlation across all seasonal windows of the year. Manila: **0.27** (weak). Aparri: **0.83** (strong).

**Why this matters:** if the cloud is round, looking at each variable alone loses little. If the cloud is tilted, a one-variable rule ignores the tilt and misjudges which days are rare.

## 1.4 Step 3: two ways to flag a rare day

![The idea on real Aparri data](figures/fig6_idea_aparri.png)

- **The box (orange), one-variable rule.** Flag a day if temperature *or* dewpoint alone is extreme. In z-scores: flag if the larger of |z_T| and |z_D| passes a threshold. This is how most anomaly indicators work.
- **The ellipse (blue), joint rule.** Flag a day if the *pair* is rare given the tilt. It uses the **Mahalanobis distance**.

Both are set so that **exactly 5% of baseline days** are flagged. The 10 blue days in the picture sit inside the box (each value alone looks fine) but outside the ellipse (the pair is rare): hot for the season with unusually dry air.

### What Mahalanobis distance does

![Euclidean vs Mahalanobis distance](figures/explainer/t1_c_mahalanobis.png)

Points A and B are the same straight-line distance (2.5) from the centre. But A lies *along* the tilt, where many days are, and B lies *across* it, where almost no days are.

- A: Mahalanobis distance **1.9**, a fairly common day.
- B: Mahalanobis distance **5.6**, a very rare day.

For two variables with correlation ρ:

$$d^2 = \frac{z_T^2 - 2\rho\, z_T z_D + z_D^2}{1-\rho^2}$$

When ρ = 0 this is just the ordinary distance. The stronger the coupling, the more it differs from the box. That is why coupling should predict how much the one-variable rule misses.

## 1.5 Step 4: the models, from simple to deep

The ellipse is the simplest joint model. We use several, because the finding must not depend on one model's shape.

![How each model defines normal](figures/explainer/t1_e_models.png)

*The panels use synthetic two-season data so the shapes are easy to see. Every panel flags the same 5% of days.*

| # | Model | Idea of "normal" | Why it is in the study |
|---|---|---|---|
| 1 | Per-variable z-score rule | Each variable within its own limits | The reference: today's standard approach |
| 2 | Multivariate Gaussian (Mahalanobis) | One tilted ellipse | The simplest joint model |
| 3 | Gaussian Mixture Model | Several ellipses (e.g. wet-season and dry-season days) | Weather often has more than one kind of normal day |
| 4 | Isolation Forest | Rare days are easy to separate with random cuts | Makes no assumption about shape |
| 5 | Autoencoder | Squeeze the 4 variables into fewer numbers, then rebuild them. A day that rebuilds badly is rare. | Can learn curved, non-linear patterns |
| 6 | Within-season shuffle | Same values, pairing broken | Not a detector: it measures disagreement by chance |

**Why this is unsupervised:** nobody tells the models which days were "anomalies". There are no such labels. Every model learns "normal" from the 1991–2010 data alone.

## 1.6 Step 5: a fair comparison

Two rules for fairness:

1. **Same alert budget.** Every model flags the same 5% of baseline days. No model can "win" by raising more alarms.
2. **Credit only what beats chance.** A box and an ellipse are different shapes, so they disagree on some days even when temperature and humidity are completely unrelated. We measure that chance level and subtract it.

**Disagreement** = days flagged by only one of the two rules ÷ days flagged by either rule, in the test years 2011–2024.

**Chance level:** we shuffle dewpoint across years within the same calendar month. This keeps each variable's seasonal pattern but breaks the day-by-day pairing, so coupling disappears. We rerun the whole pipeline on the shuffled data. Whatever disagreement remains is chance.

![Disagreement vs coupling, with the chance level](figures/explainer/t1_d_chance_excess.png)

How to read it:
- The **black line** is theory: for perfectly bell-shaped weather, disagreement rises with coupling. Even at zero coupling it is about 0.36. That floor is pure chance.
- Each **blue dot** is a real Philippine station. Each **hollow dot** is the same station after shuffling.
- The **vertical line** between them is the **excess**: the real signal the one-variable rule misses.
- The excess grows with coupling: small at Manila (0.27), large at Aparri (0.83).
- **Iba** sits far above the rest. In 2011–2024 it flags only 0.7% of days instead of 5%, which points to a station change. The full study tests every station for such breaks (see 1.9).

## 1.7 Training and testing over time

```mermaid
gantt
    title Baseline vs test period (per station)
    dateFormat YYYY
    axisFormat %Y
    section Learn normal
    Baseline 1991–2010 - fit z-scores, models, 5% thresholds :a1, 1991, 2011
    section Check on unseen years
    Test 2011–2024 - flag days, measure disagreement :a2, 2011, 2025
```

Thresholds are fixed on the baseline and then applied unchanged to years the models never saw. This also exposes station problems: if a station flags far from 5% in the test years, something about the station changed.

## 1.8 The full pipeline and what we found so far

![Topic 1 pipeline](figures/fig3_climate_pipeline.png)

**Where the stations are, coloured by coupling:**

![Philippine stations](figures/fig7_station_map.png)

**Local check on 31 stations** (simplified: temperature and dewpoint only, 10 shuffles per station):

![Philippine local check](figures/fig5_ph_local_check.png)

- The joint rule beats chance at **28 of 31** stations.
- The excess rises with coupling: rank correlation **0.73**.
- Coupling is weakest at Manila (0.27) and strongest in northern Luzon (Aparri, 0.83).

**International check on 12 cities (ERA5 reanalysis):** signal above chance in 8 of 12 cities, rank correlation with coupling 0.82. Same pattern, so it is not a Philippine quirk.

![International validation](figures/fig4_climate_results.png)

## 1.9 What the result means, and its limits

**Meaning:** a one-variable indicator is adequate where coupling is weak (Manila) and misses real signal where coupling is strong (northern Luzon). The study turns this into a station-by-station map.

**Limits:**
- The local check is simplified. The full study adds wind and rainfall and all five models.
- Some stations changed over time (Iba 0.7%, Dumaguete 24% flag rates in 2011–2024). We will test for breaks, drop or split broken records, and cross-check each station against ERA5.
- "Unusual" means rare for that station's own 1991–2010 climate. It measures rarity, not damage.

---

# Topic 2: One-class stress scoring from leaf spectra

## 2.1 The question

> Can a model that learns what a healthy leaf looks like rank plants by heat and drought stress?

## 2.2 What a leaf spectrum is

A leaf spectrometer measures how much light a leaf reflects at about 2,000 wavelengths, from visible light (400 nm) to shortwave infrared (2,400 nm).

![Leaf spectrum anatomy](figures/explainer/t2_a_spectrum.png)

*Illustration of typical shapes, not measured data.*

| Region | What controls it | What drought does |
|---|---|---|
| Visible (400–700 nm) | Pigments, mainly chlorophyll: absorbs red and blue, reflects some green | Less chlorophyll, so more red is reflected |
| Red edge (≈ 700–750 nm) | The jump from absorbing to reflecting | Shifts to shorter wavelengths |
| Near-infrared (750–1,300 nm) | Internal leaf structure scatters light | Damaged structure reflects a little less |
| Shortwave infrared (1,300–2,400 nm) | Water absorbs strongly near 1,450 and 1,940 nm | Less water, so the dips get shallower |

**Simple indices use only 2 of the ~2,000 wavelengths** (orange lines):
- NDVI = (R800 − R670) / (R800 + R670), sensitive to green biomass
- NDWI = (R860 − R1240) / (R860 + R1240), sensitive to leaf water

They also use one threshold for every species. Our model uses the whole curve and learns a separate "healthy" for each species and day.

## 2.3 The one-class idea

Supervised models need many leaves labelled "stressed" for every species. Those labels rarely exist. But every plant experiment already has **healthy control plants**.

![One-class idea](figures/explainer/t2_b_oneclass.png)

*Illustration, synthetic data.*

1. Fit the model on healthy controls only (grey).
2. Draw the alarm line so that 10% of healthy plants fall outside it (a 10% false-alarm rate).
3. Score every other plant by how far it drifts. Stressed plants (violet) drift further as the drought goes on.

This is **one-class** learning: the model sees only one class, healthy, during training.

## 2.4 The score has two parts

First, **PCA** squeezes ~2,000 wavelengths into **5 summary patterns** found in the healthy leaves. Then the score asks two questions:

![Two parts of the score](figures/explainer/t2_c_two_parts.png)

*Illustration, synthetic data.*

- **Mahalanobis distance inside the healthy patterns** (point A): the leaf follows the healthy patterns but sits at an unusual place along them. We use the Ledoit-Wolf covariance estimate, which stays stable with few plants.
- **Reconstruction error** (point B): the 5 healthy patterns cannot rebuild this leaf well. Something new is going on that healthy leaves never show.

The two are combined into one stress score, fitted **per species and per measurement day**.

## 2.5 Models we compare

| Role | Model | Question it answers |
|---|---|---|
| **Primary** | PCA + Ledoit-Wolf Mahalanobis + reconstruction error | Is this leaf unusual compared with healthy leaves? |
| Non-linear one-class | Isolation Forest on healthy controls | Does dropping the shape assumption help? |
| Deep one-class | Autoencoder on healthy spectra | Do non-linear patterns help? |
| Water-focused | Primary model on shortwave-infrared bands only | Does a targeted reference beat NDWI? |
| Label-free | Robust PCA (Minimum Covariance Determinant) on all plants | What do we lose without healthy controls? |
| Cluster check | k-means, k = 2 | Do stressed and healthy plants separate on their own? |
| Baselines | NDVI, NDWI | The simple indices the score must beat |

## 2.6 How we grade the score honestly

**Stress labels are used only to grade, never to train.**

**Split by plant, not by leaf.** One plant gives many spectra. If spectra from the same plant land in both training and testing, the model "recognises" the plant and looks better than it is (leakage).

```mermaid
flowchart TB
    subgraph Wrong["Leaky split (by spectrum)"]
        P1["Plant 7<br/>spectra 1–10"] --> T1["Train: spectra 1–7"]
        P1 --> V1["Test: spectra 8–10"]
    end
    subgraph Right["Our split (by plant or plot)"]
        P2["Plants 1–6"] --> T2["Train"]
        P3["Plants 7–8"] --> V2["Test"]
    end
```

**AUC (area under the ROC curve)** = the chance that a randomly picked stressed plant scores higher than a randomly picked healthy one. 0.5 is a coin flip, 1.0 is perfect.

![What AUC means](figures/explainer/t2_d_auc.png)

*Illustration matched to the reported greenhouse AUCs (0.87 score, 0.76 NDVI), not the real score data.*

We also report:
- bootstrap 95% confidence intervals, resampling whole plants;
- corrected permutation tests, to check the result is not luck;
- the share of stressed plants caught at a fixed **10% false-alarm rate** (dashed line), which is what a trial station would use.

## 2.7 The pipeline and what we found so far

![Topic 2 pipeline](figures/fig1_leaf_pipeline.png)

![Topic 2 results](figures/fig2_leaf_results.png)

- **Greenhouse drought (7 species, 128 plants):** near chance in the first 2 weeks, so **no early-warning claim**. After 3+ weeks: AUC **0.87** [0.79, 0.93], beating NDVI by **+0.11** [0.01, 0.20].
- **Open-air field (5 tree species, 36 plots, 3 summers):** heat plus less rain gives AUC **0.65** [0.59, 0.70], level with NDWI (0.62). The score rises with the warming dose.

## 2.8 Limits

- It detects developed stress, not early warning.
- The apple dataset's treatment groups are still to be confirmed.
- We found no open Philippine leaf-stress dataset. The method is built to be refitted on any trial's own controls, including local crops (sili, labanos, sorghum, kalabasa relatives).

---

# 3. The two topics side by side

| | Topic 1 | Topic 2 |
|---|---|---|
| Learning type | Fully unsupervised | One-class (trained on healthy controls) |
| Unit of analysis | Station-day | Plant or plot |
| "Normal" learned from | Each station's 1991–2010 climate, per season | Healthy controls, per species and day |
| Core distance | Mahalanobis on seasonal z-scores | Mahalanobis + reconstruction error in PCA space |
| Fairness rule | Same 5% alert budget, minus a shuffle-based chance level | Plant-level split, fixed 10% false-alarm rate |
| Main metric | Disagreement above chance, its link to coupling | AUC vs NDVI / NDWI |
| Philippine data | Yes, 31 stations | Not yet |
| Status | Data downloaded, checked, tested | 2 datasets tested, 1 to confirm |

Topic 1 is the priority: it is fully unsupervised, local, and its data is ready.

---

# 4. Questions the panel may ask

**"PAGASA's heat index already combines temperature and humidity. What is the gap?"**
The heat index is a fixed formula for how hot it *feels*. It is the same everywhere and rises with both temperature and humidity, so a hot-and-*dry* day gets a low heat index even when it is rare and raises drought or fire risk. Our study asks a different question: is this combination rare for this station at this time of year? We do not replace the heat index. We measure where one-variable anomaly rules lose information.

**"Why not just use more variables in the box rule?"**
A box with more sides is still a box. It still ignores how the variables move together, which is the whole point (section 1.4).

**"How do you know the disagreement is not random?"**
We measure the chance level with the within-season shuffle and count only the excess (section 1.6). It is positive at 28 of 31 stations and grows with coupling (rank correlation 0.73).

**"Is the dataset sufficient?"**
Yes: 31 stations with ≥ 90% complete data, 366,557 station-days, about 620 baseline days per seasonal window against at most 14 parameters for a 4-variable Gaussian.

**"Where is the machine learning if the Gaussian already works?"**
The Gaussian is the simplest unsupervised model. The mixture, Isolation Forest and autoencoder test whether the finding holds when "normal" has curves or several modes. If only the deep model found an effect, we would not trust it.

**"Topic 2: why so few species?"**
Few public experiments have full-range spectra, a stress treatment with controls, plant IDs and an open licence. The model is fitted per species, so more species would not add data to any one model.

**"Topic 2: is it unsupervised?"**
It is one-class: it trains on healthy controls only and never sees a stressed label. That is why Topic 1, which uses no labe ls at all, is our priority.

---

# 5. Glossary

| Term | Meaning |
|---|---|
| Anomaly | A day (or leaf) that is rare compared with what the model learned as normal |
| Baseline / test period | 1991–2010 is used to learn normal; 2011–2024 is used to check |
| Seasonal z-score | How many standard deviations a value is from normal for that time of year |
| Coupling | How strongly temperature and humidity move together; average absolute correlation within season |
| Mahalanobis distance | Distance that accounts for how variables vary and move together |
| Alert budget | The share of days a rule may flag (5% here) |
| Within-season shuffle | Mixing dewpoint values across years within a month to remove coupling and measure chance |
| Excess | Observed disagreement minus chance disagreement |
| PCA | Finds a few summary patterns that explain most of the variation |
| Reconstruction error | How badly the summary patterns rebuild a sample |
| One-class learning | Training on one class only (healthy) and flagging what differs |
| AUC | Chance a stressed plant scores above a healthy one; 0.5 = coin flip |
| NDVI / NDWI | Two-wavelength indices for greenness and leaf water |
| GSOD | NOAA Global Surface Summary of the Day, daily station weather |
| ERA5 | A global weather reanalysis, used as a cross-check |

---

*Figures in `figures/explainer/` are made by `figures/make_explainer_figs.py`. Topic 1 explainer figures use real NOAA data. Topic 2 explainer figures are labelled illustrations.*

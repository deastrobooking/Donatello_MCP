Here’s a compact, practical toolkit for making synthetic datasets—what to use, when, and how—with bite-size code you can drop into projects.

# 1) Pick a method by data type & goal

**Tabular (single table)**

* **Quick baselines:** `sklearn.datasets.make_*` (classification/regression clusters, moons, blobs).
* **Imbalanced labels:** SMOTE/ADASYN/Borderline-SMOTE (but only for train folds).
* **Distribution-faithful:** Copulas (Gaussian/Vine), **SDV**’s `GaussianCopula`, **CTGAN/TVAE** for non-Gaussian & mixed types.
* **Privacy-constrained:** Train copulas/CTGAN with DP-SGD; or post-hoc privacy audits (MIA, k-map).

**Relational (multi-table)**

* **SDV Relational** (learn joint distribution + foreign-key constraints).

**Time series**

* **Stochastic sims:** ARIMA/SARIMA/state-space; bootstrapped residuals.
* **Deep generative:** **TimeGAN**, **RGAN**, **C-RNN-GAN** (preserve dynamics + correlations).
* **Scenario sims:** Agent- or physics-based simulators (queues, power/solar, grid, traffic).

**Text & code**

* **LLM synthesis:** Few-shot prompts with schema/label rules; add retrieval constraints to keep on-domain.
* **Augmentation:** Back-translation, paraphrase, synonym swap with POS/NER constraints.

**Images & audio**

* **Augmentations:** flips/rotations/crops, CutMix/MixUp, RandAugment; audio time-stretch/pitch-shift.
* **Generative:** Diffusion (Stable Diffusion variants), class-conditional GANs/VAEs.

**Programmatic / rules**

* **Faker/Mimesis** for PII-safe identities; **property-based** generation (QuickCheck/Hypothesis) with invariants and grammars.
* **Combinatorial coverage:** t-wise covering arrays for config testing and rare edge cases.
* **Fuzzing** for parsers/APIs (grammar- or mutation-based).

**Domain simulators (example: energy/solar)**

* **PV/electrical:** Use **pvlib** + TMY weather to simulate irradiance → PV output & inverter clipping; queue/gen-dispatch sims for ESS.

---

# 2) Minimal patterns (copy-paste)

### A) Tabular: learn & sample with SDV (copula)

```python
# pip install sdv pandas
import pandas as pd
from sdv.single_table import GaussianCopulaSynthesizer
from sdv.metadata import SingleTableMetadata

df = pd.read_csv("real_data.csv")
meta = SingleTableMetadata()
meta.detect_from_dataframe(df)
synth = GaussianCopulaSynthesizer(meta, enforce_min_max_values=True)
synth.fit(df)

synthetic = synth.sample(num_rows=50_000)
synthetic.to_parquet("synthetic.parquet")
```

**Tips**

* Add constraints (uniqueness, ranges, FK lookups) via `Constraints`; validate with `sdmetrics` (KS, TVD, correlation).

### B) Time series: quick ARIMA bootstrap

```python
# pip install statsmodels pandas numpy
import numpy as np, pandas as pd
from statsmodels.tsa.arima.model import ARIMA

y = pd.read_csv("series.csv", parse_dates=['ts'], index_col='ts')['value'].asfreq('H').interpolate()
model = ARIMA(y, order=(2,0,2)).fit()
sim = model.simulate(nsimulations=24*30, anchor='end', repetitions=100)  # 100 synthetic months
sim.to_csv("synthetic_timeseries.csv")
```

### C) LLM-made labeled text (few-shot)

Draft a **schema-locked** prompt (JSON output, class set, length bounds), then post-filter:

```
Task: Generate 5,000 customer-support emails with labels in {billing, tech, cancel}.
Constraints:
- JSON lines: {"text": "...","label":"billing"}
- No PII; product names from {A,B,C}; lengths 40–160 words.
- Class balance 1:1:1; include 10% edge cases (ambiguous wording).
Few-shot:
1) {"text": "I was double charged...", "label":"billing"}
2) {"text": "The app crashes on login...", "label":"tech"}
...
```

After generation: dedupe (MinHash), toxicity/PII screen, label consistency checks.

### D) Programmatic + constraints (Hypothesis)

```python
# pip install hypothesis
from hypothesis import strategies as st
from hypothesis import given

user = st.fixed_dictionaries({
	"age": st.integers(min_value=18, max_value=90),
	"state": st.sampled_from(["CA","MI","TX"]),
	"plan": st.sampled_from(["Basic","Pro","Enterprise"])
}).filter(lambda u: not (u["state"]=="CA" and u["plan"]=="Basic"))  # example constraint

@given(user)
def test_invariants(u):
		assert 18 <= u["age"] <= 90
```

Use the strategy to **emit** data for training or to fuzz APIs with invariants.

---

# 3) Quality, privacy, and realism checklist

**Design**

* Write a **data spec**: schema, units, allowed ranges, dependencies, and label semantics.
* Encode **hard constraints** (unique IDs, FK integrity, monotonicity, sums=totals).

**Fidelity**

* Compare marginals (KS), correlations, pairwise MI, PCA/UMAP overlap, calibration curves.
* Utility test: train downstream model on real vs. synthetic; evaluate on a **held-out real** test set.

**Coverage**

* Rare modes: targeted augmentation or t-wise generation to hit long-tail combos.
* Drift: check distance (Wasserstein/EMD) per feature and per subgroup.

**Privacy**

* k-map & nearest-neighbor distance to nearest real record; run membership-inference probes.
* Prefer **DP** training when regulations require it; drop/quasi-identify, then bucket.

**Label integrity**

* For simulators: labels are ground truth by construction—document equations/logic.
* For LLM text: add **second-pass validators** (regex/grammar/NER) and **spot-audit** with humans.

---

# 4) Choosing quickly (rule-of-thumb)

* **Small/clean tabular + constraints:** Copulas (SDV) → add constraints → audit.
* **Mixed types/non-Gaussian or many categoricals:** CTGAN/TVAE.
* **Multi-table:** SDV Relational.
* **Time series:** ARIMA/state-space if interpretable; TimeGAN if complex dynamics.
* **Text/code:** LLM with schema + post-filters; add retrieval for on-domain style.
* **Images/audio:** Strong augmentations first; diffusion/GANs if you need new content.
* **Strict privacy:** DP-trained generators or domain simulators.

---

# 5) Solar/energy example seeds (optional)

* Generate irradiance + PV outputs with **pvlib** using TMY weather, add clipping/soiling/temperature models; label inverter states/faults from rules.
* Simulate ESS dispatch under TOU tariffs to label “charge/discharge/idle.”
* Combine with **Faker** customer metadata + electrical panel constraints for end-to-end synthetic projects.

---

If you tell me your target domain (tabular/time-series/text/etc.), constraints, and why you need synthetic data (class balancing, privacy, pretraining, robustness), I’ll sketch a tailored recipe and a ready-to-run script.

# How far does one human walk in a lifetime?

*A whole-life pedometer reading for one average person: 130.5 million steps, 91,325 km, 2.28 laps of the equator — and 23.8% of the way to the Moon.*

| Film | What it measures |
|---|---|
| [![preview](media/preview.webp)](media/astra-lifetime-walk.mp4) | One average human, walking from the 1st birthday to age 73 at 4,961 steps a day with a 0.70 m step. The distance is first wrapped around the Earth, then laid out at true scale towards the Moon. |

**Contents** · [Abstract](#abstract) · [Findings](#findings) · [1. Background](#1-background) · [2. Methods](#2-methods) · [3. Results](#3-results) · [4. Robustness](#4-robustness) · [5. Community review](#5-community-review) · [6. Limitations](#6-limitations) · [Reproduce it](#reproduce-it) · [FAQ](#faq) · [Statements](#statements) · [References](#references)

---

## Abstract

Most people never add up their steps. ASTRA 6.3 was asked to do it for a whole life. The model took the global mean daily step count from the largest smartphone study published to date (Althoff et al., 2017; 717,527 people in 111 countries), multiplied it by 72 years of walking and an average step length, and compared the result with two fixed lengths: the Earth's equator and the mean Earth–Moon distance.

An average lifetime comes to **≈130.5 million steps** and **≈91,325 km**. That is enough to walk around the Earth **2.28 times**, but only **23.8%** of the way to the Moon. At the same pace, finishing the trip to the Moon would take **303 years**. The answer depends linearly on two inputs, so a full sensitivity table is given in §4: for the usual range of habits the figure lands between **12% and 82%**, and nobody in the table gets there.

## Findings

| # | Finding | Value |
|---|---|---|
| F1 | Steps in one average lifetime (age 1 → 73) | **130,464,378** |
| F2 | Distance walked | **91,325 km** |
| F3 | Laps of the equator (40,075 km) | **2.28** |
| F4 | Share of the mean Earth–Moon distance (384,400 km) | **23.8%** |
| F5 | Age at the 1st lap / 2nd lap | **33 / 64** |
| F6 | Years needed to reach the Moon at this pace | **303** |
| F7 | Steps per day needed to reach the Moon in 72 years | **≈20,900** |

---

## 1. Background

The comparison uses five fixed inputs. Only the first two are about people; the rest are geometry.

| Parameter | Value | Source |
|---|---|---|
| Mean steps per day | 4,961 | Althoff et al., *Nature* 547, 2017 |
| Step length | 0.70 m | typical adult value, see §4 |
| Walking years | 72 (1st birthday → 73) | round life-expectancy figure |
| Equatorial circumference | 40,075 km | WGS-84 |
| Mean Earth–Moon distance | 384,400 km | NASA lunar fact sheet |

The step count is a smartphone count. A phone records only the steps taken while it is carried, so the real figure is probably somewhat higher. §4 shows what happens if it is.

## 2. Methods

```mermaid
flowchart LR
    A[steps per day<br/>4,961] --> C[× 365.25 × 72 years]
    C --> D[lifetime steps<br/>130.5 M]
    D --> E[× 0.70 m step]
    E --> F[distance<br/>91,325 km]
    F --> G[÷ 40,075 km<br/>laps of Earth]
    F --> H[÷ 384,400 km<br/>share of the Moon trip]
    F --> I[sensitivity grid<br/>5 × 3 settings]
```

The whole calculation is three multiplications and two divisions; it lives in [`analysis/lifetime_walk.py`](analysis/lifetime_walk.py). Leap years are handled with 365.25 days per year. No model weights were harmed.

## 3. Results

![distance over a lifetime](figures/01-lifetime.png)

**Figure 1.** Distance walked against age. The first lap of the equator is completed at **33**, the second at **64**. By 73 the walker is just over a quarter of the way into a third lap.

![to the Moon at true scale](figures/03-to-the-moon.png)

**Figure 2.** The same distance laid out at true scale between the Earth and the Moon. The gold bar is the whole life.

| Milestone | Age |
|---|---|
| 10,000 km | 8.9 |
| 1 lap of the equator | 32.6 |
| 2 laps of the equator | 64.2 |
| End of the walk | 73 |
| Arrival at the Moon | 304 (projected) |

## 4. Robustness

The two human inputs were varied over the ranges people actually report: 3,000–15,000 steps a day and 0.60–0.80 m per step. Results are in [`data/sensitivity.csv`](data/sensitivity.csv).

![sensitivity](figures/02-sensitivity.png)

**Figure 3.** Share of the way to the Moon after 72 years, for every combination. The bold cell is the baseline.

| Habit | Steps/day | % to the Moon |
|---|---|---|
| Mostly sitting | 3,000 | 14% |
| Global average (baseline) | 4,961 | **24%** |
| Popular estimate | 7,500 | 36% |
| "10,000 a day" | 10,000 | 48% |
| Postman | 15,000 | 72% |

Even the most active cell (15,000 steps, long 0.80 m stride) stops at 82%. Reaching the Moon in one life needs about 20,900 steps every day from the first birthday on, including that one.

## 5. Community review

| Objection | Response |
|---|---|
| "Phones are left on tables, so 4,961 is too low." | Probably true. The 7,500 row covers it: 36%, still not the Moon. |
| "Children have shorter steps." | Also true, and it lowers the total. The 0.60 m column covers it. |
| "You can't walk to the Moon." | Correct. The model has been informed. |
| "What about stairs?" | Stairs count as steps and go nowhere horizontally. They are included and help nobody. |

## 6. Limitations

- One global average stands in for 8 billion people. Individual totals will differ by a factor of several.
- Step length is held constant over a whole life.
- Walking years start at 1 and stop at 73; real lives start walking later and often go on longer.
- The Earth–Moon distance varies between about 363,000 and 405,500 km over a month. Using perigee would give 25.1%; apogee, 22.5%.

## Reproduce it

```bash
pip install -r requirements.txt
python analysis/lifetime_walk.py      # headline numbers + data/sensitivity.csv
python figures/make_figures.py        # figures 1-3
cd film && python sound.py && python render.py out.mp4   # the film, ~22 s at 30 fps
```

## FAQ

**Is this my number?** No, it's the average. Multiply your own daily steps by 26,300 and your step length in metres, then divide by 1,000 for kilometres.

**Why 73?** It is a round figure close to the global life expectancy.

**Does running count?** Yes. Running steps are longer, which helps a little.

**Will ASTRA walk the rest of the way?** No.

## Statements

**Data.** All inputs are published figures listed in §1. All outputs are in `data/`.
**Code.** MIT.
**Conflicts of interest.** The authors own shoes.

## References

1. Althoff, T., Sosič, R., Hicks, J. L., King, A. C., Delp, S. L., & Leskovec, J. (2017). Large-scale physical activity data reveal worldwide activity inequality. *Nature*, 547, 336–339.
2. NASA Goddard Space Flight Center. Moon fact sheet: mean Earth–Moon distance 384,400 km.
3. National Imagery and Mapping Agency (2000). *World Geodetic System 1984*, TR8350.2.

---

<sub>ASTRA 6.3 / GPT-6.3 is a staged concept used for entertainment content. The film and this repository were made by a person with ordinary tools; the arithmetic and sources are real.</sub>

# Results Interpretation

## 1. Aim and Scope

This short analysis evaluates projected changes in daily near-surface temperature and precipitation over the region 43-46 degrees north and 10-13 degrees east. It uses the CMIP6 historical experiment for 1990-2014 and SSP3-7.0 projections for 2071-2100 and 2091-2100.

The selected model is `MRI-ESM2-0`, using the daily `r1i1p1f1` native-grid output available through the Copernicus Climate Data Store. This is a single-model exploratory workflow, not a robust multi-model projection assessment.

Periods analyzed:

- Historical reference period: 1990-2014
- Late-century comparison period: 2091-2100
- Extended future period for precipitation extremes: 2071-2100

The analysis uses the regional mean daily time series over the selected 3 by 3 model grid cells. Grid cells were averaged with cosine-latitude weighting.

## 2. Data Processing

Temperature was converted from Kelvin to degrees Celsius:

$$
T_{^\circ C} = T_K - 273.15
$$

Precipitation was converted from flux units to daily depth:

$$
P_{\mathrm{mm/day}} = P_{\mathrm{kg\,m^{-2}\,s^{-1}}} \times 86400
$$

Regional means were computed as:

$$
\bar{x}(t) = \frac{\sum_i x_i(t)\cos(\phi_i)}{\sum_i \cos(\phi_i)}
$$

where \(x_i(t)\) is the daily value at grid cell \(i\), and \(\phi_i\) is the latitude of that grid cell.

## 3. Temperature Changes

The projected warming signal is strong and consistent across the year.

| Period | Mean daily temperature | Annual mean temperature | Annual standard deviation |
|---|---:|---:|---:|
| 1990-2014 | 13.91 degC | 13.91 degC | 0.61 degC |
| 2091-2100 | 17.12 degC | 17.11 degC | 0.43 degC |

The annual mean temperature increases by:

$$
\Delta T = 17.11 - 13.91 = 3.21\,^\circ C
$$

This corresponds to a relative increase of about 23.0 percent when expressed relative to the historical annual mean in degrees Celsius. The statistical evidence for warming is very strong:

- Welch's t-test on annual means: \(p \approx 5.0 \times 10^{-15}\)
- Mann-Whitney test: \(p \approx 5.0 \times 10^{-6}\)
- Kolmogorov-Smirnov test on daily distributions: \(p \approx 1.4 \times 10^{-79}\)

![Annual temperature comparison](../outputs/figures/annual_temperature_comparison.png)

The monthly climatology shows warming in every month. The largest absolute differences appear during the warm half of the year, especially from late spring through early autumn.

![Monthly temperature climatology](../outputs/figures/monthly_temperature_climatology.png)

The full daily distribution is shifted toward higher temperatures under SSP3-7.0.

![Daily temperature distribution](../outputs/figures/daily_temperature_distribution.png)

## 4. Mean Precipitation and Variability

Mean annual precipitation changes only slightly between the historical and late-century periods.

| Period | Mean daily precipitation | Annual total precipitation | Annual standard deviation |
|---|---:|---:|---:|
| 1990-2014 | 2.13 mm/day | 779.34 mm/year | 107.88 mm/year |
| 2091-2100 | 2.16 mm/day | 789.44 mm/year | 155.22 mm/year |

The mean annual total changes by:

$$
\Delta P = 789.44 - 779.34 = 10.09\,\mathrm{mm/year}
$$

or about:

$$
\frac{10.09}{779.34} \times 100 \approx 1.3\%
$$

This change is not statistically significant when annual precipitation totals are compared:

- Welch's t-test: \(p \approx 0.85\)
- Mann-Whitney test: \(p \approx 0.96\)
- Levene test for variance change: \(p \approx 0.21\)

However, the variance ratio of future to historical annual precipitation is about 2.07, suggesting larger interannual variability in this single-model projection, even though this variance change is not statistically significant at conventional thresholds.

![Annual precipitation comparison](../outputs/figures/annual_precipitation_comparison.png)

The monthly climatology suggests that changes are not uniform across the year. Some months show increases and others show decreases, so the annual total hides seasonal compensation.

![Monthly precipitation climatology](../outputs/figures/monthly_precipitation_climatology.png)

The daily precipitation distribution remains strongly skewed, as expected for precipitation. The daily distribution test suggests possible distributional change:

- Kolmogorov-Smirnov test on daily values: \(p \approx 1.6 \times 10^{-5}\)

This result should be interpreted carefully because daily precipitation values are temporally autocorrelated, and the test is used here only as screening evidence for distributional change.

![Daily precipitation distribution](../outputs/figures/daily_precipitation_distribution.png)

## 5. Precipitation Extremes

Precipitation extremes were analyzed using annual maximum daily precipitation. For each year \(y\), the annual maximum is:

$$
M_y = \max(P_{d,y})
$$

where \(P_{d,y}\) is daily precipitation on day \(d\) in year \(y\).

The historical and future annual maxima show an increase:

| Period | Mean annual maximum daily precipitation | Standard deviation |
|---|---:|---:|
| 1990-2014 | 28.70 mm/day | 7.45 mm/day |
| 2071-2100 | 32.88 mm/day | 8.15 mm/day |

The change is:

$$
\Delta M = 32.88 - 28.70 = 4.19\,\mathrm{mm/day}
$$

or:

$$
\frac{4.19}{28.70} \times 100 \approx 14.6\%
$$

Statistical tests give mixed evidence and should be interpreted as suggesting, rather than proving, an increase:

- Welch's t-test: \(p \approx 0.052\)
- Mann-Whitney test: \(p \approx 0.045\)
- Kolmogorov-Smirnov test: \(p \approx 0.021\)
- Levene variance test: \(p \approx 0.49\)

The interpretation is that the annual-maximum comparison is close to the conventional 5 percent threshold under a parametric test, while non-parametric and distributional tests are consistent with a possible shift. Given the single-model design and short samples, this should be presented as an indicative increase.

## 6. Extreme Value Model

Annual maximum daily precipitation for 2071-2100 was fitted with a Generalized Extreme Value distribution:

$$
G(z) = \exp \left\{ - \left[1 + \xi \left(\frac{z-\mu}{\sigma}\right)\right]^{-1/\xi} \right\}
$$

where:

- \(\mu\) is the location parameter
- \(\sigma > 0\) is the scale parameter
- \(\xi\) is the shape parameter

The fitted SciPy parameters were:

- Shape: 0.129
- Location: 29.55 mm/day
- Scale: 7.13 mm/day

Return levels were estimated using:

$$
z_T = G^{-1}\left(1 - \frac{1}{T}\right)
$$

where \(T\) is the return period in years.

| Return period | Return level | Bootstrap 5-95 percent interval |
|---:|---:|---:|
| 2 years | 32.10 mm/day | 29.51-36.92 mm/day |
| 5 years | 39.27 mm/day | 36.10-43.05 mm/day |
| 10 years | 43.47 mm/day | 39.41-47.63 mm/day |
| 20 years | 47.14 mm/day | 41.65-51.88 mm/day |
| 50 years | 51.40 mm/day | 42.65-58.25 mm/day |
| 100 years | 54.27 mm/day | 43.51-64.11 mm/day |

![GEV return levels](../outputs/figures/gev_return_levels_pr_2071-2100.png)

The confidence intervals widen at longer return periods, which is expected because the fitted distribution is extrapolated beyond the 30-year sample. The 10-year and 20-year return levels are therefore more defensible as main results; the 50-year and 100-year levels should be treated as indicative extrapolations.

## 7. Interpretation for Integrated Water Services

For water service adaptation, the most relevant finding is not a strong increase in mean annual precipitation. Instead, the signal is more nuanced:

- Temperature increases substantially and robustly, implying higher evaporative demand and potential pressure on water availability.
- Mean annual precipitation changes only slightly and is not statistically significant in this single-model analysis.
- Precipitation extremes show an indicative increase relative to mean precipitation, suggesting possible higher stress on drainage, stormwater management, combined sewer overflow control, and flood-risk planning.
- Larger projected annual precipitation variability may matter operationally, even if it is not statistically significant here.

This pattern is consistent with a planning problem where average water inputs may not change dramatically, but system design and operation must become more robust to heat and intense rainfall events.

## 8. Statistical Significance and Caution

The tests used here are useful screening tools, but the results should be interpreted with care:

- Only one CMIP6 model was analyzed.
- The historical and future periods have different lengths.
- Daily values are autocorrelated, so significance tests on daily distributions may overstate effective sample size.
- Extreme value estimates are based on 30 annual maxima, which is acceptable for an exploratory exercise but still uncertain.
- The analysis uses regional mean precipitation, which can smooth local extremes.

For a fuller research analysis, the next step would be to extend the workflow to multiple CMIP6 models and compare uncertainty across models.

## 9. Main Takeaways

1. The regional temperature signal is clear: approximately +3.21 degC by 2091-2100 under SSP3-7.0.
2. Mean annual precipitation changes only slightly, about +1.3 percent, and is not statistically significant.
3. Annual maximum daily precipitation shows an indicative increase of about 14.6 percent in 2071-2100.
4. Extreme precipitation return levels may be relevant for water infrastructure adaptation, but long return periods are uncertain with a 30-year annual-maximum sample.
5. The workflow is reproducible and should be extended to multi-model CMIP6 analysis before robust operational conclusions are drawn.

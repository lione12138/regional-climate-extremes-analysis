# High-Resolution Climate Scenario Analysis for Water Service Adaptation

Liuhuang Luo
Exploratory analysis based on CMIP6 SSP3-7.0 daily data

---

## Task

- Analyze daily temperature and precipitation for 43-46 N, 10-13 E
- Compare 1990-2014 with 2091-2100
- Analyze precipitation extremes for 2071-2100
- Assess statistical significance of projected changes

---

## Data and Model Choice

- Data source: Copernicus Climate Data Store, CMIP6 projections
- Model: MRI-ESM2-0
- Scenario: SSP3-7.0
- Ensemble member: r1i1p1f1
- Variables:
  - Near-surface air temperature, `tas`
  - Precipitation, `pr`

Note: MRI-ESM2-0 was selected because it provides the required daily historical and SSP3-7.0 data for both variables.

---

## Region and Workflow

- Region: 43-46 N, 10-13 E
- Native model grid returned 3 by 3 grid cells
- Workflow:
  1. Download daily CMIP6 data
  2. Convert units
  3. Compute regional mean series
  4. Compare mean, variability, and distributions
  5. Fit extreme value model to annual precipitation maxima

---

## Key Equations

Temperature:

$$T_{^\circ C} = T_K - 273.15$$

Precipitation:

$$P_{\mathrm{mm/day}} = P_{\mathrm{kg\,m^{-2}\,s^{-1}}} \times 86400$$

Regional mean:

$$\bar{x}(t) = \frac{\sum_i x_i(t)\cos(\phi_i)}{\sum_i \cos(\phi_i)}$$

---

## Temperature: Annual Change

![Annual temperature comparison](../../outputs/figures/annual_temperature_comparison.png)

- Historical annual mean: 13.91 degC
- Future annual mean: 17.11 degC
- Change: about +3.2 degC
- Annual aggregates support warming; daily distributions are supporting evidence

---

## Temperature: Seasonal Pattern

![Monthly temperature climatology](../../outputs/figures/monthly_temperature_climatology.png)

- Warming occurs in all months
- Strong warm-season signal
- Daily temperature distribution shifts clearly toward warmer values

---

## Mean Precipitation

![Annual precipitation comparison](../../outputs/figures/annual_precipitation_comparison.png)

- Historical annual total: 779 mm/year
- Future annual total: 789 mm/year
- Change: +10 mm/year, about +1.3 percent
- Annual total change is not statistically significant

---

## Precipitation Distribution

![Monthly precipitation climatology](../../outputs/figures/monthly_precipitation_climatology.png)

- Annual total hides seasonal compensation
- Future annual variability is larger in this model
- Monthly differences show seasonal redistribution; raw daily tests should be interpreted carefully because of autocorrelation

---

## Extreme Precipitation

Annual maximum daily precipitation:

$$M_y = \max(P_{d,y})$$

Results:

- Historical mean annual maximum: 28.70 mm/day
- Future mean annual maximum: 32.88 mm/day
- Change: +4.19 mm/day, about +14.6 percent
- Mann-Whitney p-value: about 0.045
- KS p-value: about 0.021

---

## GEV Model

Generalized Extreme Value distribution:

$$
G(z) = \exp \left\{ - \left[1 + \xi \left(\frac{z-\mu}{\sigma}\right)\right]^{-1/\xi} \right\}
$$

Return level:

$$z_T = G^{-1}\left(1 - \frac{1}{T}\right)$$

Fitted to 2071-2100 annual maximum daily precipitation.

---

## Return Levels

![GEV return levels](../../outputs/figures/gev_return_level_comparison_10-20yr.png)

- 10-year return level: 43.5 mm/day
- 20-year return level: 47.1 mm/day
- Longer return periods are not emphasized because they require extrapolation from short samples

---

## Interpretation for Water Services

- Temperature rise is robust and operationally relevant
- Mean annual precipitation change is small and uncertain
- Extreme daily precipitation shows a clearer increase
- Implications:
  - Higher stress on stormwater and drainage systems
  - Possible increase in combined sewer overflow risk
  - Stronger need for adaptive infrastructure design

---

## Limitations

- Single CMIP6 model
- Different historical and future comparison lengths
- Daily values are autocorrelated
- Regional averaging can smooth local extremes
- GEV fit uses 30 annual maxima, so long return periods remain uncertain

---

## Takeaways

1. Temperature increases strongly: about +3.2 degC.
2. Mean annual precipitation changes little and is not significant.
3. Annual maximum daily precipitation increases by about 14.6 percent.
4. Extreme precipitation is more relevant than mean precipitation for adaptation.
5. The workflow is reproducible and ready to extend to multi-model analysis.

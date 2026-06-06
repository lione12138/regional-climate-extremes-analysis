# CMIP6 Climate Change Analysis for Integrated Water Service Adaptation

This project presents an exploratory analysis of high-resolution climate scenarios and their implications for adaptation in integrated water service systems.

Using `MRI-ESM2-0` historical output for 1990-2014 and SSP3-7.0 projections for 2071-2100 and 2091-2100, I analyzed daily temperature and precipitation over 43-46 degrees north and 10-13 degrees east. This is a single-model exploratory analysis, intended to demonstrate a reproducible workflow rather than provide a robust multi-model projection. The clearest signal is annual mean warming of about 3.2 degC by 2091-2100. Annual precipitation totals change little and are not statistically significant. Precipitation extremes show an indicative increase, but the GEV-based return levels should be interpreted cautiously because the annual-maximum samples are short.

## Task and Interpretation

Daily temperature and precipitation are taken from one CMIP6 model, using the historical experiment for 1990-2014 and SSP3-7.0 projections for 2071-2100 and 2091-2100.

Study domain and periods:

- Latitude: 43 to 46 degrees north
- Longitude: 10 to 13 degrees east
- Historical experiment: 1990-2014
- SSP3-7.0 late-century comparison period: 2091-2100
- SSP3-7.0 extended period for precipitation extremes: 2071-2100

The results should not be interpreted as a robust multi-model projection. They illustrate one model's response under SSP3-7.0 and provide a reproducible workflow for further multi-model extension.

## Study Region

![Study region map](outputs/maps/study_region_map.png)

## Workflow

![Workflow roadmap](Workflow%20Roadmap.png)

## Data and Model Choice

Data source:

- Copernicus Climate Data Store, CMIP6 daily projections

Selected model:

- Model: `MRI-ESM2-0`
- Historical experiment: `historical`
- Scenario experiment: `ssp370`
- Ensemble member: `r1i1p1f1`
- Grid label: `gn`
- Frequency: daily outputs
- Returned regional grid: 3 by 3 native-grid cells
- Variables: `tas` and `pr`

`MRI-ESM2-0` was selected because the CDS archive provides daily historical and SSP3-7.0 output for both required variables, allowing the historical and projected analyses to use the same model, ensemble member, and grid label. This is acceptable for the requested exploratory single-model exercise, but it is not a substitute for a multi-model climate projection assessment.

Variable definitions:

- `tas`: near-surface air temperature
- `pr`: precipitation flux

## Methods

Preprocessing:

- Temperature conversion: `tas_K - 273.15 = tas_degC`
- Precipitation conversion: `pr_kg m-2 s-1 * 86400 = pr_mm/day`
- Regional averaging: cosine-latitude weighted mean over the 3 by 3 grid cells

Mean and variability analysis:

- Compare annual and seasonal statistics between 1990-2014 and 2091-2100
- Use annual aggregates for statistical testing where possible

Extreme precipitation analysis:

- Use annual maximum daily precipitation for 2071-2100
- Fit a Generalized Extreme Value distribution to the 30 annual maxima
- Emphasize 10-year and 20-year return levels; 50-year and 100-year levels are reported as indicative extrapolations

## Key Results

Main single-model results:

- **Temperature:** annual mean increases by about **3.2 degC** by 2091-2100.
- **Mean precipitation:** annual total increases by about **1.3 percent**, but this change is **not statistically significant**.
- **Extreme precipitation:** annual maximum daily precipitation shows an **indicative increase** of about **14.6 percent** in 2071-2100.
- **GEV return levels:** projected 10-year and 20-year daily precipitation return levels are about **43.5 mm/day** and **47.1 mm/day**. Longer return periods, especially 100 years, should be treated as uncertain extrapolations from a short sample.

| Quantity | Historical | Future | Interpretation |
|---|---:|---:|---|
| Annual mean temperature | 13.91 degC | 17.11 degC | Clear warming signal |
| Annual precipitation total | 779 mm/year | 789 mm/year | Small, not significant |
| Annual maximum daily precipitation | 28.70 mm/day | 32.88 mm/day | Suggestive increase |
| 10-year return level | - | 43.5 mm/day | GEV estimate, 2071-2100 |
| 20-year return level | - | 47.1 mm/day | GEV estimate, 2071-2100 |

![Monthly temperature climatology](outputs/figures/monthly_temperature_climatology.png)

![Monthly precipitation climatology and difference](outputs/figures/monthly_precipitation_climatology.png)

![Annual maximum precipitation comparison](outputs/figures/annual_max_precipitation_boxplot.png)

![GEV return level comparison](outputs/figures/gev_return_level_comparison_10-20yr.png)

## Uncertainty and Limitations

- This is a **single-model** analysis and should be treated as a workflow demonstration.
- The historical and future comparison periods have different lengths.
- Daily values are temporally autocorrelated; daily distribution tests are interpreted only as screening evidence.
- The annual maximum precipitation comparison uses 25 historical maxima and 30 future maxima.
- GEV return levels beyond 20-30 years involve extrapolation from a short annual-maximum sample.
- Regional averaging can smooth local precipitation extremes.
- Multi-model analysis is needed before drawing robust conclusions for operational water service planning.

## Implications for Integrated Water Service Adaptation

- Warming may increase evaporative demand and seasonal water stress.
- Limited change in annual rainfall does not imply unchanged operational risk.
- Indicative increases in daily extremes may stress drainage systems, combined sewer systems, urban flooding management, and reservoir operation rules.
- A practical next step is to apply the same workflow to a multi-model ensemble and translate climate indicators into water-system stress indicators.

## Research Tasks

1. Download daily precipitation and temperature output for the historical and SSP3-7.0 periods over the target region.
2. Characterize changes in mean and variability of temperature and precipitation between the two periods.
3. Download daily precipitation for 2071-2090 and analyze precipitation extremes for 2071-2100 using an extreme value model.
4. Test whether changes between the historical and projected periods are statistically significant.
5. Prepare a short video presentation, maximum 10 minutes, explaining the analysis and results.

## Reproducibility

Main commands:

```powershell
python scripts/download_cmip6.py
python scripts/preprocess_cmip6.py
python scripts/analyze_climate_changes.py
python scripts/analyze_precipitation_extremes.py
python scripts/create_dem_maps.py
python scripts/create_pptx.py
```

## Data Source

The data source is the Copernicus Climate Data Store, using the CMIP6 daily climate projection archive.

Target variables:

- Daily precipitation: `pr`
- Near-surface air temperature: `tas`

Target experiments:

- `historical`
- `ssp370`

## Environment

Recommended Python version:

```text
Python 3.10 or newer
```

Recommended packages:

```text
xarray
netCDF4
h5netcdf
dask
numpy
pandas
scipy
statsmodels
matplotlib
cartopy
cdsapi
jupyter
```

These will be formalized in `requirements.txt` or `environment.yml` when the download route is confirmed.

## CDS API Setup

The CDS API requires a personal Copernicus Climate Data Store account, a personal access token, and acceptance of the dataset terms of use. See `docs/cds_api_setup.md` for the local setup steps.

After the API token and dataset licence are configured, run:

```powershell
python scripts/download_cmip6.py --smoke-test
python scripts/download_cmip6.py
```

## Analysis Plan

### 1. Data Download

Download daily precipitation and near-surface air temperature for:

- 1990-2014
- 2071-2090
- 2091-2100

The raw files will be stored in `data/raw/`. No manual edits should be made to files in this folder.

### 2. Preprocessing

The downloaded files will be clipped to the study region:

- `lat`: 43 to 46
- `lon`: 10 to 13

Expected unit conversions:

- Temperature: Kelvin to degrees Celsius, if needed
- Precipitation: kg m-2 s-1 to mm/day, if needed

Processed data will be saved in `data/processed/`.

Run preprocessing with:

```powershell
python scripts/preprocess_cmip6.py
```

### 3. Mean and Variability Changes

For temperature and precipitation, compare:

- Historical/reference period: 1990-2014
- Future period: 2091-2100

Statistics to compute:

- Spatial mean time series
- Seasonal and annual means
- Standard deviation
- Coefficient of variation for precipitation
- Quantiles, especially for precipitation
- Difference and relative change between periods

Run the climate-change analysis with:

```powershell
python scripts/analyze_climate_changes.py
```

### 4. Precipitation Extremes

For precipitation extremes, use the combined projected period 2071-2100.

Candidate approaches:

- Annual maximum daily precipitation with a Generalized Extreme Value distribution
- Peaks-over-threshold with a Generalized Pareto distribution

The first implementation will likely use annual maxima and the GEV model because it is clear, compact, and suitable for a short presentation.

Outputs may include:

- Estimated GEV parameters
- Return levels for selected return periods
- Confidence intervals if feasible
- Comparison with historical annual maxima

Run the precipitation-extremes analysis with:

```powershell
python scripts/analyze_precipitation_extremes.py
```

### 5. Statistical Significance

Possible tests:

- Welch's t-test for differences in mean temperature
- Mann-Whitney U test for non-normal distributions
- Levene's or Brown-Forsythe test for changes in variance
- Bootstrap confidence intervals for robust comparison
- Kolmogorov-Smirnov test for distributional changes

Because climate data are temporally autocorrelated, results should be interpreted carefully. When possible, tests should be applied to annual or seasonal aggregates rather than raw daily values.

## Expected Outputs

Final products should include:

- A short, reproducible workflow in notebooks
- Figures comparing historical and future temperature and precipitation
- A table of mean and variability changes
- An extreme precipitation analysis for 2071-2100
- A concise interpretation of statistical significance
- A slide deck and speaking notes for a video shorter than 10 minutes

Prepared interpretation and presentation files:

- `reports/results_interpretation.md`
- `presentation/slides/climate_analysis_slides.md`
- `presentation/slides/climate_analysis_presentation.html`
- `presentation/slides/climate_analysis_presentation.pptx`
- `presentation/video_notes/speaking_notes.md`

## Suggested Video Structure

Target duration: 8 to 10 minutes.

```text
1. Title and main message                              0.5 min
2. Task, data, and study region                        1.5 min
3. Workflow                                            1 min
4. Temperature change                                  1 min
5. Precipitation mean and seasonality                  1.5 min
6. Precipitation extremes and GEV fitting              1.5 min
7. Statistical interpretation and uncertainty          1 min
8. Water-service adaptation implications               1 min
9. Limitations and conclusion                          1 min
```

## Reproducibility Notes

- Keep raw downloaded files unchanged in `data/raw/`.
- Save intermediate clipped files in `data/interim/`.
- Save final clean analysis tables and datasets in `data/processed/`.
- Use clear filenames with model, scenario, variable, region, and period.
- Document the selected CMIP6 model, ensemble member, grid, and data source.

Example filename pattern:

```text
<model>_<scenario>_<variable>_<region>_<period>.nc
```

Example:

```text
MPI-ESM1-2-HR_ssp370_pr_lat43-46_lon10-13_2071-2100.nc
```

## Current Status

- Project structure created.
- README drafted.
- Default CMIP6 model set to `MRI-ESM2-0`.
- CDS API configured and tested.
- Required `MRI-ESM2-0` CMIP6 files downloaded to `data/raw/`.
- Data preprocessing completed; analysis-ready NetCDF files are in `data/processed/`.
- Statistical analysis and plotting completed; figures are in `outputs/figures/` and tables are in `outputs/tables/`.

## Results Summary

Using the regional mean daily series from `MRI-ESM2-0`:

- Mean annual temperature increases from about 13.91 degC in 1990-2014 to 17.11 degC in 2091-2100, an increase of about 3.2 degC.
- Mean annual precipitation total changes from about 779 mm/year in 1990-2014 to 789 mm/year in 2091-2100, a small increase of about 1.3 percent.
- Temperature change is clear in annual aggregates and daily distributions.
- Annual precipitation total change is not statistically significant in this single-model analysis.
- Annual maximum daily precipitation changes from about 28.7 mm/day in 1990-2014 to 32.9 mm/day in 2071-2100, about a 14.6 percent indicative increase.
- For projected 2071-2100 precipitation extremes, the GEV-estimated 10-year and 20-year return levels are about 43.5 mm/day and 47.1 mm/day. The 50-year and 100-year levels are retained in the tables as uncertain extrapolations, not as main conclusions.

## Downloaded Data Inventory

The formal analysis should use `MRI-ESM2-0` files in `data/raw/`.

Downloaded files:

- Historical near-surface air temperature, 1990-2014, split into five-year zip files
- Historical precipitation, 1990-2014, split into five-year zip files
- SSP3-7.0 precipitation, 2071-2100, split into five-year zip files
- SSP3-7.0 near-surface air temperature, 2091-2100, split into five-year zip files

Note: A first test model, `MPI-ESM1-2-HR`, was downloaded for the historical period only, but it was not used as the final model because daily SSP3-7.0 files were not available for the required variables in the CDS constraints.

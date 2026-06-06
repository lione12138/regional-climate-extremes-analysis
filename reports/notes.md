# Working Notes

Use this file to record decisions, assumptions, and interpretation notes while developing the analysis.

## Key Decisions

- CMIP6 model: MRI-ESM2-0
- Ensemble member: r1i1p1f1, as returned by the CDS files
- Grid: native model grid, `gn`, as returned by the CDS files
- Data source: Copernicus Climate Data Store, `projections-cmip6`
- Scenario: SSP3-7.0
- Region: 43-46 degrees north, 10-13 degrees east
- Extreme value model: not yet selected; likely annual maxima with a GEV model

## Questions to Clarify

- Whether one CMIP6 model is sufficient for the exploratory exercise.
- Whether precipitation extremes should be analyzed on grid-cell values, spatial averages, or regional maxima.
- Whether the final presentation should emphasize methodological clarity or adaptation implications.

## Download Notes

- CDS API credentials were configured at `C:\Users\17114\.cdsapirc`.
- The first successful smoke test used `MRI-ESM2-0`.
- The formal `MRI-ESM2-0` files were downloaded to `data/raw/`.
- `MPI-ESM1-2-HR` was initially tested and historical files were downloaded, but the model was not selected because the required daily SSP3-7.0 data were not available for the project variables in the CDS constraints.

## Preprocessing Notes

- Raw zip files were extracted to `data/interim/mri_esm2_0/`.
- Analysis-ready files were saved to `data/processed/`.
- Temperature was converted from K to degC.
- Precipitation was converted from kg m-2 s-1 to mm day-1.
- Regional mean files use cosine-latitude weighting over the 3 by 3 grid cells returned for the study region.

## Analysis Notes

- Basic climate-change tables were saved to `outputs/tables/`.
- Figures were saved to `outputs/figures/`.
- Map-style figures were saved to `outputs/maps/`.
- DEM-based maps were created using public Terrarium elevation tiles and saved to `outputs/maps/`.
- Annual mean temperature increases by about 3.21 degC between 1990-2014 and 2091-2100.
- Annual precipitation total changes by about 1.3 percent between 1990-2014 and 2091-2100, but the annual aggregate change is not statistically significant.
- Annual maximum daily precipitation increases by about 14.6 percent between 1990-2014 and 2071-2100.
- A GEV model was fitted to projected annual maximum daily precipitation for 2071-2100.
- A GEV fit diagnostic figure was added to show the fitted density against annual maxima.
- Estimated projected precipitation return levels are about 39.3 mm/day for 5 years, 47.1 mm/day for 20 years, and 54.3 mm/day for 100 years.

## Presentation Notes

- The HTML presentation was revised to follow a clearer story: headline result, task, data, region, preprocessing, temperature, precipitation, extremes, implications, limitations, takeaways.
- Figure annotations and arrows were reduced in size to avoid covering the plots.
- The study-region slide now uses a DEM background, and the GEV section includes both the fit diagnostic and return-level plot.
- An editable PowerPoint version was generated at `presentation/slides/climate_analysis_presentation.pptx`.

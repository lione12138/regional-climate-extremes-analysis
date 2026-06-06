# CDS API Setup

The Copernicus Climate Data Store requires a personal account and an API token before programmatic downloads can be made.

## Steps

1. Create or log in to a Copernicus Climate Data Store account:

   <https://cds.climate.copernicus.eu/>

2. Open the official CDS API setup page:

   <https://cds.climate.copernicus.eu/en/how-to-api>

3. Copy the two lines shown under the personal access token section into this file:

   ```text
   C:\Users\17114\.cdsapirc
   ```

   The file should look like this:

   ```text
   url: https://cds.climate.copernicus.eu/api
   key: <PERSONAL-ACCESS-TOKEN>
   ```

4. Accept the terms of use for the relevant CMIP6 dataset on the CDS website before running the download script.

   Direct page:

   <https://cds.climate.copernicus.eu/datasets/projections-cmip6?tab=download#manage-licences>

5. Install the Python dependency:

   ```powershell
   pip install "cdsapi>=0.7.7"
   ```

After these steps, the download workflow can be run from `notebooks/01_data_download.ipynb` or from `src/download.py`.

## Download Commands

Run a small test request first:

```powershell
python scripts/download_cmip6.py --smoke-test
```

Then run the full project download:

```powershell
python scripts/download_cmip6.py
```

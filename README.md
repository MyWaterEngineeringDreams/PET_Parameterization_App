# Nakdong Drought Explorer

Interactive companion to the manuscript on how the potential-evapotranspiration (PET) formulation changes drought
severity, trends and agricultural reservoir exposure in the Nakdong River Basin, Korea (ERA5 0.25°, 1981–2025).
Manuscript under review.

| Tab | Content |
|---|---|
| Map | Gridded SPEI for any month, scale and PET method; difference from Penman–Monteith |
| Basin time series | Basin-mean SPEI against SPI, annual PET by method |
| Method agreement | Correlation, Cohen's κ and divergence from SPEI-Penman–Monteith |
| Sub-basins | Drought frequency by sub-basin and method |
| Reservoirs | Agricultural reservoirs in drought during each event; reservoir-level SPEI |

Only derived results are included (`Outputs/app`, `Outputs/tables`); raw ERA5 and station data are not.

## Run locally

```bash
pip install -r requirements.txt
streamlit run Code/app.py
```

## Deploy (Streamlit Community Cloud)

Repository: this folder, branch `main`, main file `Code/app.py`. Keep the app private and invite reviewers by email.

## Update the data

After rerunning the workflow (`python run_all.py` in the full project), copy `Outputs/app/*.nc`,
`Outputs/app/*.geojson` and `Outputs/tables/{01_PET_evaluation.xlsx, 02_SPEI_evaluation.xlsx,
05_Subbasin_Reservoir.xlsx, reservoir_cells.csv}` into this repository and push.

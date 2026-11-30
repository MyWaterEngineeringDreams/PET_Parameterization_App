# PET Parameterization on Drought Dynamics and Reservoir Exposure

Interactive companion to the manuscript on how the potential-evapotranspiration (PET) parameterization changes drought
severity, trends and agricultural reservoir exposure in the Nakdong River Basin, Korea (1981–2025).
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

Repository: this folder, branch `main`, main file `Code/app.py`. 


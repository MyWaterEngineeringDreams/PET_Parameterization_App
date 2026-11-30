"""Nakdong Drought Explorer — interactive companion to the grid-based PET/SPEI study.

    streamlit run app.py                        # reads D:\\LM_Only\\Nak_Short\\Outputs
    streamlit run app.py -- --out <folder>     # another Outputs folder
"""
import os
import sys
import json
import numpy as np
import pandas as pd
import xarray as xr
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

_LOCAL = r"D:\LM_Only\Nak_Short\Outputs"
_REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Outputs")     # GitHub / Streamlit Cloud layout
OUT = os.environ.get("NAK_OUT", _LOCAL if os.path.isdir(_LOCAL) else _REPO)
if "--out" in sys.argv:
    OUT = sys.argv[sys.argv.index("--out") + 1]
METHODS = ["TH", "HS", "PM", "PT", "EO"]
NAME = {"TH": "Thornthwaite", "HS": "Hargreaves–Samani", "PM": "FAO-56 Penman–Monteith", "PT": "Priestley–Taylor", "EO": "Energy-only (0.8 Rn)"}
COLOR = {"TH": "#d1495b", "HS": "#edae49", "PM": "#00798c", "PT": "#30638e", "EO": "#6a4c93", "SPI": "#7a8794"}
SCALES = [6, 12, 24, 48]
CLS = [(-9, -2.0, "#730000", "D4 extreme"), (-2.0, -1.5, "#e60000", "D3 severe"), (-1.5, -1.0, "#ffaa00", "D2 moderate"),
       (-1.0, -0.5, "#ffe066", "D1 mild"), (-0.5, 9, "#f4f4f4", "D0 no drought / normal")]

st.set_page_config(page_title="Nakdong Drought Explorer", layout="wide")


@st.cache_data
def load():
    def ix(f):
        """Read an index file. The app copies (NetCDF3, scipy engine) need no HDF5/netCDF4 DLLs on Windows."""
        light = os.path.join(OUT, "app", f.replace(".nc", "_app.nc"))
        if os.path.exists(light):
            return xr.open_dataset(light, engine="scipy").load()
        return xr.open_dataset(os.path.join(OUT, "indices", f)).load()
    tb = lambda f, s: pd.read_excel(os.path.join(OUT, "tables", f), sheet_name=s, index_col=0)
    basin = json.load(open(os.path.join(OUT, "app", "basin.geojson"), encoding="utf-8"))
    sub = json.load(open(os.path.join(OUT, "app", "subbasins.geojson"), encoding="utf-8"))
    return dict(spei=ix("spei.nc"), pet=ix("pet.nc"), w=ix("weights.nc"), basin=basin, sub=sub,
                bspei=tb("02_SPEI_evaluation.xlsx", "Basin_SPEI"), bspi=tb("02_SPEI_evaluation.xlsx", "Basin_SPI"),
                agree=tb("02_SPEI_evaluation.xlsx", "Agreement_vs_PM").reset_index(drop=True),
                bpet=tb("01_PET_evaluation.xlsx", "Basin_PET_monthly"),
                freq=tb("05_Subbasin_Reservoir.xlsx", "Subbasin_USDM_freq").reset_index(drop=True),
                expo=tb("05_Subbasin_Reservoir.xlsx", "Reservoir_exposure").reset_index(drop=True),
                res=pd.read_csv(os.path.join(OUT, "tables", "reservoir_cells.csv")))


def outline(fig, gj, color="#1f2a36", width=1.2):
    for f in gj["features"]:
        geoms = f["geometry"]["coordinates"] if f["geometry"]["type"] == "MultiPolygon" else [f["geometry"]["coordinates"]]
        for poly in geoms:
            ring = np.array(poly[0])
            fig.add_trace(go.Scatter(x=ring[:, 0], y=ring[:, 1], mode="lines", line=dict(color=color, width=width),
                                     hoverinfo="skip", showlegend=False))


def colorscale():
    lo, hi = -3, 3
    cs = []
    for a, b, c, _ in CLS:
        a, b = max(a, lo), min(b, hi)
        cs += [((a - lo) / (hi - lo), c), ((b - lo) / (hi - lo), c)]
    return cs


D = load()
st.title("Nakdong Drought Explorer")
st.caption("Grid-based SPEI under five potential-evapotranspiration formulations, ERA5 0.25°, Nakdong River Basin, Korea")

with st.sidebar:
    method = st.selectbox("PET method", METHODS, index=2, format_func=lambda m: f"{m} · {NAME[m]}")
    scale = st.select_slider("SPEI accumulation scale (months)", SCALES, value=12)
    times = pd.DatetimeIndex(D["spei"].time.values)
    valid = times[(times >= "2006-01-01")]
    date = st.select_slider("Month", options=list(valid.strftime("%Y-%m")), value="2022-12")
    compare = st.checkbox("Show difference from PM", value=False)
    st.markdown("---")
    st.markdown("**USDM classes (SPEI)**  \n" + "  \n".join(f"<span style='color:{c}'>■</span> {l}: {a if a > -9 else '−∞'} to {b if b < 9 else '∞'}"
                                                            for a, b, c, l in CLS), unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Map", "Basin time series", "Method agreement", "Sub-basins", "Reservoirs"])
var = f"{method}_{scale}"
da = D["spei"][var].sel(time=pd.Timestamp(date + "-01"))
w = D["w"]["basin"]

with tab1:
    c1, c2 = st.columns([1.3, 1])
    z = da.where(w > 0)
    if compare:
        z = z - D["spei"][f"PM_{scale}"].sel(time=pd.Timestamp(date + "-01")).where(w > 0)
    fig = go.Figure(go.Heatmap(x=z.x.values, y=z.y.values, z=z.values, zmin=-3 if not compare else -1.5, zmax=3 if not compare else 1.5,
                               colorscale=colorscale() if not compare else "RdBu", colorbar=dict(title="SPEI" if not compare else "Δ vs PM"),
                               hovertemplate="lon %{x:.2f}, lat %{y:.2f}<br>value %{z:.2f}<extra></extra>"))
    outline(fig, D["sub"], "white", 0.6); outline(fig, D["basin"])
    fig.update_layout(height=640, xaxis=dict(scaleanchor="y", scaleratio=1 / np.cos(np.deg2rad(36.2)), title="Longitude"),
                      yaxis=dict(title="Latitude"), margin=dict(l=10, r=10, t=30, b=10),
                      title=f"SPEI-{scale} ({NAME[method]}), {date}")
    c1.plotly_chart(fig, width="stretch")
    bm = float((da.fillna(0) * w).sum() / (da.notnull() * w).sum())
    area = float(((da <= -1.0) * w).sum() / (da.notnull() * w).sum() * 100)
    c2.metric("Basin-mean SPEI", f"{bm:+.2f}")
    c2.metric("Area at moderate drought or worse (≤ −1.0)", f"{area:.0f}%")
    rows = [dict(method=m, spei=float((D['spei'][f'{m}_{scale}'].sel(time=pd.Timestamp(date + '-01')).fillna(0) * w).sum() /
                                      (D['spei'][f'{m}_{scale}'].sel(time=pd.Timestamp(date + '-01')).notnull() * w).sum())) for m in METHODS]
    c2.plotly_chart(px.bar(pd.DataFrame(rows), x="method", y="spei", color="method", color_discrete_map=COLOR,
                           title="Basin mean by method, same month").update_layout(showlegend=False, height=320), width="stretch")

with tab2:
    b = D["bspei"]; b.index = pd.to_datetime(b.index)
    sel = st.multiselect("Methods", METHODS, default=METHODS, key="ts_m")
    fig = go.Figure()
    s = D["bspi"][f"SPI_{scale}"]; s.index = pd.to_datetime(s.index)
    fig.add_trace(go.Scatter(x=s.index, y=s, name=f"SPI-{scale} (precipitation only)", line=dict(color=COLOR["SPI"], dash="dot")))
    for m in sel:
        fig.add_trace(go.Scatter(x=b.index, y=b[f"{m}_{scale}"], name=m, line=dict(color=COLOR[m], width=2 if m == method else 1.2)))
    for y0, c in ((-0.8, "#fcd37f"), (-1.3, "#ffaa00"), (-2.0, "#730000")):
        fig.add_hline(y=y0, line=dict(color=c, dash="dash", width=1))
    fig.update_layout(height=520, yaxis_title=f"SPEI-{scale}", xaxis=dict(rangeslider=dict(visible=True), range=["2006-01-01", "2025-12-31"]))
    st.plotly_chart(fig, width="stretch")
    p = D["bpet"]; p.index = pd.to_datetime(p.index)
    ann = p.groupby(p.index.year).sum()
    st.plotly_chart(px.line(ann, labels={"value": "Annual PET (mm)", "index": "Year"}, color_discrete_map=COLOR,
                            title="Annual basin PET by method").update_layout(height=360), width="stretch")

with tab3:
    ag = D["agree"]
    c1, c2 = st.columns(2)
    for col, title, box in (("r", "Correlation with SPEI-PM", c1), ("kappa_grid", "USDM class agreement κ (grid)", c2)):
        piv = ag.pivot(index="method", columns="scale", values=col).loc[METHODS]
        box.plotly_chart(px.imshow(piv, text_auto=".2f", color_continuous_scale="Viridis", aspect="auto", title=title,
                                   labels=dict(x="Scale (months)", y="Method")), width="stretch")
    st.plotly_chart(px.line(ag[ag.method != "PM"], x="scale", y="rmsd", color="method", markers=True, color_discrete_map=COLOR,
                            log_x=True, title="Divergence from PM vs accumulation scale"), width="stretch")

with tab4:
    sc = st.radio("Scale", [12, 24, 48], horizontal=True, index=1)
    lvl = st.radio("Severity", ["d1_plus_pct", "d2_plus_pct", "d3_plus_pct"], horizontal=True, index=1,
                   format_func=lambda x: {"d1_plus_pct": "D1+", "d2_plus_pct": "D2+", "d3_plus_pct": "D3+"}[x])
    q = D["freq"][(D["freq"].scale == sc) & (D["freq"].method == method)]
    fig = px.choropleth(q, geojson=D["sub"], locations="subbasin", featureidkey="properties.name_en", color=lvl,
                        color_continuous_scale="YlOrRd", title=f"% of months in {lvl[:2].upper()}+ , SPEI-{sc}, {method}")
    fig.update_geos(fitbounds="locations", visible=False); fig.update_layout(height=560)
    st.plotly_chart(fig, width="stretch")
    piv = D["freq"][D["freq"].scale == sc].pivot(index="subbasin", columns="method", values=lvl)[METHODS]
    st.dataframe(piv.sort_values("PM", ascending=False).style.background_gradient(cmap="YlOrRd").format("{:.1f}"), width="stretch")

with tab5:
    ex = D["expo"]
    ev = st.selectbox("Event", sorted(ex.event.unique()), index=len(ex.event.unique()) - 1)
    q = ex[(ex.event == ev)]
    st.plotly_chart(px.bar(q, x="method", y="share_at_peak_pct", color="method", facet_col="scale", facet_row="level", color_discrete_map=COLOR,
                           text=q["mean_months"].map("{:.1f} mo".format), labels={"share_at_peak_pct": "Reservoirs in class at peak (%)"},
                           title=f"Agricultural reservoirs in drought during {ev} (bars: share at the peak month; labels: mean months in class)").update_layout(height=620, showlegend=False),
                    width="stretch")
    r = D["res"].copy()
    v = D["spei"][var].sel(time=pd.Timestamp(date + "-01")).values
    r["spei"] = v[r.iy.values, r.ix.values]
    fig = px.scatter(r.dropna(subset=["spei"]), x="lon", y="lat", color="spei", range_color=(-3, 3), color_continuous_scale=colorscale(),
                     size=np.sqrt(r.dropna(subset=["spei"])["area_m2"]).clip(5, 600), size_max=12, hover_name="name",
                     title=f"Reservoir-level SPEI-{scale} ({method}), {date}")
    outline(fig, D["basin"])
    fig.update_layout(height=640, yaxis=dict(scaleanchor="x", scaleratio=np.cos(np.deg2rad(36.2))))
    st.plotly_chart(fig, width="stretch")

st.caption("Data: ERA5 (Copernicus C3S). SPEI calibrated per calendar month on 1981–2025 (log-logistic, PWM). "
           "USDM classes adapted from Svoboda et al. (2002).")

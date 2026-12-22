"""
ECO346 Lab (FA24-BED-105) - Q13 W1
Map 2018 remittances in Equal Earth beside 2023, same palette and same fixed color-scale limits.
"""
import io, os, urllib.request, warnings
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import LinearSegmentedColormap, Normalize
warnings.filterwarnings("ignore")

REG_LAST3 = 105
BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SCRIPT_DIR, "..", "figures")
os.makedirs(OUT, exist_ok=True)

BG="#0f141c"; TEXT="#eef2f7"; MUTED="#aab6c7"; COAST="#0a0e14"; NODATA_FACE="#6c7584"; NODATA_HATCH="#94a3b8"
SEQ_CMAP = LinearSegmentedColormap.from_list("eco_dark_seq",
    ["#1d3557","#1e6091","#168aad","#34a0a4","#d9b44a","#f4a261","#e76f51"], N=256)

plt.rcParams.update({"figure.facecolor":BG,"axes.facecolor":BG,"savefig.facecolor":BG,"savefig.edgecolor":BG,
 "text.color":TEXT,"axes.labelcolor":TEXT,"xtick.color":MUTED,"ytick.color":MUTED,"font.family":"DejaVu Sans","svg.fonttype":"none","hatch.linewidth":0.6})

def load_text(url):
    req = urllib.request.Request(url, headers={"User-Agent":"ECO346-Audit/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8-sig")
def style_legend(leg, title_color=TEXT, text_color=TEXT):
    leg.get_frame().set_facecolor("#161f2c"); leg.get_frame().set_edgecolor("#334155")
    leg.get_frame().set_linewidth(0.8); leg.get_frame().set_alpha(0.95)
    if leg.get_title(): leg.get_title().set_color(title_color); leg.get_title().set_fontweight("bold")
    for t in leg.get_texts(): t.set_color(text_color)

print("Loading...")
world = gpd.read_file(BASE+"geo/world_ne110.gpkg")
countries_list = pd.read_csv(BASE+"countries.csv")
rem_url = BASE+"external/wb_remittances_raw/API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
meta_url = BASE+"external/wb_remittances_raw/Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
raw_rem = load_text(rem_url)
skip=0
for i,line in enumerate(raw_rem.splitlines()):
    if line.startswith('"Country Name"') or line.startswith("Country Name"):
        skip=i; break
rem = pd.read_csv(io.StringIO(raw_rem), skiprows=skip)
meta = pd.read_csv(meta_url)
rem = rem.loc[:, ~rem.columns.str.startswith("Unnamed")]
meta = meta.loc[:, ~meta.columns.str.startswith("Unnamed")]
rem.columns=[c.strip() for c in rem.columns]; meta.columns=[c.strip() for c in meta.columns]
year_cols=[c for c in rem.columns if c.isdigit()]
id_vars=[c for c in ["Country Name","Country Code","Indicator Name","Indicator Code"] if c in rem.columns]
long = rem.melt(id_vars=id_vars, value_vars=year_cols, var_name="year", value_name="remit_pct_gdp")
long["year"]=long["year"].astype(int); long["remit_pct_gdp"]=pd.to_numeric(long["remit_pct_gdp"], errors="coerce")
meta_clean = meta[["Country Code","Region"]].copy()
meta_clean["Region_clean"]=meta_clean["Region"].apply(lambda x: x.strip() if isinstance(x,str) and x.strip()!="" else np.nan)
merged = long.merge(meta_clean[["Country Code","Region_clean"]], on="Country Code", how="left")
countries_only = merged[merged["Region_clean"].notna()].copy()

def get_year(y):
    return countries_only[countries_only["year"]==y][["Country Code","remit_pct_gdp"]].rename(columns={"Country Code":"code"})

v2018=get_year(2018); v2023=get_year(2023)
# Kosovo recode (best key ISO_A3_EH per A3)
world2 = world.copy()
world2.loc[world2["ADMIN"]=="Kosovo","ISO_A3_EH"]="XKX"
j2018 = world2.merge(v2018, left_on="ISO_A3_EH", right_on="code", how="left")
j2023 = world2.merge(v2023, left_on="ISO_A3_EH", right_on="code", how="left")

k_focus = ((REG_LAST3-1) % len(countries_list)) + 1
focus = countries_list.iloc[k_focus-1]
focus_code = focus["iso3"]; focus_name = focus["country"]
kna2018 = v2018[v2018["code"]==focus_code]["remit_pct_gdp"]
kna2018_val = float(kna2018.iloc[0]) if len(kna2018) and pd.notna(kna2018.iloc[0]) else np.nan
n2018 = int(j2018["remit_pct_gdp"].notna().sum())
n2023 = int(j2023["remit_pct_gdp"].notna().sum())

# shared fixed limits across both years (comparable)
both = pd.concat([j2018["remit_pct_gdp"], j2023["remit_pct_gdp"]]).dropna()
vmin, vmax = 0.0, float(both.max())
norm = Normalize(vmin=vmin, vmax=vmax)

def plot_panel(ax, gdf, year_label, panel_label):
    gdf = gdf.to_crs(epsg=8857)
    gdf.plot(ax=ax, color=NODATA_FACE, edgecolor="none", linewidth=0, zorder=1)
    nodata = gdf[gdf["remit_pct_gdp"].isna()]
    nodata.plot(ax=ax, color=NODATA_FACE, edgecolor=COAST, linewidth=0.25, hatch="////", zorder=2)
    has = gdf[gdf["remit_pct_gdp"].notna()]
    has.plot(ax=ax, column="remit_pct_gdp", cmap=SEQ_CMAP, norm=norm, edgecolor=COAST, linewidth=0.25, zorder=3)
    # highlight focus if on map
    foc = gdf[gdf["ISO_A3_EH"]==focus_code]
    if len(foc) and foc["remit_pct_gdp"].notna().any():
        foc.boundary.plot(ax=ax, color="#ffd166", linewidth=1.2, zorder=5)
    ax.set_axis_off()
    ax.set_title(f"{panel_label}  {year_label}", fontsize=13, fontweight="bold", color=TEXT, pad=10)
    ax.text(0.01,0.02,f"Map units with value: {int(gdf['remit_pct_gdp'].notna().sum())}/177", transform=ax.transAxes,
            fontsize=8.5, color=MUTED, ha="left", va="bottom", bbox=dict(facecolor="#111821", edgecolor="#334155", boxstyle="round,pad=0.25", alpha=0.9))
    return gdf

fig, (ax1, ax2) = plt.subplots(1,2, figsize=(18,7.8), facecolor=BG)
plot_panel(ax1, j2018.copy(), "2018", "A.")
plot_panel(ax2, j2023.copy(), "2023", "B.")

fig.suptitle("Personal remittances received (% of GDP), 2018 vs 2023 (Equal Earth)", fontsize=16, fontweight="bold", color=TEXT, y=0.98)
fig.text(0.5,0.935, "Same palette and identical fixed color-scale limits on both maps (comparable). Projection: Equal Earth (EPSG:8857).", ha="center", fontsize=9.5, color=MUTED)

sm = plt.cm.ScalarMappable(cmap=SEQ_CMAP, norm=norm); sm._A=[]
cax = fig.add_axes([0.25,0.11,0.50,0.022])
cb = fig.colorbar(sm, cax=cax, orientation="horizontal"); cb.set_label("Remittances (% of GDP) ? shared scale", color=TEXT); cb.outline.set_edgecolor("#334155"); cb.ax.tick_params(colors=MUTED, labelsize=9)
legend_handles = [mpatches.Patch(facecolor=NODATA_FACE, hatch="////", edgecolor=NODATA_HATCH, label="No data")]
leg = fig.legend(handles=legend_handles, loc="lower center", bbox_to_anchor=(0.5,0.02), ncol=1, frameon=True, fontsize=9)
style_legend(leg)
fig.text(0.5,0.005,"Source: World Bank (BX.TRF.PWKR.DT.GD.ZS) & Natural Earth 110m. W1 (FA24-BED-105): 2018 vs 2023, shared scale.", ha="center", fontsize=8, color="#8ea0b5")
plt.tight_layout(rect=[0,0.08,1,0.92])
out = os.path.join(OUT, "w1_2018_vs_2023_equal_earth.svg")
plt.savefig(out, format="svg", bbox_inches="tight"); plt.close()

# numbers
lines = []
lines.append("ECO346 Lab W1 (FA24-BED-105)")
lines.append(f"Focus (k=105): {focus_name} ({focus_code})")
lines.append(f"Map units with 2018 value (ISO_A3_EH, Kosovo recoded): {n2018}/177")
lines.append(f"Map units with 2023 value (ISO_A3_EH, Kosovo recoded): {n2023}/177")
lines.append(f"Focus country 2018 value: {kna2018_val if not np.isnan(kna2018_val) else 'no value'}")
lines.append(f"Shared color-scale limits: {vmin} to {vmax}")
report = "\n".join(lines)
print(report)
open(os.path.join(SCRIPT_DIR, "w1_numbers.txt"),"w",encoding="utf-8").write(report+"\n")
print("Saved:", out)

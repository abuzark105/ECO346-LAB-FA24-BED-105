"""
ECO346 Lab (FA24-BED-105) - Q14 D3
Recompute foreign remittance shares without hhweight; 5 Fisher-Jenks classes beside weighted map.
"""
import os, warnings
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
import mapclassify as mc
warnings.filterwarnings("ignore")

REG_LAST3 = 105
BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SCRIPT_DIR, "..", "figures")
os.makedirs(OUT, exist_ok=True)

BG="#0f141c"; TEXT="#eef2f7"; MUTED="#aab6c7"; BORDER_DIST="#0b1017"; BORDER_PROV="#cbd5e1"
NODATA_FACE="#6c7584"; NODATA_HATCH="#94a3b8"
PALETTE_5 = ["#1d3557","#1f6f8b","#2a9d8f","#e9a825","#e04f3e"]
SMALL_MARKER_COLOR="#ffffff"; SMALL_MARKER_EDGE="#0b0f16"; FOCUS_COLOR="#ff4d6d"
plt.rcParams.update({"figure.facecolor":BG,"axes.facecolor":BG,"savefig.facecolor":BG,"savefig.edgecolor":BG,
 "text.color":TEXT,"axes.labelcolor":TEXT,"xtick.color":MUTED,"ytick.color":MUTED,"font.family":"DejaVu Sans","svg.fonttype":"none","hatch.linewidth":0.6})

def style_legend(leg, title_color=TEXT, text_color=TEXT):
    leg.get_frame().set_facecolor("#161f2c"); leg.get_frame().set_edgecolor("#334155")
    leg.get_frame().set_linewidth(0.8); leg.get_frame().set_alpha(0.95)
    if leg.get_title(): leg.get_title().set_color(title_color); leg.get_title().set_fontweight("bold")
    for t in leg.get_texts(): t.set_color(text_color)

print("Loading...")
pak = gpd.read_file(BASE+"geo/pak_districts_pslm2019.gpkg")
hh = pd.read_csv(BASE+"pslm_hh_subset.csv", low_memory=False)
codes = pd.read_csv(BASE+"geo/pslm2019_district_codes.csv")
hh["dist_code"]=hh["dist_code"].astype(int); codes["dist_code"]=codes["dist_code"].astype(int)
pak["dist_code_int"]=pak["dist_code"].astype("Int64")

k_focus = ((REG_LAST3-1) % len(codes)) + 1
focus_meta = codes.iloc[k_focus-1]
focus_code = int(focus_meta["dist_code"]); focus_name = str(focus_meta["pslm_name"]).title()

prov_lookup = pak.loc[pak["dist_code_int"].notna(), ["dist_code_int","pslm_prov","district"]].copy()
prov_lookup["dist_code"]=prov_lookup["dist_code_int"].astype(int)
hh = hh.merge(prov_lookup[["dist_code","pslm_prov"]], on="dist_code", how="left")
hh["pslm_prov"]=hh["pslm_prov"].astype(int)
hh["remit_for"]=pd.to_numeric(hh["hh_inc_remit_for"], errors="coerce")
hh["remit_missing"]=hh["remit_for"].isna()

def calc(g):
    d=g[~g["remit_missing"]]
    pos=(d["remit_for"]>0).astype(float)
    w=d["hhweight"].astype(float)
    share_w = (w*pos).sum()/w.sum()*100.0
    share_uw = pos.mean()*100.0
    return pd.Series({"share_w":share_w,"share_uw":share_uw,"n_hh":int(len(g)),"n_valid":int(len(d)),"n_pos":int(pos.sum())})

dist = hh.groupby("dist_code").apply(calc, include_groups=False).reset_index()
dist["dist_code_int"]=dist["dist_code"].astype("Int64")
dist = dist.merge(codes[["dist_code","pslm_name"]], on="dist_code", how="left")

def classify(s,bins):
    if pd.isna(s): return np.nan
    for i,b in enumerate(bins):
        if s<=b: return i
    return len(bins)-1

fj_w = mc.FisherJenks(dist["share_w"].to_numpy(dtype=float), k=5)
fj_uw = mc.FisherJenks(dist["share_uw"].to_numpy(dtype=float), k=5)
dist["class_w"]=dist["share_w"].apply(lambda s: classify(s,fj_w.bins))
dist["class_uw"]=dist["share_uw"].apply(lambda s: classify(s,fj_uw.bins))

labels_w = []
for i,b in enumerate(fj_w.bins):
    lo = 0.0 if i==0 else fj_w.bins[i-1]
    n = int((dist["class_w"]==i).sum())
    labels_w.append(f"{lo:.2f} - {b:.2f}%  (n={n})")
labels_uw = []
for i,b in enumerate(fj_uw.bins):
    lo = 0.0 if i==0 else fj_uw.bins[i-1]
    n = int((dist["class_uw"]==i).sum())
    labels_uw.append(f"{lo:.2f} - {b:.2f}%  (n={n})")

plot = pak.merge(dist[["dist_code_int","share_w","share_uw","n_hh","class_w","class_uw"]], on="dist_code_int", how="left").to_crs(epsg=32642)
prov_borders = plot[plot["pslm_prov"].notna()].dissolve(by="pslm_prov").reset_index()
ns = plot[plot["in_pslm"]==0]
surveyed = plot[plot["in_pslm"]==1]

focus_row = dist[dist["dist_code"]==focus_code].iloc[0]
focus_w = float(focus_row["share_w"]); focus_uw=float(focus_row["share_uw"])
focus_class_w = int(focus_row["class_w"])+1; focus_class_uw=int(focus_row["class_uw"])+1

def plot_map(ax, class_col, labels, title, panel_label):
    ns.plot(ax=ax, color=NODATA_FACE, edgecolor=BORDER_DIST, linewidth=0.35, hatch="////", zorder=1)
    for _, row in surveyed.iterrows():
        geom = row.geometry
        cls = row[class_col]
        if pd.isna(cls):
            gpd.GeoSeries([geom]).plot(ax=ax, color=NODATA_FACE, edgecolor=BORDER_DIST, linewidth=0.35, hatch="////", zorder=2)
        else:
            color = PALETTE_5[int(cls)]
            gpd.GeoSeries([geom]).plot(ax=ax, color=color, edgecolor=BORDER_DIST, linewidth=0.35, zorder=2)
    prov_borders.boundary.plot(ax=ax, color=BORDER_PROV, linewidth=0.9, zorder=4)
    small = plot[(plot["n_hh"].notna()) & (plot["n_hh"] < 50)]
    small_pts = small.copy(); small_pts["geometry"]=small_pts.geometry.representative_point()
    small_pts.plot(ax=ax, color=SMALL_MARKER_COLOR, markersize=18, edgecolor=SMALL_MARKER_EDGE, linewidth=0.4, zorder=6)
    foc = plot[plot["dist_code_int"]==focus_code]
    if len(foc):
        foc.boundary.plot(ax=ax, color=FOCUS_COLOR, linewidth=1.4, zorder=7)
        pt = foc.geometry.representative_point().iloc[0]
        ax.annotate(focus_name, xy=(pt.x, pt.y), xytext=(pt.x-120000, pt.y-220000),
                    fontsize=7.5, color=FOCUS_COLOR, fontweight="bold",
                    arrowprops=dict(arrowstyle="-", color=FOCUS_COLOR, lw=0.8),
                    bbox=dict(facecolor="#111821", edgecolor=FOCUS_COLOR, boxstyle="round,pad=0.2", alpha=0.9), zorder=8)
    ax.text(0.72,0.18,"GB / AJK / unsurveyed\nBalochistan = not surveyed", transform=ax.transAxes,
            fontsize=7.5, color=MUTED, ha="center", va="center", bbox=dict(facecolor="#111821", edgecolor="#334155", boxstyle="round,pad=0.25", alpha=0.9))
    ax.set_axis_off()
    ax.set_title(f"{panel_label}  {title}", fontsize=11.5, fontweight="bold", color=TEXT, pad=8)

fig, (ax1, ax2) = plt.subplots(1,2, figsize=(17,9.5), facecolor=BG)
plot_map(ax1, "class_w", labels_w, "Weighted shares (hhweight)", "A.")
plot_map(ax2, "class_uw", labels_uw, "Unweighted shares (no hhweight)", "B.")
fig.suptitle("Foreign remittance receipt across Pakistan's districts: weighted vs unweighted", fontsize=15, fontweight="bold", color=TEXT, y=0.98)
fig.text(0.5,0.945, "Share of households with foreign remittances (hh_inc_remit_for > 0; missing excluded). Five Fisher-Jenks classes each. EPSG:32642.", ha="center", fontsize=9, color=MUTED)

handles_w = [mpatches.Patch(facecolor=PALETTE_5[i], edgecolor="#0b0f16", label=labels_w[i]) for i in range(5)]
handles_w += [mpatches.Patch(facecolor=NODATA_FACE, hatch="////", edgecolor=NODATA_HATCH, label="Not surveyed (GB/AJK/5 Balochistan districts)"),
              Line2D([0],[0], marker='o', color='none', markerfacecolor=SMALL_MARKER_COLOR, markeredgecolor=SMALL_MARKER_EDGE, markersize=6, label="District with < 50 households"),
              Line2D([0],[0], color=FOCUS_COLOR, lw=2, label=f"Focus: {focus_name} (dist {focus_code})")]
leg1 = ax1.legend(handles=handles_w, title="A. Weighted (Fisher-Jenks)", loc="lower left", bbox_to_anchor=(0.0,-0.02), frameon=True, fontsize=7.2, title_fontsize=8)
style_legend(leg1)
handles_uw = [mpatches.Patch(facecolor=PALETTE_5[i], edgecolor="#0b0f16", label=labels_uw[i]) for i in range(5)]
handles_uw += [mpatches.Patch(facecolor=NODATA_FACE, hatch="////", edgecolor=NODATA_HATCH, label="Not surveyed"),
               Line2D([0],[0], marker='o', color='none', markerfacecolor=SMALL_MARKER_COLOR, markeredgecolor=SMALL_MARKER_EDGE, markersize=6, label="< 50 households")]
leg2 = ax2.legend(handles=handles_uw, title="B. Unweighted (Fisher-Jenks)", loc="lower left", bbox_to_anchor=(0.0,-0.02), frameon=True, fontsize=7.2, title_fontsize=8)
style_legend(leg2)

fig.text(0.5,0.01,"Source: PSLM 2019-20 microdata (hh_inc_remit_for, hhweight) & DVTE district boundaries. D3 (FA24-BED-105): weights removed.", ha="center", fontsize=8, color="#8ea0b5")
plt.tight_layout(rect=[0,0.05,1,0.93])
out = os.path.join(OUT, "d3_weighted_vs_unweighted.svg")
plt.savefig(out, format="svg", bbox_inches="tight"); plt.close()

lines = []
lines.append("ECO346 Lab D3 (FA24-BED-105)")
lines.append(f"Focus district (k=105): {focus_name} ({focus_code})")
lines.append(f"Weighted share: {focus_w:.6f}% ; class (1-5): {focus_class_w}")
lines.append(f"Unweighted share: {focus_uw:.6f}% ; class (1-5): {focus_class_uw}")
lines.append(f"Weighted Fisher-Jenks breaks (upper %): {[round(float(b),6) for b in fj_w.bins]}")
lines.append(f"Unweighted Fisher-Jenks breaks (upper %): {[round(float(b),6) for b in fj_uw.bins]}")
lines.append(f"Districts share==0 (unweighted): {int((dist['share_uw']==0).sum())}")
lines.append(f"Districts n<50: {int((dist['n_hh']<50).sum())}")
report = "\n".join(lines)
print(report)
open(os.path.join(SCRIPT_DIR,"d3_numbers.txt"),"w",encoding="utf-8").write(report+"\n")
print("Saved:", out)

"""Extra test-set analyses for the final manuscript (Table IV and Fig. 6).

Reads results/test_nnunet.csv and results/test_rf.csv (run from the repo root):
  python scripts/05_volume_and_present_only.py
Writes results/test_present_only.csv and figures/fig_volume_vs_dice.png.
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter
from scipy.stats import wilcoxon, spearmanr

nn = pd.read_csv("results/test_nnunet.csv")
rf = pd.read_csv("results/test_rf.csv")
assert (nn.case == rf.case).all()

# Table IV: Dice only in patients whose reference mask contains the region
rows = []
for reg in ["TC", "ET", "NET", "CC", "ED"]:
    m = nn[f"present_{reg}"].values
    a, b = nn[f"dice_{reg}"][m].values, rf[f"dice_{reg}"][m].values
    rows.append(dict(region=reg, n_present=int(m.sum()),
                     nnunet_mean=round(a.mean(), 3), nnunet_median=round(float(pd.Series(a).median()), 3),
                     rf_mean=round(b.mean(), 3), rf_median=round(float(pd.Series(b).median()), 3),
                     mean_paired_diff=round((a - b).mean(), 3), wilcoxon_p=float(f"{wilcoxon(a, b).pvalue:.3g}")))
tab = pd.DataFrame(rows)
tab.to_csv("results/test_present_only.csv", index=False)
print(tab.to_string(index=False))

# Fig. 6: reference WT volume vs nnU-Net WT Dice
rho, p = spearmanr(nn.ref_volume_WT_cm3, nn.dice_WT)
print(f"Spearman rho = {rho:.3f}, p = {p:.3f}")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
fig, ax = plt.subplots(figsize=(3.5, 2.4), dpi=300)
ax.scatter(nn.ref_volume_WT_cm3, nn.dice_WT, s=18, color="#2a6fbb", edgecolor="white", linewidth=0.5, zorder=3)
ax.set_xscale("log"); ax.set_ylim(-0.08, 1.08); ax.set_xlim(0.5, 300)
ax.xaxis.set_major_locator(FixedLocator([1, 10, 100])); ax.xaxis.set_major_formatter(FixedFormatter(["1", "10", "100"]))
ax.set_xlabel("Reference WT volume (cm³, log scale)"); ax.set_ylabel("nnU-Net WT Dice")
r = nn[nn.case == "BraTS-PED-00164-000"].iloc[0]
ax.annotate("00164: missed", (r.ref_volume_WT_cm3, 0), xytext=(0.6, 0.30), fontsize=6.5, color="#333",
            arrowprops=dict(arrowstyle="-", color="#888", lw=0.6))
r = nn[nn.case == "BraTS-PED-00188-000"].iloc[0]
ax.annotate("00188: wrong location", (r.ref_volume_WT_cm3, 0), xytext=(70, 0.14), ha="center", fontsize=6.5,
            color="#333", arrowprops=dict(arrowstyle="-", color="#888", lw=0.6))
ax.text(0.98, 0.45, f"Spearman ρ = {rho:.2f}\np = {p:.2f}", transform=ax.transAxes, ha="right", fontsize=7, color="#333")
ax.grid(axis="y", color="#e5e5e5", lw=0.6); ax.set_axisbelow(True)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("figures/fig_volume_vs_dice.png", dpi=300)

"""
ISM2411 Capstone — Marketing Campaign Results Analysis
Author: Jesse Brener
Date:   December 2026

Business Questions:
  1. Which campaign types generate the highest click-through rates, and does high click traffic actually lead to strong conversion rates?
  2. How does cost per conversion compare across regions, and which region acquires customers most efficiently?
  3. On days where refunds exceed sales (negative revenue), which channels and campaign types account for most of the losses?
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Ensure output directories exist
os.makedirs("charts", exist_ok=True)
os.makedirs("data", exist_ok=True)

# ── 1. LOAD ───────────────────────────────────────────────────
DATA_FILE = "data/capstone_marketing.csv"
df_raw = pd.read_csv(DATA_FILE)

print("Raw shape:", df_raw.shape)
print(df_raw.head())
df_raw.info()
print("\nMissing values (raw):\n", df_raw.isnull().sum())
print("\nSummary statistics (raw):\n", df_raw.describe())

# M13 Inspection Findings:
# 1. Column names contain spaces and mixed capitalization.
# 2. date has mixed date formats, unparseable strings, and null entries.
# 3. Dollar columns (spend and revenue) are stored as formatted text with dollar signs and commas.
# 4. Negative revenue rows represent days where refunds exceeded new ad-attributed sales.
# 5. channel contains leading/trailing whitespace, inconsistent casing, and misspellings.
# 6. Missing values appear in both text and numeric columns.
# 7. Exact duplicate campaign rows exist in the raw dataset.
# 8. Numeric columns contain extreme placeholder outliers visible via .describe().

# ── 2. CLEAN ──────────────────────────────────────────────────
df = df_raw.copy()

# Standardize column names to snake_case for reliable programmatic access
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Remove exact duplicate rows so duplicate records do not skew totals
# Business reason: Duplicate daily logs double-count spend, clicks, and revenue
df = df.drop_duplicates()

# Drop rows missing essential dates or channels
# Business reason: Campaign rows without a valid date or channel cannot be attributed
df = df.dropna(subset=["date", "channel"])

# Parse date and drop any rows with invalid date text
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df = df.dropna(subset=["date"])

# Clean currency formatting on spend and revenue and cast to float
for col in ["spend", "revenue"]:
    df[col] = (
        df[col]
        .astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .astype(float)
    )

# Remove impossible placeholder outliers from numeric metrics
# Business reason: Extreme placeholder numbers are data-entry errors rather than real daily metrics
df = df[(df["spend"] >= 0) & (df["spend"] < 99999)]
df = df[(df["clicks"] >= 0) & (df["clicks"] != 9999) & (df["clicks"] != 99999)]
df = df[(df["conversions"] >= 0) & (df["conversions"] != 9999)]

# Impute missing numeric values with the column median
# Business reason: Median preserves sample size while resisting skew from high-budget days
for num_col in ["impressions", "clicks", "conversions", "spend", "revenue"]:
    if df[num_col].isnull().any():
        df[num_col] = df[num_col].fillna(df[num_col].median())

# Normalize whitespace and capitalization on text columns
df["channel"] = df["channel"].str.strip().str.title()
df["campaign_type"] = df["campaign_type"].str.strip().str.title()
df["region"] = df["region"].str.strip().str.title()

# Fix remaining channel misspellings
channel_corrections = {
    "Emial": "Email",
    "E-Mail": "Email",
    "Socail Media": "Social Media",
    "Paid Serch": "Paid Search",
    "Influancer": "Influencer",
    "Televison": "Television",
}
df["channel"] = df["channel"].replace(channel_corrections)

# Separate net-refund days (negative revenue) from positive-revenue days
# Business reason: Isolating refund-heavy days prevents them from distorting standard acquisition efficiency
# while allowing dedicated loss analysis in Question 3
df_refund_days = df[df["revenue"] < 0].copy()
df_clean = df[df["revenue"] >= 0].copy()

print(f"\nClean positive-revenue campaign rows: {df_clean.shape}")
print(f"Clean refund-heavy campaign rows: {df_refund_days.shape}")

# ── 3. DERIVED COLUMNS ────────────────────────────────────────
df_clean["ctr_pct"] = (df_clean["clicks"] / df_clean["impressions"].replace(0, pd.NA)) * 100
df_clean["conv_rate_pct"] = (df_clean["conversions"] / df_clean["clicks"].replace(0, pd.NA)) * 100
df_clean["cost_per_conv"] = df_clean["spend"] / df_clean["conversions"].replace(0, pd.NA)
df_clean["month"] = df_clean["date"].dt.month
df_clean["quarter"] = df_clean["date"].dt.quarter

# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────
print("\nDescriptive stats (clean):")
print(df_clean.describe())
print("\nTotal revenue by channel:")
print(df_clean.groupby("channel")["revenue"].sum().sort_values(ascending=False))

# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
# Question 1: Which campaign types generate the highest click-through rates,
#             and does high click traffic actually lead to strong conversion rates?

funnel_summary = df_clean.groupby("campaign_type").agg(
    total_impressions=("impressions", "sum"),
    total_clicks=("clicks", "sum"),
    total_conversions=("conversions", "sum")
)
funnel_summary["overall_ctr_pct"] = (funnel_summary["total_clicks"] / funnel_summary["total_impressions"]) * 100
funnel_summary["overall_conv_rate_pct"] = (funnel_summary["total_conversions"] / funnel_summary["total_clicks"]) * 100
funnel_summary = funnel_summary.sort_values("overall_ctr_pct", ascending=False)
print("\nQ1 — Funnel Efficiency by Campaign Type:\n", funnel_summary[["overall_ctr_pct", "overall_conv_rate_pct"]])

ax = funnel_summary[["overall_ctr_pct", "overall_conv_rate_pct"]].plot(
    kind="bar", figsize=(9, 5), color=["steelblue", "darkorange"], width=0.75
)
plt.title("Click-Through Rate vs. Conversion Rate by Campaign Type")
plt.xlabel("Campaign Type")
plt.ylabel("Rate (%)")
plt.xticks(rotation=0)
plt.legend(["Click-Through Rate (CTR %)", "Click-to-Conversion Rate (%)"])
plt.tight_layout()
plt.savefig("charts/q1_campaign_funnel_rates.png", dpi=150, bbox_inches="tight")
plt.show()

top_ctr_type = funnel_summary.index[0]
top_ctr_val = funnel_summary["overall_ctr_pct"].iloc[0]
top_conv_type = funnel_summary["overall_conv_rate_pct"].idxmax()
top_conv_val = funnel_summary["overall_conv_rate_pct"].max()
print(
    f"Finding 1: {top_ctr_type} achieved the highest CTR at {top_ctr_val:.2f}%, "
    f"whereas {top_conv_type} converted clicks at the highest rate ({top_conv_val:.2f}%)."
)

# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# Question 2: How does cost per conversion compare across regions,
#             and which region acquires customers most efficiently?

reg_cpa = df_clean.groupby("region").agg(
    total_spend=("spend", "sum"),
    total_conversions=("conversions", "sum"),
    total_revenue=("revenue", "sum")
)
reg_cpa["weighted_cpa"] = reg_cpa["total_spend"] / reg_cpa["total_conversions"]
reg_cpa = reg_cpa.sort_values("weighted_cpa", ascending=True)
print("\nQ2 — Regional Customer Acquisition Cost:\n", reg_cpa)

plt.figure(figsize=(8, 5))
sns.barplot(
    x=reg_cpa.index,
    y=reg_cpa["weighted_cpa"],
    palette="Greens_r",
    hue=reg_cpa.index,
    legend=False
)
plt.title("Cost per Conversion (CPA) by Region")
plt.xlabel("Region")
plt.ylabel("Cost per Conversion ($ USD)")
plt.tight_layout()
plt.savefig("charts/q2_regional_cpa.png", dpi=150, bbox_inches="tight")
plt.show()

best_reg = reg_cpa.index[0]
best_cpa = reg_cpa["weighted_cpa"].iloc[0]
worst_reg = reg_cpa.index[-1]
worst_cpa = reg_cpa["weighted_cpa"].iloc[-1]
print(
    f"Finding 2: {best_reg} acquired customers most efficiently at ${best_cpa:,.2f} per conversion, "
    f"compared to ${worst_cpa:,.2f} in {worst_reg}."
)

# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# Question 3: On days where refunds exceed sales (negative revenue),
#             which channels and campaign types account for most of the losses?

df_refund_days["net_loss"] = df_refund_days["revenue"].abs()
loss_pivot = df_refund_days.pivot_table(
    index="channel", columns="campaign_type", values="net_loss", aggfunc="sum", fill_value=0
)
channel_losses = df_refund_days.groupby("channel")["net_loss"].sum().sort_values(ascending=False)
total_net_loss = channel_losses.sum()
print("\nQ3 — Net Loss on Refund-Heavy Days by Channel:\n", channel_losses)

plt.figure(figsize=(10, 6))
loss_pivot.loc[channel_losses.index].plot(kind="bar", stacked=True, ax=plt.gca(), width=0.75)
plt.title("Net Losses on Refund-Heavy Days by Channel and Campaign Type")
plt.xlabel("Marketing Channel")
plt.ylabel("Total Net Loss ($ USD)")
plt.xticks(rotation=30, ha="right")
plt.legend(title="Campaign Type")
plt.tight_layout()
plt.savefig("charts/q3_refund_losses_by_channel.png", dpi=150, bbox_inches="tight")
plt.show()

top_loss_ch = channel_losses.index[0]
top_loss_amt = channel_losses.iloc[0]
top_loss_pct = (top_loss_amt / total_net_loss) * 100
print(
    f"Finding 3: {top_loss_ch} accounted for ${top_loss_amt:,.2f} ({top_loss_pct:.1f}%) "
    f"of the ${total_net_loss:,.2f} in net losses on refund-heavy campaign days."
)

# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df_clean.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")
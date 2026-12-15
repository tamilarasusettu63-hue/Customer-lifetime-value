import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

GROSS_MARGIN = 0.60       # assumption: 60% of revenue is profit before acquisition cost
END = pd.Timestamp("2026-06-01")

cu = pd.read_csv("customers.csv", parse_dates=["signup_month", "churn_month"])
sp = pd.read_csv("marketing_spend.csv").set_index("channel")

# months each customer was active (until churn, or until the end of the data)
last = cu.churn_month.fillna(END)
cu["months_active"] = ((last.dt.year - cu.signup_month.dt.year) * 12 + (last.dt.month - cu.signup_month.dt.month)).clip(lower=1)
cu["churned"] = cu.churn_month.notna()
cu["revenue_so_far"] = cu.months_active * cu.monthly_fee_inr

g = cu.groupby("channel").agg(customers=("customer_id", "count"), churned=("churned", "sum"),
                              customer_months=("months_active", "sum"), arpu=("monthly_fee_inr", "mean"),
                              revenue_so_far=("revenue_so_far", "sum"))
g["spend"] = sp.marketing_spend_inr
g["monthly_churn"] = g.churned / g.customer_months                 # churn events per customer-month
g["cac"] = g.spend / g.customers                                    # acquisition cost per customer
g["monthly_profit"] = g.arpu * GROSS_MARGIN                         # gross profit per customer per month
g["ltv"] = g.monthly_profit / g.monthly_churn                       # LTV = profit per month / churn rate
g["ltv_to_cac"] = g.ltv / g.cac
g["payback_months"] = g.cac / g.monthly_profit
g = g.sort_values("ltv_to_cac", ascending=False)
g.round(3).to_csv("ltv_by_channel.csv")

tot = cu.shape[0]
all_churn = cu.churned.sum() / cu.months_active.sum()
all_ltv = cu.monthly_fee_inr.mean() * GROSS_MARGIN / all_churn
all_cac = sp.marketing_spend_inr.sum() / tot
view = g[["customers", "arpu", "monthly_churn", "cac", "ltv", "ltv_to_cac", "payback_months"]].copy()
view["monthly_churn"] = (view.monthly_churn * 100).round(1)
out = f"""CUSTOMER LIFETIME VALUE (gross margin assumed {GROSS_MARGIN:.0%})

{view.round(1).to_string()}

All customers: monthly churn {all_churn*100:.1f}%, LTV Rs {all_ltv:,.0f}, CAC Rs {all_cac:,.0f}, LTV:CAC {all_ltv/all_cac:.1f}
Marketing spend on channels with LTV:CAC below 3: Rs {g[g.ltv_to_cac < 3].spend.sum():,.0f} of Rs {g.spend.sum():,.0f}
"""
open("results.txt", "w").write(out); print(out)

# ---- Chart 1: LTV vs CAC by channel ----
fig, ax = plt.subplots(figsize=(8, 4.8)); x = range(len(g)); w = .38
ax.bar([i - w/2 for i in x], g.ltv, w, color="#059669", label="LTV")
ax.bar([i + w/2 for i in x], g.cac, w, color="#9ca3af", label="CAC")
for i, r in enumerate(g.itertuples()): ax.text(i, max(r.ltv, r.cac) + 80, f"{r.ltv_to_cac:.1f}x", ha="center", fontweight="bold", color="#064e3b" if r.ltv_to_cac >= 3 else "#dc2626")
ax.set_xticks(list(x)); ax.set_xticklabels(g.index); ax.set_ylabel("Rs per customer"); ax.legend(frameon=False)
ax.set_title("LTV vs CAC by channel (label = LTV:CAC, healthy is 3x or more)", loc="left", fontsize=11, fontweight="bold"); ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout(); plt.savefig("ltv-vs-cac.png", dpi=120); plt.close()

# ---- Chart 2: share of customers still active after N months ----
fig, ax = plt.subplots(figsize=(8, 4.8))
for c in g.index:
    d = cu[cu.channel == c]; pts = []
    for m in range(0, 13):
        eligible = d[(((END.year - d.signup_month.dt.year) * 12 + END.month - d.signup_month.dt.month) >= m)]
        alive = eligible[(~eligible.churned) | (eligible.months_active > m)]
        pts.append(len(alive) / len(eligible) * 100)
    ax.plot(range(0, 13), pts, marker="o", label=c)
ax.set_xlabel("Months since sign-up"); ax.set_ylabel("Customers still active (%)"); ax.legend(frameon=False)
ax.set_title("Instagram customers leave fastest", loc="left", fontsize=13, fontweight="bold"); ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout(); plt.savefig("retention-curves.png", dpi=120); plt.close()

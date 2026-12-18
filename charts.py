"""Draw the Grand Egyptian Museum visits dashboard from gem_visits_clean.csv."""
import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv("gem_visits_clean.csv", parse_dates=["Visit_Date"])
GOLD, BLUE, GREY = "#c9a227", "#1f77b4", "#9aa5b1"

fig, ax = plt.subplots(2, 3, figsize=(18, 10))
fig.suptitle("Grand Egyptian Museum - Visits, October 2026 (simulated records)",
             fontsize=20, fontweight="bold")

# 1. Tickets per day
daily = df.groupby("Visit_Date")["Tickets"].sum()
ax[0, 0].plot(daily.index, daily.values, color=GOLD, marker="o", markersize=4)
ax[0, 0].set_title("Tickets sold per day")
ax[0, 0].tick_params(axis="x", rotation=45)
ax[0, 0].set_ylabel("Tickets")

# 2. Tickets by gallery
gallery = df.groupby("Gallery")["Tickets"].sum().sort_values()
bars = ax[0, 1].barh(gallery.index, gallery.values,
                     color=[GREY if g == "Unknown" else GOLD for g in gallery.index])
ax[0, 1].bar_label(bars)
ax[0, 1].set_title("Tickets by gallery")

# 3. Visitor type share
types = df.groupby("Visitor_Type")["Tickets"].sum()
ax[0, 2].pie(types.values, labels=types.index, autopct="%1.0f%%", startangle=90,
             colors=[BLUE, GOLD, GREY], textprops={"fontsize": 12})
ax[0, 2].set_title("Tickets by visitor type")

# 4. Revenue by visitor type
revenue = df.groupby("Visitor_Type")["Total_EGP"].sum() / 1_000_000
bars = ax[1, 0].bar(revenue.index, revenue.values, color=[BLUE, GOLD, GREY])
ax[1, 0].bar_label(bars, fmt="%.2f M")
ax[1, 0].set_title("Revenue by visitor type (million EGP)")

# 5. Payment method
pay = df["Payment_Method"].value_counts()
bars = ax[1, 1].bar(pay.index, pay.values, color=[GREY if p == "Unknown" else GOLD for p in pay.index])
ax[1, 1].bar_label(bars)
ax[1, 1].set_title("Visits by payment method")

# 6. Tickets by weekday
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
week = df.groupby(df["Visit_Date"].dt.day_name())["Tickets"].sum().reindex(order)
bars = ax[1, 2].bar([w[:3] for w in order], week.values, color=GOLD)
ax[1, 2].bar_label(bars)
ax[1, 2].set_title("Tickets by day of the week")

fig.text(0.5, 0.01, f"{len(df):,} visit records, {df['Tickets'].sum():,} tickets, "
         f"{df['Total_EGP'].sum() / 1_000_000:.2f} million EGP. Simulated data based on real GEM prices.",
         ha="center", fontsize=11)
plt.tight_layout(rect=[0, 0.03, 1, 0.95])
plt.savefig("dashboard.png", dpi=150)
print("Saved dashboard.png")
plt.show()

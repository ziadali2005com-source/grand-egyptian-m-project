"""Clean gem_visits_raw.csv step by step -> gem_visits_clean.csv + cleaning_log.csv."""
import pandas as pd

PRICES = {("Egyptian", "Adult"): 200, ("Egyptian", "Student/Child"): 100,
          ("Foreign", "Adult"): 1570, ("Foreign", "Student/Child"): 790,
          ("Resident", "Adult"): 790, ("Resident", "Student/Child"): 400}
log = []

def step(number, title, found):
    log.append({"Step": number, "What we did": title, "Rows affected": int(found)})
    print(f"Step {number}: {title}: {int(found)} rows")

df = pd.read_csv("gem_visits_raw.csv", dtype=str)
print(f"Raw data: {len(df)} rows\n")

# Step 1: remove exact duplicate rows
before = len(df)
df = df.drop_duplicates().reset_index(drop=True)
step(1, "Removed duplicate rows", before - len(df))

# Step 2: remove extra spaces and fix capital letters in text columns
changed = 0
for col in ["Visitor_Type", "Ticket_Type", "Payment_Method"]:
    new = df[col].str.strip().str.title()
    changed += (new.notna() & (new != df[col])).sum()
    df[col] = new
step(2, "Fixed spaces and capitals (Visitor_Type, Ticket_Type, Payment_Method)", changed)

# Step 3: convert dates to YYYY-MM-DD
formats = ["%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y", "%b %d, %Y"]
parsed = pd.Series(pd.NaT, index=df.index)
for fmt in formats:
    parsed = parsed.fillna(pd.to_datetime(df["Visit_Date"], format=fmt, errors="coerce"))
assert parsed.notna().all(), "unknown date format"
assert parsed.between("2026-10-01", "2026-10-31").all(), "date outside October 2026"
step(3, "Converted dates to YYYY-MM-DD", (parsed.dt.strftime("%Y-%m-%d") != df["Visit_Date"]).sum())
df["Visit_Date"] = parsed.dt.strftime("%Y-%m-%d")

# Step 4: remove 'EGP' and commas from price and total, convert to numbers
changed = 0
for col in ["Unit_Price_EGP", "Total_EGP"]:
    text = df[col].str.replace("EGP", "", regex=False).str.replace(",", "", regex=False).str.strip()
    changed += (df[col].notna() & (text != df[col])).sum()
    df[col] = pd.to_numeric(text)
step(4, "Removed 'EGP' text and commas from prices and totals", changed)

# Step 5: fill missing prices from the official price list
expected = pd.Series([PRICES[k] for k in zip(df["Visitor_Type"], df["Ticket_Type"])], index=df.index)
missing = df["Unit_Price_EGP"].isna()
df.loc[missing, "Unit_Price_EGP"] = expected[missing]
assert (df["Unit_Price_EGP"] == expected).all(), "a price does not match the price list"
step(5, "Filled missing Unit_Price_EGP from the price list", missing.sum())

# Step 6: fix missing or negative Tickets (Tickets = Total / Price)
df["Tickets"] = pd.to_numeric(df["Tickets"])
bad = df["Tickets"].isna() | (df["Tickets"] <= 0)
df.loc[bad, "Tickets"] = (df["Total_EGP"] / df["Unit_Price_EGP"]).round()
step(6, "Fixed missing or negative Tickets (Total / Price)", bad.sum())

# Step 7: fix missing or wrong Total_EGP (Total = Tickets x Price)
correct_total = (df["Tickets"] * df["Unit_Price_EGP"]).round(2)
wrong = df["Total_EGP"].isna() | ((df["Total_EGP"] - correct_total).abs() > 0.01)
df.loc[wrong, "Total_EGP"] = correct_total[wrong]
step(7, "Fixed missing or wrong Total_EGP (Tickets x Price)", wrong.sum())

# Step 8: missing Gallery and Payment_Method cannot be guessed
changed = 0
for col in ["Gallery", "Payment_Method"]:
    changed += df[col].isna().sum()
    df[col] = df[col].fillna("Unknown")
step(8, "Set missing Gallery and Payment_Method to 'Unknown'", changed)

# Step 9: final checks
df["Tickets"] = df["Tickets"].astype(int)
assert df["Visit_ID"].is_unique and df.notna().all().all()
assert (df["Tickets"].between(1, 6)).all()
assert ((df["Tickets"] * df["Unit_Price_EGP"] - df["Total_EGP"]).abs() < 0.01).all()
print(f"\nClean data: {len(df)} rows, no missing values, no duplicates")

df.to_csv("gem_visits_clean.csv", index=False)
pd.DataFrame(log).to_csv("cleaning_log.csv", index=False)

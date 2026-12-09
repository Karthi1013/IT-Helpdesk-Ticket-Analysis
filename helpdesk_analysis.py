"""
IT Helpdesk Ticket Analysis
Author: Karthi Ravi
Tools: Python, Pandas, Matplotlib

Run:  python helpdesk_analysis.py
If tickets.csv is not in the folder, a sample dataset of 5,000 tickets is created.
"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

DATA_FILE = "tickets.csv"
os.makedirs("charts", exist_ok=True)

# ---------------------------------------------------------------
# STEP 1: Load data (create sample data if no CSV is found)
# ---------------------------------------------------------------
def create_sample_data(n=5000):
    np.random.seed(7)
    cats = ["Password Reset", "Account Locked", "VPN Issue", "Outlook/Email",
            "Software Install", "Laptop/Hardware", "Printer Issue", "Network Issue"]
    probs = [.24, .15, .14, .13, .12, .09, .07, .06]
    avg_hours = {"Password Reset": 0.3, "Account Locked": 0.4, "VPN Issue": 2.5,
                 "Outlook/Email": 2, "Software Install": 6, "Laptop/Hardware": 18,
                 "Printer Issue": 4, "Network Issue": 8}
    esc_rate = {"Password Reset": .02, "Account Locked": .04, "VPN Issue": .22,
                "Outlook/Email": .15, "Software Install": .25, "Laptop/Hardware": .55,
                "Printer Issue": .2, "Network Issue": .45}
    hour_w = np.array([1,1,1,1,1,2,4,8,12,14,12,9,7,8,9,8,6,4,3,2,2,1,1,1], float)
    day_w = np.array([.22, .18, .17, .16, .15, .07, .05])

    category = np.random.choice(cats, n, p=probs)
    dates = pd.date_range("2026-01-05", "2026-06-28", freq="D")
    weekday_w = day_w[dates.dayofweek]
    day = np.random.choice(dates, n, p=weekday_w / weekday_w.sum())
    hour = np.random.choice(range(24), n, p=hour_w / hour_w.sum())
    minute = np.random.randint(0, 60, n)
    opened = pd.to_datetime(day) + pd.to_timedelta(hour, "h") + pd.to_timedelta(minute, "m")
    hours_taken = [np.random.exponential(avg_hours[c]) for c in category]
    closed = opened + pd.to_timedelta(hours_taken, "h")

    df = pd.DataFrame({
        "ticket_id": [f"INC{100000 + i}" for i in range(n)],
        "category": category,
        "priority": np.random.choice(["P1", "P2", "P3", "P4"], n, p=[.05, .15, .5, .3]),
        "opened_at": opened.round("min"),
        "closed_at": closed.round("min"),
        "escalated": ["Yes" if np.random.rand() < esc_rate[c] else "No" for c in category],
    })
    # add a few messy rows, like real data
    df.loc[np.random.choice(n, 30, replace=False), "category"] = None
    df.to_csv(DATA_FILE, index=False)
    print(f"Sample dataset created: {DATA_FILE}")

if not os.path.exists(DATA_FILE):
    create_sample_data()

df = pd.read_csv(DATA_FILE)
print("Rows loaded:", len(df))

# ---------------------------------------------------------------
# STEP 2: Clean data
# ---------------------------------------------------------------
df = df.dropna(subset=["category"])          # remove tickets with no category
df = df.drop_duplicates(subset=["ticket_id"])
df["opened_at"] = pd.to_datetime(df["opened_at"])
df["closed_at"] = pd.to_datetime(df["closed_at"])
df["resolution_hours"] = (df["closed_at"] - df["opened_at"]).dt.total_seconds() / 3600
df["day"] = df["opened_at"].dt.day_name()
df["hour"] = df["opened_at"].dt.hour

# SLA limit (hours) for each category
sla_limit = {"Password Reset": 1, "Account Locked": 1, "VPN Issue": 4, "Outlook/Email": 4,
             "Software Install": 8, "Laptop/Hardware": 24, "Printer Issue": 8, "Network Issue": 8}
df["sla_hours"] = df["category"].map(sla_limit)
df["sla_breach"] = df["resolution_hours"] > df["sla_hours"]
print("Rows after cleaning:", len(df))

# ---------------------------------------------------------------
# STEP 3: Analysis
# ---------------------------------------------------------------
print("\n1. MOST COMMON ISSUES")
counts = df["category"].value_counts()
print(pd.DataFrame({"Tickets": counts, "%": (counts / len(df) * 100).round(1)}))

print("\n2. AVERAGE RESOLUTION TIME (hours)")
avg_time = df.groupby("category")["resolution_hours"].mean().round(1).sort_values()
print(avg_time)

print("\n3. SLA BREACH RATE (%)")
print("Overall:", round(df["sla_breach"].mean() * 100, 1), "%")
sla = (df.groupby("category")["sla_breach"].mean() * 100).round(1).sort_values(ascending=False)
print(sla)

print("\n4. ESCALATION TO L2 (%)")
df["esc_flag"] = df["escalated"] == "Yes"
print("Overall:", round(df["esc_flag"].mean() * 100, 1), "%")
esc = (df.groupby("category")["esc_flag"].mean() * 100).round(1).sort_values(ascending=False)
print(esc)

print("\n5. PEAK TIMES")
day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
by_day = df["day"].value_counts().reindex(day_order)
by_hour = df["hour"].value_counts().sort_index()
print(by_day)
print("Top 3 busiest hours:", by_hour.sort_values(ascending=False).head(3).to_dict())

# ---------------------------------------------------------------
# STEP 4: Charts (saved in the charts folder)
# ---------------------------------------------------------------
def save_bar(series, title, xlabel, fname, horizontal=True):
    plt.figure(figsize=(8, 5))
    if horizontal:
        series.sort_values().plot(kind="barh", color="#2a6fdb")
        plt.xlabel(xlabel)
    else:
        series.plot(kind="bar", color="#2a6fdb")
        plt.ylabel(xlabel)
        plt.xticks(rotation=0)
    plt.title(title)
    plt.tight_layout()
    plt.savefig(f"charts/{fname}", dpi=120)
    plt.close()

save_bar(counts, "Tickets by Category", "Number of tickets", "1_tickets_by_category.png")
save_bar(avg_time, "Average Resolution Time", "Hours", "2_avg_resolution_time.png")
save_bar(sla, "SLA Breach Rate by Category", "% of tickets", "3_sla_breach.png")
save_bar(esc, "Escalation Rate to L2", "% of tickets", "4_escalation.png")
save_bar(by_day, "Tickets by Day of Week", "Number of tickets", "5_tickets_by_day.png", horizontal=False)

plt.figure(figsize=(9, 4))
by_hour.plot(kind="line", marker="o", color="#2a6fdb")
plt.title("Tickets by Hour of Day")
plt.xlabel("Hour (24h)")
plt.ylabel("Number of tickets")
plt.xticks(range(0, 24, 2))
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("charts/6_tickets_by_hour.png", dpi=120)
plt.close()

print("\nCharts saved in the 'charts' folder.")

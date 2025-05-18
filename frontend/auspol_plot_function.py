# ===================================================
# Team Number: 96
# Team Members: Student ID
#   - Dongqiao He : 1373829
#   - Muhan Chu : 1346862
#   - Haoran Guo : 1346476
#   - Hao Tian : 1342982
#   - Qiurong Li : 1383954
# ===================================================

# All plotting routines are organized into reusable functions for clarity and maintainability.
## Encapsulate the visualization function used in auspol_tag_analysis.ipynb
import requests
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates
import numpy as np

# hourly sentiment visualization about australia potilics post
def plot_sentiment_by_hour(url):
    payload = {"action": "hour", "top_n": 24}
    response = requests.post(url, json=payload)
    df = pd.DataFrame(response.json()["result"])
    sns.set(style='whitegrid')
    sns.set_context("talk", font_scale=1.0)
    plt.figure(figsize=(12, 6))
    ax = sns.lineplot(
        data=df,
        x='hour',
        y='sentiment',
        marker='o',
        color='seagreen',
        linewidth=2.5,
        markersize=8,
        label='Average Sentiment'
    )
    for x, y in zip(df['hour'], df['sentiment']):
        ax.text(x, y + 0.001, f'{y:.3f}', ha='center', va='bottom', fontsize=9)
    plt.title('Average Sentiment Score of Australian Politics Posts by Hour', fontsize=16, fontweight='bold', pad=15)
    plt.xlabel('Hour of Day', fontsize=13)
    plt.ylabel('Average Sentiment Score', fontsize=13)
    plt.xticks(ticks=range(0, 24), fontsize=11)
    plt.yticks(fontsize=11)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend()
    plt.tight_layout()
    plt.show()

# each weekday sentiment visualization about australia potilics post
def plot_sentiment_by_weekday(url): 
    payload = {"action": "weekday", "top_n": 7}
    response = requests.post(url, json=payload)
    df = pd.DataFrame(response.json()["result"])
    ordered_days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    df["weekday"] = pd.Categorical(df["weekday"], categories=ordered_days, ordered=True)
    df = df.sort_values("weekday")
    sns.set_style("whitegrid")
    sns.set_context("talk", font_scale=1.0)
    plt.figure(figsize=(10, 6))
    ax = sns.barplot(data=df, x='weekday', y='sentiment', palette="Greens")
    for i, row in df.reset_index().iterrows():
        ax.text(i, row['sentiment'] + 0.002, f"{row['sentiment']:.3f}", ha='center', fontsize=10)
    plt.title('Average Sentiment of Australian Politics Posts by Weekday', fontsize=16, fontweight='bold', pad=15)
    plt.xlabel('Weekday', fontsize=13)
    plt.ylabel('Average Sentiment Score', fontsize=13)
    plt.xticks(rotation=45, fontsize=11)
    plt.yticks(fontsize=11)
    plt.grid(axis='y', linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.show()

# histgram ditribution about 1000 australia potilics post
def plot_sentiment_distribution(url):
    payload = {"action": "date", "top_n": 1000} 
    response = requests.post(url, json=payload)
    df = pd.DataFrame(response.json()["result"])
    sns.set(style="whitegrid")
    plt.figure(figsize=(8, 5))
    sns.histplot(df["sentiment"], bins=30, kde=True, color="skyblue")
    plt.title("Distribution of Sentiment Scores of Australian Politics Posts", fontsize=15, fontweight="bold")
    plt.xlabel("Sentiment Score")
    plt.ylabel("Frequency")
    plt.tight_layout()
    plt.show()
    
def plot_sentiment_boxplot(url):
    payload = {"action": "date", "top_n": 1000}
    response = requests.post(url, json=payload)
    df = pd.DataFrame(response.json()["result"])
    plt.figure(figsize=(7,3.5))
    sns.boxplot(x=df["sentiment"], color="plum")
    plt.title("Boxplot of Sentiment Scores", fontsize=14, fontweight="bold")
    plt.xlabel("Sentiment Score")
    plt.tight_layout()
    plt.show()

# Monthly sentiment visualization about australia potilics post
def plot_sentiment_by_month(url):
    payload = {"action": "month", "top_n": 12}
    response = requests.post(url, json=payload)
    df = pd.DataFrame(response.json()["result"])
    df["month"] = pd.Categorical(df["month"], categories=list(range(1, 13)), ordered=True)
    df = df.sort_values("month")
    sns.set_style("whitegrid")
    sns.set_context("talk", font_scale=1.0)
    plt.figure(figsize=(10, 6))
    ax = sns.barplot(data=df, x='month', y='sentiment', palette="YlGnBu")
    for i, row in df.reset_index().iterrows():
        ax.text(i, row['sentiment'] + 0.002, f"{row['sentiment']:.3f}", ha='center', fontsize=10)
    plt.title('Average Sentiment of Australian Politics Posts by Month', fontsize=16, fontweight='bold', pad=15)
    plt.xlabel('Month', fontsize=13)
    plt.ylabel('Average Sentiment Score', fontsize=13)
    plt.xticks(ticks=range(0,12), labels=[str(i) for i in range(1,13)], fontsize=11)
    plt.yticks(fontsize=11)
    plt.grid(axis='y', linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.show()

# top 10 date sentiment visualization about australia potilics post
def plot_top10_best_days(url):
    payload = {"action": "date", "top_n": 10}
    response = requests.post(url, json=payload)
    df_date = pd.DataFrame(response.json()["result"])
    df_date["date"] = pd.to_datetime(df_date["date"]).dt.strftime("%Y-%m-%d")
    df_best = df_date.sort_values("sentiment", ascending=False)
    sns.set(style="whitegrid")
    plt.figure(figsize=(10, 5))
    ax = sns.barplot(
        data=df_best,
        x="date",
        y="sentiment",
        palette="Blues"
    )
    for idx, row in df_best.reset_index().iterrows():
        ax.text(idx, row["sentiment"] + 0.005, f"{row['sentiment']:.3f}",
                ha="center", va="bottom", fontsize=9)
    plt.title("10 Best Sentiment Days of Australian Politics Posts", fontsize=14, fontweight="bold")
    plt.xlabel("Date")
    plt.ylabel("Average Sentiment Score")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

# top 10 date jump sentiment visualization about australia potilics post
def plot_top10_sentiment_jumps(url):
    payload = {"action": "date", "top_n": 1000}
    response = requests.post(url, json=payload)
    df = pd.DataFrame(response.json()["result"])
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")
    df["change"] = df["sentiment"].diff().abs()
    top10_jumps = df.nlargest(10, "change").sort_values("change", ascending=False)
    top10_jumps["date_str"] = top10_jumps["date"].dt.strftime("%Y-%m-%d")
    plt.figure(figsize=(11,5))
    colors = sns.color_palette("coolwarm", n_colors=10)
    ax = sns.barplot(data=top10_jumps, x="date_str", y="change", palette=colors)

    for idx, row in top10_jumps.reset_index().iterrows():
        ax.text(idx, row["change"] + 0.015, f"{row['change']:.3f}", ha="center", fontsize=10)
    plt.title("Top 10 Largest Day-to-Day Sentiment Changes of Australian Politics Posts", fontsize=16, fontweight="bold", pad=12)
    plt.xlabel("Date", fontsize=13)
    plt.ylabel("Absolute Sentiment Change", fontsize=13)
    plt.xticks(rotation=30, fontsize=10)
    plt.yticks(fontsize=11)
    plt.tight_layout()
    plt.show()

# sentiment visualization about rolling averge for australia potilics post
def plot_sentiment_rolling_avg(url, window=7):
    payload = {"action": "date", "top_n": 1000}
    response = requests.post(url, json=payload)
    df = pd.DataFrame(response.json()["result"])
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")
    df["rolling"] = df["sentiment"].rolling(window=window, min_periods=1).mean()
    plt.figure(figsize=(12,5))
    plt.plot(df["date"], df["sentiment"], alpha=0.3, label="Daily Sentiment")
    plt.plot(df["date"], df["rolling"], color="tomato", linewidth=2, label=f"{window}-Day Rolling Avg")
    plt.title(f"Sentiment Trend with {window}-Day Rolling Average of Australian Politics Posts", fontsize=15, fontweight="bold")
    plt.xlabel("Date")
    plt.ylabel("Sentiment Score")
    plt.legend()
    plt.tight_layout()
    plt.show()
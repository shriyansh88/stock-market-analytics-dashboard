import streamlit as st
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt

from textblob import TextBlob
from newsapi import NewsApiClient


# ==========================
# NEWS API
# ==========================

newsapi = NewsApiClient(
    api_key="YOUR_NEWSAPI_KEY"  # Replace with your NewsAPI key
)


def get_news(company):

    news = newsapi.get_everything(
        q=company,
        language="en",
        page_size=10
    )

    return news["articles"]


def extract_headlines(articles):

    headlines = []

    for article in articles:
        headlines.append(
            article["title"]
        )

    return headlines


def get_sentiment(text):

    polarity = TextBlob(
        text
    ).sentiment.polarity

    if polarity > 0:
        return "Positive"

    elif polarity < 0:
        return "Negative"

    else:
        return "Neutral"


def sentiment_summary(company):

    articles = get_news(company)

    headlines = extract_headlines(
        articles
    )

    df = pd.DataFrame({
        "Headline": headlines
    })

    df["Sentiment"] = (
        df["Headline"]
        .apply(get_sentiment)
    )

    return df["Sentiment"].value_counts()

def sentiment_table(company):

    articles = get_news(company)

    headlines = extract_headlines(
        articles
    )

    df = pd.DataFrame({
        "Headline": headlines
    })

    df["Sentiment"] = (
        df["Headline"]
        .apply(get_sentiment)
    )

    return df


# ==========================
# DASHBOARD
# ==========================

st.title(
    "📈 Stock Market Analytics & News Sentiment Dashboard"
)

st.sidebar.title("Dashboard Controls")

stock = st.sidebar.selectbox(
    "Select a Stock",
    ["AAPL", "GOOGL", "MSFT", "NVDA", "TSLA"],
    index=None,
    placeholder="Select a Stock"
)

company_names = {
    "AAPL": "Apple",
    "GOOGL": "Google",
    "MSFT": "Microsoft",
    "NVDA": "NVIDIA",
    "TSLA": "Tesla"
}

period = st.sidebar.selectbox(
    "Select Period",
    ["6 Months", "1 Year", "2 Years", "5 Years"],
    index=None,
    placeholder="Select a Period"
)

period_map = {
    "6 Months": "6mo",
    "1 Year": "1y",
    "2 Years": "2y",
    "5 Years": "5y"
}

if period is not None:
    period = period_map[period]

if stock is not None and period is not None:
    st.info("👈 Please select a stock and time period from the sidebar to start analysis.")

    # ==========================
    # STOCK DATA
    # ==========================

    st.subheader(
        f"{company_names[stock]} Stock Analysis"
    )

    data = yf.download(
        stock,
        period=period
    )

    close_series = (
        data["Close"]
        .iloc[:, 0]
    )

    st.subheader(
        "Closing Price Trend"
    )

    st.line_chart(
        close_series
    )

    # ==========================
    # METRICS
    # ==========================

    current_price = float(
        close_series.iloc[-1]
    )

    first_price = float(
        close_series.iloc[0]
    )

    last_price = float(
        close_series.iloc[-1]
    )

    return_pct = (
        (last_price - first_price)
        / first_price
    ) * 100

    returns = (
        close_series
        .pct_change()
    )

    volatility = (
        returns.std()
    ) * 100

    if volatility != 0:
        return_risk = (
            return_pct
            / volatility
        )
    else:
        return_risk = 0

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Current Price",
            f"${current_price:.2f}"
        )

    with col2:
        st.metric(
            "Return (%)",
            f"{return_pct:.2f}%"
        )

    with col3:
        st.metric(
            "Risk (%)",
            f"{volatility:.2f}"
        )

    with col4:
        st.metric(
            "Return/Risk",
            f"{return_risk:.2f}"
        )

    # ==========================
    # MOVING AVERAGES
    # ==========================

    ma50 = (
        close_series
        .rolling(50)
        .mean()
    )

    ma200 = (
        close_series
        .rolling(200)
        .mean()
    )

    ma_df = pd.DataFrame({
        "Close": close_series,
        "MA50": ma50,
        "MA200": ma200
    })

    st.subheader(
        "Moving Average Analysis"
    )

    st.line_chart(
        ma_df
    )

    st.subheader(
        "Trend Signal"
    )

    if current_price > ma50.iloc[-1]:

        st.success(
            "Bullish Trend 📈"
        )

    else:

        st.error(
            "Bearish Trend 📉"
        )

    csv = data.to_csv().encode("utf-8")

    st.sidebar.markdown("---")

    st.sidebar.download_button(
        label="📥 Download CSV",
        data=csv,
        file_name=f"{stock}_data.csv",
        mime="text/csv"
    )

    # ==========================
    # NEWS SENTIMENT
    # ==========================

    positive = 0
    neutral = 1
    negative = 0

    try:

        sentiments = (
            sentiment_summary(stock)
        )

        positive = sentiments.get(
            "Positive",try
            0
        )

        neutral = sentiments.get(
            "Neutral",
            0
        )

        negative = sentiments.get(
            "Negative",
            0
        )

        st.subheader(
            "News Sentiment"
        )

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric(
                "Positive",
                positive
            )

        with c2:
            st.metric(
                "Neutral",
                neutral
            )

        with c3:
            st.metric(
                "Negative",
                negative
            )

    except Exception as e:

        st.warning(
            "News Sentiment could not be loaded."
        )

    st.subheader(
    "News Sentiment Distribution"
    )

    fig, ax = plt.subplots(
    figsize=(4,4)
    )

    if positive + neutral + negative == 0:
        positive = 1

    ax.pie(
        [positive, neutral, negative],
        labels=[
            "Positive",
            "Neutral",
            "Negative"
        ],
        autopct="%1.1f%%",
        radius=0.8
    )

    ax.set_title(
        f"{stock} News Sentiment"
    )

    st.pyplot(fig)

    st.subheader(
        "Latest News Headlines"
    )

    news_df = sentiment_table(stock)

    st.dataframe(
        news_df,
        use_container_width=True
    )

    # ==========================
    # INVESTMENT RECOMMENDATION
    # ==========================

    st.subheader(
        "Investment Recommendation"
    )

    if return_risk > 40:

        st.success(
            "Suitable for Conservative Investors"
        )

    elif return_risk > 15:

        st.info(
            "Suitable for Moderate Investors"
        )

    else:

        st.warning(
            "Suitable for Aggressive Investors"
        )

st.markdown(
    """
    <div style='text-align:center;
                color:gray;
                font-size:14px;'>
        Created by Shriyansh Jain | Stock Market Analytics Dashboard
    </div>
    """,
    unsafe_allow_html=True
)
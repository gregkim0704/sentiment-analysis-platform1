import streamlit as st
import plotly.express as px
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Optional

from database import db_session
from models.db_models import Company, Stakeholder, Emotion, SentimentResult, Article, Event

st.set_page_config(page_title="Stakeholder Sentiment Dashboard", layout="wide")

# Sidebar filters
def get_filter_options(session: Session):
    companies = session.query(Company).all()
    stakeholders = session.query(Stakeholder).all()
    emotions = session.query(Emotion).all()
    return companies, stakeholders, emotions

def fetch_sentiment_data(session: Session, company_id: Optional[int], stakeholder_id: Optional[int], emotion_id: Optional[int], start_date: datetime, end_date: datetime):
    query = session.query(SentimentResult, Emotion, Stakeholder, Company, Article)
    query = query.join(Emotion, SentimentResult.emotion_id == Emotion.id)
    query = query.join(Stakeholder, SentimentResult.stakeholder_id == Stakeholder.id)
    query = query.join(Company, Article.company_id == Company.id)
    query = query.join(Article, SentimentResult.article_id == Article.id)
    query = query.filter(SentimentResult.timestamp >= start_date, SentimentResult.timestamp <= end_date)
    if company_id:
        query = query.filter(Company.id == company_id)
    if stakeholder_id:
        query = query.filter(Stakeholder.id == stakeholder_id)
    if emotion_id:
        query = query.filter(Emotion.id == emotion_id)
    return query.all()

def aggregate_time_series(results, freq='D'):
    import pandas as pd
    data = []
    for sr, emotion, stakeholder, company, article in results:
        data.append({
            'timestamp': sr.timestamp,
            'emotion': emotion.label,
            'stakeholder': stakeholder.name,
            'company': company.name,
            'score': sr.score,
            'article_id': article.id,
            'article_title': article.title
        })
    if not data:
        return pd.DataFrame()
    df = pd.DataFrame(data)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.groupby([pd.Grouper(key='timestamp', freq=freq), 'emotion', 'stakeholder', 'company']).agg({'score': 'mean'}).reset_index()
    return df

def main():
    st.title("📊 Multi-Stakeholder Sentiment Analysis Dashboard")
    with db_session() as session:
        companies, stakeholders, emotions = get_filter_options(session)
        company_options = {c.name: c.id for c in companies}
        stakeholder_options = {s.name: s.id for s in stakeholders}
        emotion_options = {e.label: e.id for e in emotions}

        st.sidebar.header("Filters")
        company_sel = st.sidebar.selectbox("Company", ["All"] + list(company_options.keys()))
        stakeholder_sel = st.sidebar.selectbox("Stakeholder", ["All"] + list(stakeholder_options.keys()))
        emotion_sel = st.sidebar.selectbox("Emotion", ["All"] + list(emotion_options.keys()))
        days = st.sidebar.slider("Days Back", 7, 90, 30)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        company_id = company_options.get(company_sel) if company_sel != "All" else None
        stakeholder_id = stakeholder_options.get(stakeholder_sel) if stakeholder_sel != "All" else None
        emotion_id = emotion_options.get(emotion_sel) if emotion_sel != "All" else None

        st.info(f"Showing data from {start_date.date()} to {end_date.date()}")

        results = fetch_sentiment_data(session, company_id, stakeholder_id, emotion_id, start_date, end_date)
        df = aggregate_time_series(results, freq='D')

        if df.empty:
            st.warning("No sentiment data available for the selected filters.")
            return

        # Main time series plot
        fig = px.line(df, x='timestamp', y='score', color='emotion', line_dash='stakeholder',
                      facet_col='company', title="Emotion Trends Over Time")
        st.plotly_chart(fig, use_container_width=True)

        # Drilldown: Show articles for selected date/emotion
        st.subheader("Drilldown: Articles by Date/Emotion")
        if st.checkbox("Show Article Drilldown Table"):
            import pandas as pd
            articles_data = []
            for sr, emotion, stakeholder, company, article in results:
                articles_data.append({
                    'Date': sr.timestamp.date(),
                    'Company': company.name,
                    'Stakeholder': stakeholder.name,
                    'Emotion': emotion.label,
                    'Score': sr.score,
                    'Article Title': article.title,
                    'Article URL': article.url
                })
            adf = pd.DataFrame(articles_data)
            st.dataframe(adf)

        # Anomaly detection: highlight negative sentiment drops
        st.subheader("Alerts: Negative Sentiment Drops")
        neg_emotions = [e.label for e in emotions if '불안' in e.label or '분노' in e.label]
        neg_df = df[df['emotion'].isin(neg_emotions)]
        if not neg_df.empty:
            recent = neg_df[neg_df['timestamp'] > (end_date - timedelta(days=3))]
            if not recent.empty and recent['score'].mean() < -0.5:
                st.error(f"⚠️ Significant negative sentiment detected in the last 3 days! Mean score: {recent['score'].mean():.2f}")

if __name__ == "__main__":
    main()

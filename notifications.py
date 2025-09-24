import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from typing import List, Optional, Dict
import schedule
import threading

from config import config
from database import db_session
from models.db_models import Company, Stakeholder, Emotion, SentimentResult, User
from sqlalchemy.orm import Session
from sqlalchemy import func, and_

# --- Anomaly Detection ---
def detect_sentiment_drop(session: Session, window_days: int = 7, drop_threshold: float = -0.3) -> List[Dict]:
    """
    Detects significant drops in sentiment score for each stakeholder-company pair over the specified window.
    Returns a list of anomalies: [{company, stakeholder, emotion, prev_avg, curr_avg, drop, timestamp}]
    """
    now = datetime.utcnow()
    prev_start = now - timedelta(days=2*window_days)
    prev_end = now - timedelta(days=window_days)
    curr_start = now - timedelta(days=window_days)
    curr_end = now

    # Get all stakeholder-company-emotion pairs
    pairs = session.query(
        SentimentResult.company_id,
        SentimentResult.stakeholder_id,
        SentimentResult.emotion_id
    ).distinct().all()

    anomalies = []
    for company_id, stakeholder_id, emotion_id in pairs:
        # Previous window average
        prev_avg = session.query(func.avg(SentimentResult.score)).filter(
            SentimentResult.company_id == company_id,
            SentimentResult.stakeholder_id == stakeholder_id,
            SentimentResult.emotion_id == emotion_id,
            SentimentResult.timestamp >= prev_start,
            SentimentResult.timestamp < prev_end
        ).scalar() or 0.0
        # Current window average
        curr_avg = session.query(func.avg(SentimentResult.score)).filter(
            SentimentResult.company_id == company_id,
            SentimentResult.stakeholder_id == stakeholder_id,
            SentimentResult.emotion_id == emotion_id,
            SentimentResult.timestamp >= curr_start,
            SentimentResult.timestamp <= curr_end
        ).scalar() or 0.0
        drop = curr_avg - prev_avg
        if drop <= drop_threshold:
            company = session.query(Company).get(company_id)
            stakeholder = session.query(Stakeholder).get(stakeholder_id)
            emotion = session.query(Emotion).get(emotion_id)
            anomalies.append({
                'company': company.name if company else str(company_id),
                'stakeholder': stakeholder.name if stakeholder else str(stakeholder_id),
                'emotion': emotion.label if emotion else str(emotion_id),
                'prev_avg': prev_avg,
                'curr_avg': curr_avg,
                'drop': drop,
                'timestamp': curr_end
            })
    return anomalies

# --- Email Sending ---
def send_email(subject: str, body: str, recipients: List[str]):
    msg = MIMEMultipart()
    msg['From'] = config.SMTP_SENDER
    msg['To'] = ', '.join(recipients)
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))
    try:
        with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
            if getattr(config, 'SMTP_USE_TLS', False):
                server.starttls()
            if getattr(config, 'SMTP_USERNAME', None):
                server.login(config.SMTP_USERNAME, config.SMTP_PASSWORD)
            server.sendmail(config.SMTP_SENDER, recipients, msg.as_string())
    except Exception as e:
        print(f"[Email Error] {e}")

# --- Alerting ---
def check_and_alert_anomalies():
    with db_session() as session:
        anomalies = detect_sentiment_drop(session)
        if anomalies:
            subject = '[Alert] Sentiment Drop Detected'
            body = 'The following significant sentiment drops were detected:\n\n'
            for a in anomalies:
                body += (
                    f"Company: {a['company']}\n"
                    f"Stakeholder: {a['stakeholder']}\n"
                    f"Emotion: {a['emotion']}\n"
                    f"Previous Avg: {a['prev_avg']:.2f}\n"
                    f"Current Avg: {a['curr_avg']:.2f}\n"
                    f"Drop: {a['drop']:.2f}\n"
                    f"Timestamp: {a['timestamp']}\n\n"
                )
            # Get admin emails
            admins = session.query(User).filter(User.role == 'admin').all()
            recipients = [a.email for a in admins if a.email]
            if recipients:
                send_email(subject, body, recipients)
            else:
                print("[Alert] No admin emails found.")
        else:
            print("[Alert] No anomalies detected.")

# --- Periodic Reporting ---
def generate_report(session: Session, days: int = 7) -> str:
    """Generates a summary report of sentiment trends and recent anomalies."""
    now = datetime.utcnow()
    start = now - timedelta(days=days)
    companies = session.query(Company).all()
    stakeholders = session.query(Stakeholder).all()
    emotions = session.query(Emotion).all()
    report = f"Sentiment Report ({start.date()} ~ {now.date()})\n\n"
    for company in companies:
        for stakeholder in stakeholders:
            for emotion in emotions:
                avg_score = session.query(func.avg(SentimentResult.score)).filter(
                    SentimentResult.company_id == company.id,
                    SentimentResult.stakeholder_id == stakeholder.id,
                    SentimentResult.emotion_id == emotion.id,
                    SentimentResult.timestamp >= start,
                    SentimentResult.timestamp <= now
                ).scalar()
                if avg_score is not None:
                    report += (
                        f"Company: {company.name}, Stakeholder: {stakeholder.name}, "
                        f"Emotion: {emotion.label}, Avg Score: {avg_score:.2f}\n"
                    )
    # Add anomalies
    anomalies = detect_sentiment_drop(session)
    if anomalies:
        report += "\nRecent Anomalies:\n"
        for a in anomalies:
            report += (
                f"Company: {a['company']}, Stakeholder: {a['stakeholder']}, "
                f"Emotion: {a['emotion']}, Drop: {a['drop']:.2f}, Time: {a['timestamp']}\n"
            )
    return report

def send_periodic_report():
    with db_session() as session:
        report = generate_report(session)
        # Get all user emails (or filter by role if needed)
        users = session.query(User).all()
        recipients = [u.email for u in users if u.email]
        if recipients:
            send_email('[Report] Weekly Sentiment Report', report, recipients)
        else:
            print("[Report] No user emails found.")

# --- Scheduler (optional, for standalone use) ---
def start_scheduler():
    # Schedule anomaly check every hour
    schedule.every(1).hours.do(check_and_alert_anomalies)
    # Schedule report every Monday at 8am
    schedule.every().monday.at("08:00").do(send_periodic_report)
    def run_scheduler():
        while True:
            schedule.run_pending()
    t = threading.Thread(target=run_scheduler, daemon=True)
    t.start()

# For manual/CLI use
if __name__ == "__main__":
    check_and_alert_anomalies()
    send_periodic_report()
    # Uncomment to start background scheduler
    # start_scheduler()

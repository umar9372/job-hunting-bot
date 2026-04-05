import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# EMAIL SETTINGS
MY_EMAIL = "your-email@gmail.com" # Replace with your sender email
APP_PASSWORD = "your-app-password" # Replace with your Gmail App Password
TARGET_EMAIL = "shaikhkumar7276@gmail.com"

def send_alert_email(job_title, job_url, job_site, tailored_cv_path):
    subject = f"🔥 New Job Alert: {job_title} @ {job_site}"
    body = f"""
    Hi Umar,
    
    A new Java/React role has been found that matches your profile!
    
    Role: {job_title}
    Site: {job_site}
    
    View & Apply: {job_url}
    
    A tailored version of your CV has been prepared here: {tailored_cv_path}
    
    Good luck!
    Your automated Job Hunter Bot.
    """
    
    msg = MIMEMultipart()
    msg['From'] = MY_EMAIL
    msg['To'] = TARGET_EMAIL
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))
    
    try:
        if MY_EMAIL == "your-email@gmail.com":
             print("Email service not configured. Update MY_EMAIL and APP_PASSWORD in email_service.py.")
             return
             
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(MY_EMAIL, APP_PASSWORD)
        server.send_message(msg)
        server.quit()
        print(f"Email alert sent to {TARGET_EMAIL}")
    except Exception as e:
        print(f"Failed to send email: {e}")

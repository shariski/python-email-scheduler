from flask_mail import Mail, Message
from worker.db import db
from worker.models import Recipients

mail = Mail()

def send_email(payload: tuple) -> bool:
    print(payload)

    with db.session() as session, session.begin():
        recipients = db.session.query(Recipients.id, Recipients.email).limit(100).all()

    msg = Message(
        subject=payload.email_subject,
        body=payload.email_content,
        recipients=[r.email for r in recipients]
    )
    mail.send(msg)

    return True
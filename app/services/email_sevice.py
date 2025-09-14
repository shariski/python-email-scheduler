from flask_mail import Message
from app.db import db
from app.mail import mail
from app.models import Recipients

def send_email(payload: tuple) -> bool:
    print(payload)

    recipients = get_recipients()

    msg = Message(
        subject=payload.email_subject,
        body=payload.email_content,
        recipients=[r.email for r in recipients]
    )
    mail.send(msg)

    return True

def create_recipient(data):
    recipient = Recipients(**data)
    with db.session() as session, session.begin():
        session.add(recipient)
    
    return data

def get_recipients(limit=100):
    with db.session() as session, session.begin():
        recipients = db.session.query(Recipients.id, Recipients.email).limit(limit).all()

    return recipients

def delete_recipient(filter):
    with db.session() as session, session.begin():
        deleted = db.session.query(Recipients).filter(Recipients.id == filter["id"]).delete()

    return deleted

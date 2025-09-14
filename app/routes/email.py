from flask import Blueprint, jsonify, request
from datetime import datetime, timezone, timedelta
from app.services import save_task
from marshmallow import Schema, fields, ValidationError

email_bp = Blueprint("email", __name__)

class EmailSchema(Schema):
    event_id = fields.Int(required=True)
    email_subject = fields.Str(required=True)
    email_content = fields.Str(required=True)
    timestamp = fields.DateTime(format="%d %b %Y %H:%M", required=True)

@email_bp.route("/save_emails", methods=["POST"])
def save_emails():
    try:
        data = EmailSchema().load(request.get_json())

        data["timestamp"] = data["timestamp"].replace(
            tzinfo=timezone(timedelta(hours=8))
        ).astimezone(timezone.utc)
    except ValidationError as err:
        return {"errors": err.messages}, 400
    
    result = save_task(data)

    return result, 201

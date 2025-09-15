from flask import Blueprint, jsonify, request
from datetime import timezone, timedelta
from app.services import email_sevice, queue_service
from marshmallow import Schema, fields, ValidationError

email_bp = Blueprint("email", __name__)

class EmailSchema(Schema):
    event_id = fields.Int(required=True)
    email_subject = fields.Str(required=True)
    email_content = fields.Str(required=True)
    timestamp = fields.DateTime(format="%d %b %Y %H:%M", required=True)

class RecipientSchema(Schema):
    email = fields.Email(required=True)

class GetQueuesResponseSchema(Schema):
    id = fields.Int()
    event_id = fields.Int()
    email_subject = fields.Str()
    email_content = fields.Str()
    timestamp = fields.Str()
    created_at = fields.DateTime()
    retries = fields.Int()
    executions = fields.Int()

class GetRecipientsResponseSchema(Schema):
    id = fields.Int()
    email = fields.Email()
    

@email_bp.route("/save_emails", methods=["POST"])
def save_emails():
    try:
        data = EmailSchema().load(request.get_json())

        data["timestamp"] = data["timestamp"].replace(
            tzinfo=timezone(timedelta(hours=8))
        ).astimezone(timezone.utc)
    except ValidationError as err:
        return {"errors": err.messages}, 400
    
    result = queue_service.save_task(data)

    return result, 201

@email_bp.route("/add_recipient", methods=["POST"])
def add_recipient():
    try:
        data = RecipientSchema().load(request.get_json())
    except ValidationError as err:
        return {"errors": err.messages}, 400

    result = email_sevice.create_recipient(data)

    return result, 201

@email_bp.route("/recipients/delete/<int:id>", methods=["POST"])
def delete_recipient(id):
    result = email_sevice.delete_recipient(id)

    return {"deleted": result}, 200

@email_bp.route("/get_recipients", methods=["GET"])
def get_recipients():
    schema = GetRecipientsResponseSchema(many=True)
    recipients = email_sevice.get_recipients()

    result = { "recipients": schema.dump(recipients) }

    return jsonify(result), 200

@email_bp.route("/get_queues", methods=["GET"])
def get_queues():
    schema = GetQueuesResponseSchema(many=True)

    pending = queue_service.get_queues("pending")
    process = queue_service.get_queues("process")
    success = queue_service.get_queues("success")

    result = {
        "pending": schema.dump(pending),
        "process": schema.dump(process),
        "success": schema.dump(success)
    }

    return jsonify(result), 200

from flask import Flask, request, jsonify
import os
import json
import uuid
import logging

from DataBase.users import User
from DataBase.uploads import Upload
from DataBase import db
from sqlalchemy.exc import IntegrityError
from datetime import datetime

from logging.handlers import TimedRotatingFileHandler
from email_validator import validate_email, EmailNotValidError

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
LOGS_DIR = os.path.join(BASE_DIR, "logs", "api")
LOGS_FILE = os.path.join(LOGS_DIR, "api.log")
MAX_CONTENT_LENGTH = 20 * 1024 * 1024


def check_Directory_exist(dir):
    """
    This function will receives and will check if exist, if not will create them.
    """
    os.makedirs(dir, exist_ok=True)


# Check if directories is exist.
dir_list = [OUTPUT_DIR, UPLOAD_DIR, LOGS_DIR]
for dir in dir_list:
    check_Directory_exist(dir)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

# Log log definition with daily rotation.
handler = TimedRotatingFileHandler(
    LOGS_FILE, when="midnight", interval=1, backupCount=5, encoding="utf-8"
)
handler.setFormatter(
    logging.Formatter("[%(asctime)s] %(levelname)s in %(module)s: %(message)s")
)

# Set the log level to Info.
handler.setLevel(logging.INFO)

# Connect the log to the app.
app.logger.addHandler(handler)
app.logger.setLevel(logging.INFO)
logging.getLogger("werkzeug").addHandler(handler)


def get_current_time():
    """
    At this function will return the current time in format 'YYYYMMDDHHMMSS'.
    Useful to naming the 'pptx' files, before saving in uploads.
    """
    return datetime.now().strftime("%Y%m%d%H%M%S")


def get_uid():
    """
    At this function will create a unique identifier and return it.
    """
    return str(uuid.uuid4())


def create_new_file_name(old_filename, uniqe_id):
    """
    This function will will receives a file name.
    And will create a new name in "filename_timestamp_uid" format, to save it in uploads directory.
    """

    # Get the file base name, and create a new name in the new format.
    base_name = os.path.splitext(old_filename.filename)[0]
    new_file_name = f"{base_name}__{get_current_time()}__{uniqe_id}.pptx"

    return new_file_name


def get_The_Full_Path(file_name, uniqe_id):
    """
    This function will receives a file name.
    - Will generates a unique file name in "filename_timestamp_uid" format.
    - Also and returns its full path in the uploads directory.
    """

    new_name = create_new_file_name(file_name, uniqe_id)

    # Combines the uploads directory path with the new file name.
    full_path = os.path.join(UPLOAD_DIR, new_name)

    return full_path


def get_user_or_create(session, email):
    """
    At this function will receives and e-mail, and will find the user with given e-mail and return it, otherwise will be created.
    """

    # Find the user with the given e-mail, or None.
    user = session.query(User).filter_by(email=email).first()

    # Check if the user is exists, and create it if not.
    if user is None:
        user = User(email=email)

        # Add the user to the data base, and commit the change.
        session.add(user)
        session.commit()

    return user


def save_uploaded_file(file, uid):
    """
    At this function will save the uploaded file at the uploads directory.
    """

    upload_path = os.path.join(UPLOAD_DIR, uid + ".pptx")
    file.save(upload_path)

    return upload_path


def build_upload(uid, filename, user=None):
    """
    At this function will receives UID file name, user, and build Upload object.
    """

    return Upload(
        uid=uid,
        file_name=filename,
        upload_time=datetime.utcnow(),
        status="pending",
        user=user,
    )


def save_the_upload(session, upload):
    """
    At this function will save the uploaded object to the data base.
    """

    session.add(upload)
    session.commit()


@app.route("/upload", methods=["POST"])
def upload_presentation():
    """
    At this function client will upload presentation, will save in upload directory with unique UID,
    and return it in JSON format.
    """

    session = db.SessionLocal()
    upload_path = None

    try:
        # Receives the uploaded file from the user, return status 400 if the file if missing, and write to the log.
        file = request.files.get("file")

        if not file:
            app.logger.warning("Upload File Failed, There Ary No File Provide.")
            return jsonify({"error": "File Missing, Try To Upload"}), 400

        # Get the e-mail, file name, and generate UID.
        email = request.form.get("email")
        uid = get_uid()
        filename = file.filename

        if email and not is_the_mail_valid(email):
            return jsonify({"error": "E-mail Address Is Invalid"}), 400

        # Get or create user if the e-mail is provided.
        user = get_user_or_create(session, email) if email else None

        # Save the upload and build record, save it to the data base.
        upload_path = save_uploaded_file(file, uid)
        upload = build_upload(uid, filename, user)
        save_the_upload(session, upload)

        # Write the successfully upload to the log.
        app.logger.info(f"File {upload_path} Uploaded Successfully.")

        # Return the response to the client.
        return jsonify({"uid": uid})

    except Exception as ex:
        session.rollback()

        if upload_path is not None and os.path.isfile(upload_path):
            os.remove(upload_path)

        app.logger.error(f"Upload File Failed : {ex}")
        return jsonify({"error": "Internal server error", "details": str(ex)}), 500

    finally:
        session.close()


def find_file_by_uid(uid, diroctry):
    """
    This function will receives UID and directory, and will search and return the
    """

    for file_name in os.listdir(diroctry):
        if uid in file_name:
            return file_name
    return None


def is_the_mail_valid(email):
    """
    This function will receives e-mail adress, if it's valid return True, otherwise False.
    """

    try:
        validate_email(email)

    except EmailNotValidError:
        return False
    return True


def get_output_status(file_name):
    """
    This function will receives file name in the outputs folders, and will read...
    """

    # Build the full presentation path in the output directory.
    full_path = os.path.join(OUTPUT_DIR, file_name)

    # Open the presentation, and read the explanation.
    with open(full_path, "r") as f:
        presentation_gpt_explanation = json.load(f)

    # Split the file name.
    file_name_parts = file_name.split("__")

    # Return a dictionary that contains the status, file name, time stamp, and the explanation.
    return {
        "status": "done",
        "filename": file_name_parts[0] + ".pptx",
        "timestamp": file_name_parts[1],
        "explanation": presentation_gpt_explanation,
    }


def get_uploaded_object_filterd_by(session, model, col, val):
    """
    This function will receives session and model column and value to search.
    And will search the first record at the table, where column == value and return it.
    """
    return session.query(model).filter(getattr(model, col) == val).first()


def get_lastest_uplaod_with_file_user(session, user_id, filename):
    """
    This function will receives user Id and file name,
    and will return the last uploaded object with the given parameters.
    """

    return (
        session.query(Upload)
        .filter_by(user_id=user_id, file_name=filename)
        .order_by(Upload.upload_time.desc())
        .first()
    )


def build_status_respose(upload):
    """
    This function will receives a Upload object, and will return JSON with the status data.
    """

    return {
        "uid": upload.uid,
        "filename": upload.file_name,
        "status": upload.status,
        "upload_time": upload.upload_time,
        "finish_time": upload.finish_time,
        "error_message": upload.error_message,
    }


@app.route("/status", methods=["GET"])
def check_file_status():
    """
    Will receive a unique UID for file as a parameter, and will check the status.
    """

    session = db.SessionLocal()

    try:

        # Get the file UID, e-mail and file name from the URL query.
        uid = request.args.get("uid")
        email = request.args.get("email")
        file_name = request.args.get("filename")

        # Init a Upload object.
        uplaod = None

        # Get the upload by the UID if it's provided.
        if uid is not None:
            uplaod = get_uploaded_object_filterd_by(session, Upload, "uid", uid)

        # Get the user by the e-mail, if file name and e-mail are provided, and get the last upload.
        elif email and file_name:
            user = get_uploaded_object_filterd_by(session, User, "email", email)

            # Check if the user is exists, and get the last upload for user and file name.
            if user is not None:
                uplaod = get_lastest_uplaod_with_file_user(session, user.id, file_name)

        # If no valid parameters, write to the log and return with 400 HTTP status.
        else:
            app.logger.warning("Missing Parameters, Check Status Failed.")
            return jsonify({"error": "Missing Parameter (UID, E-mail, File Name)"}), 400

        # If the upload not found, write to error the log and return with 404 HTTP status.
        if not uplaod:
            app.logger.warning("Status Check Is Failed.")
            return jsonify({"status": "not found"}), 404

        return jsonify(build_status_respose(uplaod))

    except Exception as ex:
        app.logger.error(f"Get Status Upload Failed : {ex}")
        return jsonify({"error": "Internal server error", "details": str(ex)}), 500

    finally:
        session.close()


def from_time_to_str(date_time):
    """
    This function will receive date time and will return ISO string or None.
    """

    if isinstance(date_time, datetime):
        return date_time.isoformat()

    else:
        return None


@app.route("/history", methods=["GET"])
def get_the_upload_history():
    """
    At this function will receive e-mail as a URL paramter, and get the upload history for user by email.
    """

    session = db.SessionLocal()

    try:
        # Get the e-mail from the URL query.
        email = request.args.get("email")
        if email is None:
            return jsonify({"error": "E-mail Parameter Not Provide"}), 400

        # Validate the e-mail.
        if not is_the_mail_valid(email):
            return jsonify({"error": "E-mail Address Is Invalid"}), 400

        # Try to get the user by e-mail.
        user = get_uploaded_object_filterd_by(session, User, "email", email)
        if user is None:
            return jsonify([])

        # Get all the user uploads, by upload time order.
        uploads = (
            session.query(Upload)
            .filter_by(user_id=user.id)
            .order_by(Upload.upload_time.desc())
            .all()
        )

        # Build the result list.
        result = [
            {
                "uid": upload.uid,
                "filename": upload.file_name,
                "status": upload.status,
                "upload_time": from_time_to_str(upload.upload_time),
                "finish_time": from_time_to_str(upload.finish_time),
                "error_message": upload.error_message,
            }
            for upload in uploads
        ]

        return jsonify(result)

    except Exception as ex:
        app.logger.error(f"Get Upload History Failed : {ex}")
        return jsonify({"error": "Internal server error", "details": str(ex)}), 500

    finally:
        session.close()


if __name__ == "__main__":
    app.run(port=5000, debug=True)
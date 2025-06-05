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
LOGS_FILE = os.path.join(BASE_DIR, "logs", "api", "api.log")


def check_Directory_exist(dir):
    """
    This Function Will Receives And Will Check If Exist, If Not Will Create Them.
    """
    os.makedirs(dir, exist_ok=True)


# Check If Directories Is Exist.
dir_list = [OUTPUT_DIR, UPLOAD_DIR]
for dir in dir_list:
    check_Directory_exist(dir)

app = Flask(__name__)

# Log Log Definition With Daily Rotation.
handler = TimedRotatingFileHandler(LOGS_FILE, when="midnight", interval=1, backupCount=5, encoding="utf-8")
handler.setFormatter(logging.Formatter('[%(asctime)s] %(levelname)s in %(module)s: %(message)s'))

# Set The Log Level To Info.
handler.setLevel(logging.INFO)

# Connect The Log To The App.
app.logger.addHandler(handler)
app.logger.setLevel(logging.INFO)
logging.getLogger('werkzeug').addHandler(handler)


def get_current_time():
    """
    At This Function Will Return The Current Time In Format 'YYYYMMDDHHMMSS'.
    Useful To Naming The 'pptx' Files, Before Saving In Uploads.
    """
    return datetime.now().strftime("%Y%m%d%H%M%S")


def get_uid():
    """
    At This Function Will Create A Unique Identifier And Return It.
    """
    return str(uuid.uuid4())


def create_new_file_name(old_filename, uniqe_id):
    """
    This Function Will Will Receives A File Name.
    And Will Create A New Name In "filename_timestamp_uid" Format, To Save It In Uploads Directory. 
    """

    # Get The File Base Name, And Create A New Name In The New Format.
    base_name = os.path.splitext(old_filename.filename)[0]
    new_file_name = f'{base_name}__{get_current_time()}__{uniqe_id}.pptx'

    return new_file_name


def get_The_Full_Path(file_name, uniqe_id):
    """
    This Function Will Receives A File Name.
    - Will Generates A Unique File Name In "filename_timestamp_uid" Format.
    - Also And Returns Its Full Path In The Uploads Directory.
    """

    new_name = create_new_file_name(file_name, uniqe_id)

    # Combines The Uploads Directory Path With The New File Name.
    full_path = os.path.join(UPLOAD_DIR, new_name)

    return full_path


def get_user_or_create(session, email):
    """
    At This Function Will Receives And E-mail, And Will Find The User With Given E-mail And Return It, Otherwise Will Be Created.
    """

    # Find The User With The Given E-mail, Or None.
    user = session.query(User).filter_by(email=email).first()

    # Check If The User Is Exists, And Create It If Not.
    if user is None:
        user = User(email=email)

        # Add The User To The Data Base, And Commit The Change.
        session.add(user)
        session.commit()

    return user


def save_uploaded_file(file, uid):
    """
    At This Function Will Save The Uploaded File At The Uploads Directory.
    """

    upload_path = os.path.join(UPLOAD_DIR, uid + '.pptx')
    file.save(upload_path)

    return upload_path


def build_upload(uid, filename, user=None):
    """
    At This Function Will Receives UID File Name, User, And Build Upload Object.
    """

    return Upload(
        uid=uid,
        file_name=filename,
        upload_time=datetime.utcnow(),
        status="pending",
        user=user
    )


def save_the_upload(session, upload):
    """
    At This Function Will Save The Uploaded Object To The Data Base.
    """

    session.add(upload)
    session.commit()


@app.route("/upload", methods=["POST"])
def upload_presentation():
    """
    At This Function Client Will Upload Presentation, Will Save In Upload Directory with Unique UID,
    And Return It In JSON Format.
    """

    session = db.SessionLocal()

    try:
        # Receives The Uploaded File From The User, Return Status 400 If The File If Missing, And Write To The Log.
        file = request.files.get("file")

        if not file:
            app.logger.warning("Upload File Failed, There Ary No File Provide.")
            return jsonify({"error": "File Missing, Try To Upload"}), 400

        # Get The E-mail, File Name, And Generate UID.
        email = request.form.get("email")
        uid = get_uid()
        filename = file.filename

        # Get Or Create User if The Is Provided.
        user = get_user_or_create(session, email) if email else None

        # Save The Upload And Build Record, Save It To The Data Base.
        upload_path = save_uploaded_file(file, uid)
        upload = build_upload(uid, filename, user)
        save_the_upload(session, upload)

        # Write The Successfully Upload To The Log.
        app.logger.info(f'File {upload_path} Uploaded Successfully.')

        # Return The Response To The Client.
        return jsonify({"uid": uid})
    
    except Exception as ex:
        app.logger.error(f'Upload File Failed : {ex}')
        return jsonify({"error": "Internal server error", "details": str(ex)}), 500

    finally:
        session.close()


def find_file_by_uid(uid, diroctry):
    """
    This Function Will Receives UID And Directory, And Will Search And Return The 
    """

    for file_name in os.listdir(diroctry):
        if uid in file_name:
            return file_name
    return None


def is_the_mail_valid(email):
    """
    This Function Will Receives E-mail Adress, If It's Valid Return True, Otherwise False.
    """

    try:
        validate_email(email)

    except EmailNotValidError:
        return False
    return True


def get_output_status(file_name):
    """
    This Function Will Receives File Name In The Uploads Folders, And Will Read...
    """

    # Build The Full Presentation Path In The Output Directory.
    full_path = os.path.join(OUTPUT_DIR, file_name)

    # Open The Presentation, And Read The Explanation.
    with open(full_path, "r") as f:
        presentation_gpt_explanation = json.load(f)

    # Split The File Name.
    file_name_parts = file_name.split("__")

    # Return A Dictionary That Contains The Status, File Name, Time Stamp, And The Explanation. 
    return {
        "status": "done",
        "filename": file_name_parts[0] + ".pptx",
        "timestamp": file_name_parts[1],
        "explanation": presentation_gpt_explanation
    }


def get_uploaded_object_filterd_by(session, model, col, val):
    """
    This Function Will Receives Session And Model Column And Value To Search. 
    And Will Search The First Record At The Table, Where Column == Value And Return It.
    """
    return session.query(model).filter(getattr(model, col) == val).first()


def get_lastest_uplaod_with_file_user(session, user_id, filename):
    """
    This Function Will Receives User Id And File Name, 
    And Will Return The Last Uploaded Object With The Given Parameters.
    """

    return (session.query(Upload)
            .filter_by(user_id=user_id, file_name=filename)
            .order_by(Upload.upload_time.desc())
            .first())


def build_status_respose(upload):
    """
    This Function Will Receives A Upload Object, And Will Return JSON With The Status Data.
    """

    return {
        "uid": upload.uid,
        "filename": upload.file_name,
        "status": upload.status,
        "upload_time": upload.upload_time,
        "finish_time": upload.finish_time,
        "error_message": upload.error_message
    }


@app.route("/status", methods=["GET"])
def check_file_status():
    """
    Will Receive A Unique UID For File As A parameter, And Will Check The Status.
    """

    session = db.SessionLocal()

    try:

        # Get The File UID, E-mail And File Name From The URL Query.
        uid = request.args.get("uid")
        email = request.args.get("email")
        file_name = request.args.get("filename")

        # Init A Upload Object.
        uplaod = None

        # Get The Upload By The UID If It's Provided.
        if uid is not None:
            uplaod = get_uploaded_object_filterd_by(session, Upload, "uid", uid)

        # Get The User By The E-mail, If File Name And E-mail Are provided, And Get The Last Upload.  
        elif email and file_name:
            user = get_uploaded_object_filterd_by(session, User, "email", email)

            # Check If The User Is Exists, And Get The Last Upload For User And File Name.
            if user is not None:
                uplaod = get_lastest_uplaod_with_file_user(session, user.id, file_name)

        # If No Valid Parameters, Write To The Log And Return With 400 HTTP Status.
        else:
            app.logger.warning("Missing Parameters, Check Status Failed.")
            return jsonify({"error": "Missing Parameter (UID, E-mail, File Name)"}), 400

        # If The Upload Not Found, Write To Error The Log And Return With 404 HTTP Status.
        if not uplaod:
            app.logger.warning("Status Check Is Failed.")
            return jsonify({"status": "not found"}), 404

        return jsonify(build_status_respose(uplaod))
    
    except Exception as ex:
        app.logger.error(f'Get Status Upload Failed : {ex}')
        return jsonify({"error": "Internal server error", "details": str(ex)}), 500


    finally:
        session.close()


def from_time_to_str(date_time):
    """
    This Function Will Receive Date Time And Will Return ISO string or None.
    """

    if isinstance(date_time, datetime):
        return date_time.isoformat()

    else:
        return None


@app.route("/history", methods=["GET"])
def get_the_upload_history():
    """
    At This Function Will Receive E-mail As A URL Paramter, And Get The Upload History For User By Email.
    """

    session = db.SessionLocal()

    try:
        # Get The E-mail From The URL Query.
        email = request.args.get("email")
        if email is None:
            return jsonify({"error" : "E-mail Parameter Not Provide"}), 400

        # Validate The E-mail.
        if not is_the_mail_valid(email):
            return jsonify({"error" : "E-mail Address Is Invalid"}), 400

        # Try To Get The E-mail By E-mail.
        user = get_uploaded_object_filterd_by(session, User, "email", email)
        if user is None:
            return jsonify([])

        # Get All The User Uploads, By Upload Time Order.
        uploads = (session.query(Upload).filter_by(user_id=user.id).order_by(Upload.upload_time.desc()).all())

        # Build The Result List.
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
        app.logger.error(f'Get Upload History Failed : {ex}')
        return jsonify({"error": "Internal server error", "details": str(ex)}), 500

    finally:
        session.close()


if __name__ == "__main__":
    app.run(port=5000, debug=True)

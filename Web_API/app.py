from flask import Flask, request, jsonify
import os
import json
import uuid
from datetime import datetime
import logging
from logging.handlers import TimedRotatingFileHandler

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

# Conect The Log To The App.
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
    And Will Create A New Name In "filename_timestamp_uid" Format, To Save It In Uploades Directory. 
    """

    # Get The File Base Name, And Create A New Name In The New Format.
    base_name = os.path.splitext(old_filename.filename)[0]
    new_file_name = f'{base_name}__{get_current_time()}__{uniqe_id}.pptx'

    return new_file_name


def get_The_Full_Path(file_name, uniqe_id):
    """
    This Function Will Receives A File Name.
    - Will Generates A Unique File Name In "filename_timestamp_uid" Format.
    - Also And Returns Its Full Path In The Uploads Dirrctory.
    """

    new_name = create_new_file_name(file_name, uniqe_id)

    # Combines The Uploads Directory Path With The New File Name.
    full_path = os.path.join(UPLOAD_DIR, new_name)

    return full_path


@app.route("/upload", methods=["POST"])
def upload_presentation():
    """
    At This Function Clinet Will Upload Presentation, Will Save In Upload Dirctory with Uniqe UID,
    And Return It In JSON Format.
    """

    # Receives The Uploaded File From The User, Return Status 400 If The File If Missing, And Write To The Log.
    file = request.files.get("file")
    if not file:
        app.logger.warning("Upload File Failed, There Ary No File Provid.")
        return jsonify({"Error": "File Missing, Try To Uplaod"}), 400

    uid = get_uid()
    upload_file_path = get_The_Full_Path(file, uid)

    # Save The File And Write To The Log.
    file.save(upload_file_path)
    app.logger.info(f'File {upload_file_path} Uploaded Succssefly.')

    # Return The Response To The Clinet.
    return jsonify({"uid": uid})


def find_file_by_uid(uid, diroctry):
    """
    This Function Will Receives UID And Dirctory, And Will Search And Return The 
    """

    for file_name in os.listdir(diroctry):
        if uid in file_name:
            return file_name
    return None


def get_output_status(file_name):
    """
    This Function Will Receives File Name In The Uploads Foldes, And Will Read...
    """

    # Bulid The Full Presentation Path In The Output Directory.
    full_path = os.path.join(OUTPUT_DIR, file_name)

    # Open The Presentation, And Read The Explanation.
    with open(full_path, "r") as f:
        presentation_gpt_explanation = json.load(f)

    # Split The File Name.
    file_name_parts = file_name.split("__")

    # Retrun A Dictionry That Contians The Status, File Name, Time Stamp, And The Explanation. 
    return {
        "status": "done",
        "filename": file_name_parts[0] + ".pptx",
        "timestamp": file_name_parts[1],
        "explanation": presentation_gpt_explanation
    }


@app.route("/status", methods=["GET"])
def check_file_status():
    """
    Will Receives A Uniqe UID For File As A paramter, And Will Check The Status.
    """

    # Get The File UID From The URL Quere.
    uid = request.args.get("uid")

    # If The File UID Is Missing, Return Status 400.
    if not uid:
        app.logger.warning("Check Status Failed, There Ary No UID Provid.")
        return jsonify({"Error:": " UID Plaese Procid, And Try Again."}), 400

    # Check If If There An Output For The File, And Return The Status.
    file_at_output = find_file_by_uid(uid, OUTPUT_DIR)
    if file_at_output:
        app.logger.info(f'UID Checked: {uid}, Status: done')
        return jsonify(get_output_status(file_at_output))

    
    # Check If The User Has Upload The Presentation, But We Don't Handle It.
    uploads_dir = find_file_by_uid(uid, UPLOAD_DIR)
    if uploads_dir:
        app.logger.info(f'UID Checked: {uid}, Status: pending')
        return jsonify({"status": "pending"})

    # If The File Not Found In The Upload/Output Dirctory, Will Return 404 Status And Write The Appropriate Message To The Log.
    app.logger.info(f'UID Checked: {uid}, Status: not found')
    return jsonify({"status": "not found"}), 404


if __name__ == "__main__":
    app.run(port=5000, debug=True)

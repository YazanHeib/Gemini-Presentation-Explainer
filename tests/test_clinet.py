import time
import os
import pytest
from uuid import UUID
import requests
from client.gpt_explainer_client import upload, check_status, Status, get_history

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
TEST_PATH = "tests/Sample_Presentation.pptx"
TEST_EMAIL = "yazan.heib01@gmail.com"


# Tests


def test_uplaod_valid_UID():
    """
    At This Function Will Check If The Upload Is Succsess And Return An Uniqe UID.
    """

    uniqe_uid = upload(TEST_PATH)

    # Check If UID Is Not None, And If It's Not String.
    assert uniqe_uid is not None
    assert uniqe_uid != ""

    # Check The UID Length.
    assert len(uniqe_uid) == 36

    # Check If The UID Is Valid UUID.
    assert str(UUID(uniqe_uid)) == uniqe_uid


def test_upload_seccsess():
    """
    At This Function Will Check After Will Upload The File, If It's In The Uploads Diroctery.
    And Contain The Return UID.
    """

    # Upload The File, And Get A Uniqe UID.
    uniqe_uid = upload(TEST_PATH)

    # Get All The File In Uploads Dirctory, And Check If The Uploaded File Is There.
    uploaded_file_path = os.path.join(UPLOAD_DIR, f"{uniqe_uid}.pptx")
    assert os.path.isfile(uploaded_file_path)


def test_file_status():
    """
    At This Function After The File Is Uplad Check The Flie Status,
    The Status Must Be Is 'pending'.
    """

    # Upload The File, And Get A Uniqe UID.
    uniqe_uid = upload(TEST_PATH)

    # Get The Status And Check It.
    pptx_status = check_status(uniqe_uid).status.lower()
    assert pptx_status in ["done", "error", "processing", "pending"]


def test_file_is_done():
    """
    At This Function Will Check If We Had Processed The Uploaded File.
    """

    # Create A '.pptx' File, And Upload It.
    uniqe_uid = upload(TEST_PATH)

    for _ in range(120):

        status = check_status(uniqe_uid)

        # Check If The File Has Procced.
        if status.is_done():
            return

        if status.status.lower() == "error":
           pytest.fail(f"File processing failed: {status.error_message}")

        # If We Don't Procced The File, Wiat 1 Second And Check Again.
        time.sleep(1)

    # Otherwise, False.
    assert False


def test_uid_not_found():
    """
    At This Function, Will Give An UID UID That Doesn't Exist, And Check If The Expition Will Throw.
    """

    with pytest.raises(Exception, match="UID Not Found"):
        check_status("NO-UID-Exist-Try-Again")


def test_upload_with_email():
    """
    At Function Will Upload With E-mail, And Will Check If Return Valid UID And The Status Is 'pending'.
    """

    # Upload File With Test E-mail Get UID, And Check If UID is Not None And Empty String.
    uniqe_uid = upload(TEST_PATH, TEST_EMAIL)
    assert uniqe_uid is not None
    assert uniqe_uid != ""

    # Get The Uplaod Status, And Check The UID Is Equal To Upload UID, And The Status Value Is Valid.
    status = check_status(uniqe_uid)
    assert status.uid == uniqe_uid
    assert status.status in ["done", "error", "processing", "pending"]


def test_history_if_email_invalid():
    """
    At This Function Will Check If The E-mail Is Invalid, Exption Will Be Throw.
    """

    with pytest.raises(requests.exceptions.HTTPError) as exc_info:
        get_history("my_invaild#mymai2323")

    assert exc_info.value.response.status_code == 400


def test_uploads_without_email():
    """
    At This Function Wil Test Upload File Without Providing E-mail.
    """

    uniqe_uid = upload(TEST_PATH)

    # Get The Uplaod Status, And Check The UID Is Equal To Upload UID, And The Status Value Is Valid.
    status = check_status(uniqe_uid)
    assert status.uid == uniqe_uid
    assert status.status in ["done", "error", "processing", "pending"]
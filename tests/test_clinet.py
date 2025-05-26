import time
import os
import pytest
from client.gpt_explainer_client import upload, check_status, Status

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
TEST_PATH = "tests/C++_Templates.pptx"


# Tests 

def test_uplaod_valid_UID():
    """
    At This Method Will Check If The Upload Is Succsess And Return An Uniqe UID.
    """

    uniqe_uid = upload(TEST_PATH)

    # Check If UID Is Not None, And If It's Not String.
    assert uniqe_uid is not None
    assert uniqe_uid != ""

    # Check The UID Length.
    assert len(uniqe_uid) == 36


def test_upload_seccsess():
    """
    At This Method Will Check After Will Upload The File, If It's In The Uploads Diroctery.
    And Contain The Return UID.
    """

    # Upload The File, And Get A Uniqe UID.
    uniqe_uid = upload(TEST_PATH)

    # Get All The File In Uploads Dirctory, And Check If The Uploaded File Is There.
    uploads_dir = os.listdir(UPLOAD_DIR)
    assert any(uniqe_uid in file for file in uploads_dir)


def test_file_status():
    """
    At This Method After The File Is Uplad Check The Flie Status,
    The Status Must Be Is 'pending'.
    """

    # Upload The File, And Get A Uniqe UID.
    uniqe_uid = upload(TEST_PATH)

    # Get The Status And Check It.
    pptx_status = check_status(uniqe_uid).status.lower()
    assert pptx_status == "pending"


def test_file_is_done():
    """
    At This Method Will Check If We Had Processed The Uploaded File.
    """

    # Create A '.pptx' File, And Upload It.
    uniqe_uid = upload(TEST_PATH)

    for _ in range(20):

        # Check If The File Has Procced.
        if check_status(uniqe_uid).is_done():
            return
        # If We Don't Procced The File, Wiat 1 Second And Check Again.
        time.sleep(1)

    # Otherwise, False.
    assert False


def test_uid_not_found():
    """
    At This Method, Will Give An UID UID That Doesn't Exist, And Check If The Expition Will Throw.
    """

    with pytest.raises(Exception):
        check_status("NO-UID-Exist-Try-Again")

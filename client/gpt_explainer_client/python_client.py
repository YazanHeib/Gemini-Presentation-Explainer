import requests
from .Status import Status


def send_http_requset(method, url, **kwargs):
    """
    This Function Will Receives A 'Method' And URL and 'kwargs'.
    And Send HTTP Request Depending On The 'Method' To The Server, And Return The Response In 'JSON' Format. 
    """

    # Send A HTTP Request To The Server.
    server_response = requests.request(method, url, **kwargs)

    # Raise A Exception If The Server Return 404.
    if server_response.status_code == 404:
        raise Exception("Error : UID Not Found.")

    # Throw A Error If The Server Returned An Error Status Code, Otherwise Return The Server Response In A 'JSON' Format.
    server_response.raise_for_status()
    return server_response.json()


def build_the_email(email):
    """
    This Function Will Receives E-mail, If The E-mail Is provided Return It In Dictionary, Otherwise Empty Dictionary.
    """

    return {"email": email} if email else {}


def get_history(email):
    """
    This Function Will Receives E-mail And Will Return All The User Uploads By His E-mail.
    """

    if email is None:
        raise Exception("Email Is Requisite")

    response = send_http_requset("GET", "http://localhost:5000/history", params={"email": email})
    return response


def upload(file_path, email=None):
    """
    This Method Will Receives A File Path, And Upload It To The Server.
    """

    # Open The File In Binary Mode.
    with open(file_path, "rb") as f:
        # Prepare The Files Dictionary For The Request.
        files = {"file": f}
        data = build_the_email(email)

        # Send The File To The Server With 'send_http_request' Method, And Return The UID From The Response.
        response = send_http_requset("POST", "http://localhost:5000/upload", files=files, data=data)
        return response["uid"]


def check_status(uid=None, file_name=None, email=None):
    """
    At This Method Will Receives A Uid And Will Sends The Appropriate HTTP Request To The Web App.
    If It's Success Create A 'Status' Object And Return It, Otherwise Raises An Exception. 
    """

    paramters = {}

    # Add The Parameters To The Dictionary Based On The Input. 
    if uid is not None:
        paramters["uid"] = uid

    elif file_name and email:
        paramters["email"] = email
        paramters["filename"] = file_name

    else:
        raise Exception("Error, Invalid Parameters, Please Provide Them.")

    # Send A 'GET' Request To The Server With The Unique UID.
    data = send_http_requset("GET", "http://localhost:5000/status", params=paramters)

    # Otherwise Return A 'Status' Object That Contains The Sever Response.
    return Status(data)

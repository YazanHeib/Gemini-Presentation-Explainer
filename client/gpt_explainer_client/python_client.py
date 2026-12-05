import requests
from .Status import Status


def send_http_requset(method, url, **kwargs):
    """
    This function will receives a 'Method' and URL and 'kwargs'.
    And send HTTP request depending on the 'Method' to the server, and return the response in 'JSON' format.
    """

    # Send a HTTP request to the server.
    server_response = requests.request(method, url, timeout=30, **kwargs)

    # Raise a exception if the server return 404.
    if server_response.status_code == 404:
        raise Exception("Error : UID Not Found.")

    # Throw a error if the server returned an error status code, otherwise return the server response in a 'JSON' format.
    server_response.raise_for_status()
    return server_response.json()


def build_the_email(email):
    """
    This function will receives e-mail, if the e-mail is provided return it in dictionary, otherwise empty dictionary.
    """

    return {"email": email} if email else {}


def get_history(email):
    """
    This function will receives e-mail and will return all the user uploads by his e-mail.
    """

    if email is None:
        raise Exception("Email Is Requisite")

    response = send_http_requset(
        "GET", "http://localhost:5000/history", params={"email": email}
    )
    return response


def upload(file_path, email=None):
    """
    This method will receives a file path, and upload it to the server.
    """

    # Open the file in binary mode.
    with open(file_path, "rb") as f:
        # Prepare the files dictionary for the request.
        files = {"file": f}
        data = build_the_email(email)

        # Send the file to the server with 'send_http_request' method, and return the UID from the response.
        response = send_http_requset(
            "POST", "http://localhost:5000/upload", files=files, data=data
        )
        return response["uid"]


def check_status(uid=None, file_name=None, email=None):
    """
    At this method will receives a Uid and will sends the appropriate HTTP request to the web app.
    If it's success create a 'Status' object and return it, otherwise raises an exception.
    """

    paramters = {}

    # Add the parameters to the dictionary based on the input.
    if uid is not None:
        paramters["uid"] = uid

    elif file_name and email:
        paramters["email"] = email
        paramters["filename"] = file_name

    else:
        raise Exception("Error, Invalid Parameters, Please Provide Them.")

    # Send a 'GET' request to the server with the unique UID.
    data = send_http_requset("GET", "http://localhost:5000/status", params=paramters)

    # Otherwise return a 'Status' object that contains the sever response.
    return Status(data)
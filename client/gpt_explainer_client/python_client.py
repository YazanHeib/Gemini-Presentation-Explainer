import requests
from .Status import Status


def send_http_requset(method, url, **kwargs):
    """
    This Function Will Receives A 'Method' And URL and 'kwargs'.
    And Send HTTP Requst Depending On The 'Method' To The Server, And Return The Response In 'JSON' Format. 
    """

    # Send A HTTP Requset To The Server.
    server_response = requests.request(method, url, **kwargs)

    # Raise A Exception If The Server Return 404.
    if server_response.status_code == 404:
        raise Exception("Error : UID Not Found.")

    # Throw A Error If The Server Returned An Error Status Code, Otherwise Return The Server Response In A 'JSON' Format.
    server_response.raise_for_status()
    return server_response.json()


def upload(file_path):
    """
    This Method Will Will Receives A File Path, And Upload It To The Server.
    """

    # Open The File In Binary Mode.
    with open(file_path, "rb") as f:
        # Send The File To The Server With 'send_http_requset' Method.
        response = send_http_requset("POST", "http://localhost:5000/upload", files={'file': f})
        return response["uid"]

def check_status(uid):
    """
    At This Method Will Receives A Uid And Will Sends The Appropriate HTTP Request To The Web App.
    If It's Succsess Create A 'Status' Object And Return It, Otherwise Raises An Exception. 
    """

    # Send A 'GET' Requset To The Server With The Uniqe UID.
    data = send_http_requset("GET", "http://localhost:5000/status", params={"uid": uid})

    # Otherwise Return A 'Status' Object That Conatins The Sever Response.
    return Status(data)

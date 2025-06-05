import requests


class Status:
    """
    This Class Will Represents That Presentation Status.
    """

    def __init__(self, data):
        """
        Constructor That Initializes a Status object.
        """
        self.uid = data.get("uid")
        self.filename = data.get("filename")
        self.status = data.get("status")
        self.upload_time = data.get("upload_time")
        self.finish_time = data.get("finish_time")
        self.error_message = data.get("error_message")
        self.timestamp = data.get("timestamp")
        self.explanation = data.get("explanation")

    
    def is_done(self):
        """
        At This Method Will Return True If The 'status' is Done, Otherwise Return False.
        """
        if self.status == "done":
            return True
        return False

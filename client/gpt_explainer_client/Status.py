import requests


class Status:
    """
    This class will represents that presentation status.
    """

    def __init__(self, data):
        """
        Constructor that initializes a Status object.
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
        At this method will return True if the 'status' is done, otherwise return False.
        """
        if self.status == "done":
            return True
        return False
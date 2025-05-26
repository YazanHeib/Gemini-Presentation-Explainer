import requests


class Status:
    """
    This Class Will Represents That Presntation Status.
    """

    def __init__(self, data):
        """
        Constructor That Initializes a Status object.
        """
        self.filename = data.get("filename")
        self.status = data.get("status")
        self.timestamp = data.get("timestamp")
        self.explanation = data.get("explanation")

    
    def is_done(self):
        """
        At This Method Will Return True If The 'status' is Done, Otherwise Return False.
        """
        if self.status == "done":
            return True
        return False

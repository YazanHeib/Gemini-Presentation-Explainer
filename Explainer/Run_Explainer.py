import os
from datetime import datetime
import json
import asyncio
import logging

from Explainer.GPT_Explainer import gptExplainer
from Explainer.PresentationHandler import PresentationHandler
from DataBase import db
from DataBase.uploads import Upload

from logging.handlers import TimedRotatingFileHandler


UPLOADS_DIR = "uploads"
OUTPUTS_DIR = "outputs"
LOGS_DIR = "logs/explainer"

LOG_FILE = os.path.join(LOGS_DIR, "explainer.log")


def check_Directory_exist(dir):
    """
    This Function Will Receives And Will Check If Exist, If Not Will Create Them.
    """
    os.makedirs(dir, exist_ok=True)


# Check If Directories Is Exist.
dir_list = [UPLOADS_DIR, OUTPUTS_DIR, LOGS_DIR]
for dir in dir_list:
    check_Directory_exist(dir)

# Log Definition With Daily Rotation.
explainer_logger = logging.getLogger("explainer_logger")

# Set The Daily Rotation And Set The Format.
handler = TimedRotatingFileHandler(LOG_FILE, when="midnight", interval=1, backupCount=5, encoding="utf-8")
handler.setFormatter(logging.Formatter('[%(asctime)s] %(levelname)s: %(message)s'))

# Set The Log Level To Info ,Connect The Log To The App.
handler.setLevel(logging.INFO)
explainer_logger.setLevel(logging.INFO)
explainer_logger.addHandler(handler)


class Run_Explainer:
    """
    This Class Will Run The 'GPT_Explainer' Class Forever In This Logic.
    Check The Upload Directory, If Their Any File Will Process Them.
    """

    def __init__(self, api_key):
        """
        Constructor Will Init The api_key.
        """

        self.__api_key = api_key

    
    def check_if_processed(self, upload):
        """
        This Method Will Receive A Upload And Will Check If Already Been Processed, And Return True, Otherwise False.
        """

        if upload.status == "done" or upload.status == "error":
            return True
        else:
            return False

    
    def get_output_file_name(self, upload):
        """
        This Method Will Receives Upload Will Return The Output File Name, If The Upload Had UID Return With '<File_uid>.json' Format, Otherwise None.
        """

        if hasattr(upload, "uid") and upload.uid:
            return f'{upload.uid}.json'
        return None

    
    def read_Presentation(self, upload):
        """
        This Method Will Open The Presentation Read It, And Return The Presentation Slides.
        """

        # Create A 'PresentationHandler' Object, And Open The Presentation.
        pptx_path = os.path.join(UPLOADS_DIR, upload.uid + ".pptx")
        handler = PresentationHandler(pptx_path)
        open_presentation = handler.openPresentation()

        # Read The Slide, And Return Them.
        slides = handler.read_presentation(open_presentation)
        return slides

    
    def get_full_path(self, dir, file_name):
        """
        This Method Will Receives A Directory And File Name And Will Return The Full File Path.
        """

        return os.path.join(dir, file_name)

    
    async def explain_and_save(self, slides, output_path):
        """
        This Method Will Send All The Slides To Gemini To Get Explain About And Save The Output In 'outputs' Directory.
        """

        slides_explainer = gptExplainer(self.__api_key, output_path)
        await slides_explainer.handle_presentation(slides)

    
    def set_status_to_processing(self, session, upload):
        """
        This Method Will Receives Data Base Session, And Upload Object.
        And Set The Upload Status To 'processing', And Commit The Change At The Data Base.
        """

        # Set The Upload Status, And Commit The Change.
        upload.status = "processing"
        session.commit()

        explainer_logger.info(f"[Explainer] Processing: {upload}")

    
    def set_status_to_final(self, session, upload, status, error_msg):
        """
        This Method Will Receives Data Base Session, And Upload Object.
        And Set The Upload Status To The Parameter Status (done Or error).
        Set The Finish Time, And Commit The Change At The Data Base.
        """

        # Set The Upload Status, And Data Time, Error Message, And Commit The Change At The Data Base. 
        upload.status = status
        upload.finish_time = datetime.utcnow()
        upload.error_message = error_msg
        session.commit()

    
    def try_to_read_slides(self, upload):
        """
        At This Method Will Receives Upload Object, And Will Try To Read The Presentation Slides.
        """

        slides = self.read_Presentation(upload)

        if not slides:
            raise Exception("Error : No Text That Found At The Presentation.")
        else:
            return slides

    
    async def try_to_explain_slides(self, slides, output_path):
        """
        This Method Will Receives Presentation Slides And The Output File Path, And Try To Explain It And Save It.
        """

        await self.explain_and_save(slides, output_path)

    
    async def process_the_upload_object(self, session, upload):
        """
        This Method Will Receives Data Base Session, And Upload Object.
        And Will Process The Upload Object By Reading The Presentation Slide, Explain Them.
        Save The Explanation At The Output Directory, And Set The Upload Status.
        """

        # Check If The Upload Processed.
        if self.check_if_processed(upload):
            return

            # Set The Upload Status To 'processing', And Build The Output File Path. 
        self.set_status_to_processing(session, upload)
        output_path = self.get_full_path(OUTPUTS_DIR, self.get_output_file_name(upload))

        try:

            # Read The Slides From The Presentation, And Explain Them.
            slides = self.try_to_read_slides(upload)
            await self.try_to_explain_slides(slides, output_path)

            # Set The Upload Status To 'done', And Write Success Message To The Logger.
            self.set_status_to_final(session, upload, "done", None)
            explainer_logger.info(f'[Explainer] Done: {output_path}')

        except Exception as ex:

            # If We Had Error At The Processing Set The Upload Status To 'error', And Write Error Message To The Logger. 
            self.set_status_to_final(session, upload, "error", str(ex))
            explainer_logger.error(f'[Explainer] Failed: {upload.uid}, Error: {ex}')

    
    async def run_explainer_forever(self):
        """
        At This Method Will Run Explainer For Ever.
        - Scan The Uploads Directory Every 10 Seconds.
        - If it Will Found A New File, Will Explain It With Gemini.
        - Save The Explanation In The Outputs Directory With '.json' Suffix.
        """

        explainer_logger.info("[Explainer] Started Running...")

        while True:

            # Create A New Data Base Session.
            session = db.SessionLocal()

            try:

                # Get All The Uploads That Has 'pending' Status To Process Them.
                pending_uploads_at_db = session.query(Upload).filter_by(status="pending").all()

                # Process All The Upload We Had Found.
                for upload in pending_uploads_at_db:
                    await self.process_the_upload_object(session, upload)

            finally:
                session.close()

            # Wait 10 Seconds, And Check Again.     
            await asyncio.sleep(10)



if __name__ == "__main__":
    import sys

    api_key = os.getenv("GEMINI_API_KEY")

    # Check If We Don't Have 'API KEY'.
    if not api_key:
        print("Error : Please Provide A API KEY, And Try Again")
        sys.exit(1)

    explainer = Run_Explainer(api_key)
    asyncio.run(explainer.run_explainer_forever())

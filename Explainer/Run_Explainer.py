import os
from datetime import datetime
import json
import asyncio
import logging
from dotenv import load_dotenv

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
    This function will receives and will check if exist, if not will create them.
    """
    os.makedirs(dir, exist_ok=True)


# Check if directories is exist.
dir_list = [UPLOADS_DIR, OUTPUTS_DIR, LOGS_DIR]
for dir in dir_list:
    check_Directory_exist(dir)

# Log definition with daily rotation.
explainer_logger = logging.getLogger("explainer_logger")

# Set the daily rotation and set the format.
handler = TimedRotatingFileHandler(
    LOG_FILE, when="midnight", interval=1, backupCount=5, encoding="utf-8"
)
handler.setFormatter(logging.Formatter("[%(asctime)s] %(levelname)s: %(message)s"))

# Set the log level to Info ,connect the log to the app.
handler.setLevel(logging.INFO)
explainer_logger.setLevel(logging.INFO)
explainer_logger.addHandler(handler)


class Run_Explainer:
    """
    This class will run the 'GPT_Explainer' class forever in this logic.
    Check the upload data base, if their any file will process them.
    """

    def __init__(self, api_key):
        """
        Constructor will init the api_key.
        """

        self.__api_key = api_key

    def check_if_processed(self, upload):
        """
        This method will receive a upload and will check if already been processed, and return True, otherwise False.
        """

        if upload.status == "done" or upload.status == "error":
            return True
        else:
            return False

    def get_output_file_name(self, upload):
        """
        This method will receives upload will return the output file name, if the upload had UID return with '<File_uid>.json' format, otherwise None.
        """

        if hasattr(upload, "uid") and upload.uid:
            return f"{upload.uid}.json"
        return None

    def read_Presentation(self, upload):
        """
        This method will open the presentation read it, and return the presentation slides.
        """

        # Create a 'PresentationHandler' object, and open the presentation.
        pptx_path = os.path.join(UPLOADS_DIR, upload.uid + ".pptx")
        handler = PresentationHandler(pptx_path)
        open_presentation = handler.openPresentation()

        # Read the slide, and return them.
        slides = handler.read_presentation(open_presentation)
        return slides

    def get_full_path(self, dir, file_name):
        """
        This method will receives a directory and file name and will return the full file path.
        """

        return os.path.join(dir, file_name)

    async def explain_and_save(self, slides, output_path):
        """
        This method will send all the slides to Gemini to get explain about and save the output in 'outputs' directory.
        """

        slides_explainer = gptExplainer(self.__api_key, output_path)
        await slides_explainer.handle_presentation(slides)

    def set_status_to_processing(self, session, upload):
        """
        This method will receives data base session, and Upload object.
        And set the upload status to 'processing', and commit the change at the data base.
        """

        # Set the upload status, and commit the change.
        upload.status = "processing"
        session.commit()

        explainer_logger.info(f"[Explainer] Processing: {upload}")

    def set_status_to_final(self, session, upload, status, error_msg):
        """
        This method will receives data base session, and Upload object.
        And set the upload status to the parameter status (done or error).
        Set the finish time, and commit the change at the data base.
        """

        # Set the upload status, and data time, error message, and commit the change at the data base.
        upload.status = status
        upload.finish_time = datetime.utcnow()
        upload.error_message = error_msg
        session.commit()

    def try_to_read_slides(self, upload):
        """
        At this method will receives Upload object, and will try to read the presentation slides.
        """

        slides = self.read_Presentation(upload)

        if not slides:
            raise Exception("Error : No Text That Found At The Presentation.")
        else:
            return slides

    async def try_to_explain_slides(self, slides, output_path):
        """
        This method will receives presentation slides and the output file path, and try to explain it and save it.
        """

        await self.explain_and_save(slides, output_path)

    async def process_the_upload_object(self, session, upload):
        """
        This method will receives data base session, and Upload object.
        And will process the Upload object by reading the presentation slide, explain them.
        Save the explanation at the output directory, and set the upload status.
        """

        # Check if the upload processed.
        if self.check_if_processed(upload):
            return

        try:
            # Set the upload status to 'processing', and build the output file path.
            self.set_status_to_processing(session, upload)
            output_path = self.get_full_path(
                OUTPUTS_DIR, self.get_output_file_name(upload)
            )

            # Read the slides from the presentation, and explain them.
            slides = self.try_to_read_slides(upload)
            await self.try_to_explain_slides(slides, output_path)

            # Set the upload status to 'done', and write success message to the logger.
            self.set_status_to_final(session, upload, "done", None)
            explainer_logger.info(f"[Explainer] Done: {output_path}")

        except Exception as ex:

            session.rollback()

            # If we had error at the processing set the upload status to 'error', and write error message to the logger.
            self.set_status_to_final(session, upload, "error", str(ex))
            explainer_logger.error(f"[Explainer] Failed: {upload.uid}, Error: {ex}")

    async def run_explainer_forever(self):
        """
        At this method will run Explainer for ever.
        - Scan the uploads data base every 10 seconds.
        - If it will found a new file, will explain it with Gemini.
        - Save the explanation in the outputs directory with '.json' suffix.
        """

        explainer_logger.info("[Explainer] Started Running...")

        while True:

            # Create a new data base session.
            session = db.SessionLocal()

            try:

                # Get all the uploads that has 'pending' status to process them.
                pending_uploads_at_db = (
                    session.query(Upload)
                    .filter(Upload.status.in_(["pending", "processing"]))
                    .all()
                )

                # Process all the upload we had found.
                for upload in pending_uploads_at_db:
                    await self.process_the_upload_object(session, upload)

            except Exception as ex:
                session.rollback()
                explainer_logger.error(f"[Explainer] Database processing failed: {ex}")

            finally:
                session.close()

            # Wait 10 seconds, and check again.
            await asyncio.sleep(10)


if __name__ == "__main__":
    import sys

    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    # Check if we don't have 'API KEY'.
    if not api_key:
        print("Error : Please Provide A API KEY, And Try Again")
        sys.exit(1)

    explainer = Run_Explainer(api_key)
    asyncio.run(explainer.run_explainer_forever())
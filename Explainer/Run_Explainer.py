import os
import time
import json
import asyncio
import logging
from Explainer.GPT_Explainer import gptExplainer
from Explainer.PresentationHandler import PresentationHandler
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

# Set The Log Level To Info ,Conect The Log To The App.
handler.setLevel(logging.INFO)
explainer_logger.setLevel(logging.INFO)
explainer_logger.addHandler(handler)


class Run_Explainer:
    """
    This Class Will Run The 'GPT_Explainer' Class For Ever In This Logic.
    Check The Uplpads Dirctiory, If There Any File Will Process Them.
    """

    def __init__(self, api_key):
        """
        Constrctor Will Init The api_key.
        """

        self.__api_key = api_key

    
    def check_if_procced(self, file_name):
        """
        This Method Will Receive A File With '.json' Suffix, And Will Check If 
        Proceed By Check If The File Exist In 'output' Directory.
        """

        # Create The Full Output File Path.
        output_path = os.path.join(OUTPUTS_DIR, file_name)

        # Return True If File Exist In The 'outputs' Directory, Otherwise False.
        return os.path.exists(output_path)

    
    def get_output_file_name(self, pptx_file):
        """
        This Method Will Receives A '.pptx' File Name And Will Retrun The Output File Name, By Replacing '.pptx' With '.json' Suffix.
        """

        if pptx_file.endswith(".pptx"):
            return pptx_file.replace(".pptx", ".json")

    
    def read_Presentation(self, presentation_name):
        """
        This Method Will Open The Presentation Read It, And Return The Presentation Slides.
        """

        # Create A 'PresentationHandler' Object, And Open The Presentation.
        handler = PresentationHandler(presentation_name)
        open_presentation = handler.openPresentation()

        # Read The Slide, And Return Them.
        slides = handler.read_presentation(open_presentation)
        return slides

    
    def get_full_path(self, dir, file_name):
        """
        This Method Will Receives A Directory And File Name And Will Return The Full File Path.
        """

        return os.path.join(dir, file_name)

    
    
    async def expalin_and_save(self, slides, output_path):
        """
        This Method Will Send All The Slides To Geimni To Get Explain About And Save The Output In 'outputs' Directory.
        """

        slides_explainer = gptExplainer(self.__api_key, output_path)
        await slides_explainer.handle_presentation(slides)

    
    async def run_explainer_forever(self):
        """
        At This Method Will Run Explainer For Ever.
        - Scan The Uplaods Directory Evrey 10 Seconds.
        - If Will Found A New File, Will Explain It With Geimni.
        - Save The Explaination In The Outputs Directory With '.json' Suffix.
        """

        explainer_logger.info("[Explainer] Started Running...")

        while True:

            for pptx_file in os.listdir(UPLOADS_DIR):

                # Check If The Is 'pptx' Presentation.
                if pptx_file.endswith(".pptx"):

                    # Creating The Path Of File In Uploads Directory.
                    presentation_path = self.get_full_path(UPLOADS_DIR, pptx_file)

                    # Creating The Output File Name, By Replacing '.pptx' Suffix With '.json'.
                    output_name = self.get_output_file_name(pptx_file)
                    json_path = self.get_full_path(OUTPUTS_DIR, output_name)

                    # If The Is Processed, Process It By Gemini Explainer.
                    if not self.check_if_procced(output_name):
                        # Read The Presentation Slides.
                        explainer_logger.info(f"[Explainer] Processing: {pptx_file}")
                        slides_explaintation = self.read_Presentation(presentation_path)

                        # Send The Presentation Slides To Geimni To Get Explaintion About.
                        await self.expalin_and_save(slides_explaintation, json_path)
                        explainer_logger.info(f"[Explainer] Done: {json_path}")

            # Wait 10 Seconds, And Check Again        
            await asyncio.sleep(10)



if __name__ == "__main__":
    import sys

    api_key = os.getenv("GEMINI_API_KEY")

    # Check If We Don't Have 'API KEY'.
    if not api_key:
        print("Error : Plaese Provide A API KEY, And Try Again")
        sys.exit(1)

    explainer = Run_Explainer(api_key)
    asyncio.run(explainer.run_explainer_forever())

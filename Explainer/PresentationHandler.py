import os
from pptx import Presentation
import re


class PresentationHandler:
    """
    At This Class Will Receives A '.pptx' Presentation, And Handles The Processing Of The Presentation. 
    Check If It Exist, Extract All The Text Inside From Each Slide, And Reutrun The Final File Name.
    """

    def __init__(self, pptx_path):
        """
        Constructor That Gets A '.pptx' Presentation Path, checks If Has A '.pptx' Extension, And Initillize It.
        """

        # Check If The Presentation Ends With '.pptx', And Throw Exiption.
        if not pptx_path.lower().endswith(".pptx"):
            raise ValueError("Error : Only \'.pptx\' Presentation Is Supported.")

        self.__pptx_path = pptx_path

    
    def reuturn_final_file_name(self):
        """
        This Method Will Receives An 'pptx' Presentation Path, And Will Return The Final File Name With JSON Extension.
        """

        file_name = os.path.basename(self.__pptx_path)
        file_name_without_extension = file_name.split('.')[0]

        final_file_name = file_name_without_extension + '.json'

        return final_file_name

    
    def check_pptx_Exist(self):
        """
        At This Method Will Receives A Path Of '.pptx' Presentation, And Will Check If It's Exist.
        Otherwise Will Print An Error Message And Return.
        """

        if not os.path.exists(self.__pptx_path):
            print(f'Error : Presentation {self.__pptx_path} Not Found, Plaese Check The Path And Try Again.')
            return

    
    def openPresentation(self):
        """
        At This Method Will Get A Path Of Presentation In .pptx Format
        And Open It And Return The Pointer To Start Of The File
        """

        # Check If Presentation Is Exists.
        self.check_pptx_Exist()

        # Open The Presentation.
        try:
            pptx_to_read = Presentation(self.__pptx_path)
            return pptx_to_read

        except Exception as ex:
            print(f'Error : Presentation Opening : {ex}')

    
    def read_presentation(self, presentation_slides):
        """
        This Method Will Read The Text From The Presentation Slide, Save Into Array And Return It.
        Will Ignore Slides Without Text, And Deal With Unnecessary Profits.
        """

        slides_text = []

        for slide in presentation_slides.slides:
            
            full_slide_text = ""

            for shape in slide.shapes:
                # Check If The shape Has An Text Shape Inside.
                if hasattr(shape, "text"):
                    # Get All The Text Of Single Slide At The Text Shape.
                    full_slide_text += shape.text.strip() + " "

            # Delte Unnecessary Profits And Add It To The Slides Text Array.    
            cleand_slide_text = re.sub(r'\s+', ' ', full_slide_text.strip())
            slides_text.append(cleand_slide_text)

        # Check If The Presentation Had An Text Inside.
        if len(slides_text) == 0:
            return None
        return slides_text

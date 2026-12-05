import os
from pptx import Presentation
import re


class PresentationHandler:
    """
    At this class will receives a '.pptx' presentation, and handles the processing of the presentation.
    Check if it exists, extract all the text inside from each slide, and return the final file name.
    """

    def __init__(self, pptx_path):
        """
        Constructor that gets a '.pptx' presentation path, checks if it has a '.pptx' extension, and initialize it.
        """

        # Check if the presentation ends with '.pptx', and throw exception.
        if not pptx_path.lower().endswith(".pptx"):
            raise ValueError("Error : Only '.pptx' Presentation Is Supported.")

        self.__pptx_path = pptx_path

    def reuturn_final_file_name(self):
        """
        This method will receives an 'pptx' presentation path, and will return the final file name with JSON extension.
        """

        file_name = os.path.basename(self.__pptx_path)
        file_name_without_extension = os.path.splitext(file_name)[0]

        final_file_name = file_name_without_extension + ".json"

        return final_file_name

    def check_pptx_Exist(self):
        """
        At this method will receives a path of '.pptx' presentation, and will check if it's exist.
        Otherwise, will raise FileNotFoundError with an error message.
        """

        if not os.path.exists(self.__pptx_path):
            raise FileNotFoundError(
                f"Error : Presentation {self.__pptx_path} Not Found, Please Check The Path And Try Again."
            )

    def openPresentation(self):
        """
        At this method will get a path of presentation in .pptx format
        and open it and return the Presentation object
        """

        # Check if presentation is exists.
        self.check_pptx_Exist()

        # Open the presentation.
        try:
            pptx_to_read = Presentation(self.__pptx_path)
            return pptx_to_read

        except Exception as ex:
            raise RuntimeError(
                f"Error: Couldn't open presentation: {self.__pptx_path}"
            ) from ex

    def extract_table_text(self, shape):
        """
        Extracts text from all cells in a table shape
        and returns it as a single space-separated string.
        """
        table_text = []

        for row in shape.table.rows:
            for cell in row.cells:
                table_text.append(cell.text.strip())

        return " ".join(table_text)


    def read_presentation(self, presentation_slides):
        """
        Extracts text from each slide, including tables, and returns a list
        while preserving slide positions and removing unnecessary whitespace        """

        slides_text = []

        for slide in presentation_slides.slides:

            full_slide_text = ""

            for shape in slide.shapes:
                # Check if the shape has an text shape inside.
                if shape.has_text_frame:
                    # Get all the text of single slide at the text shape.
                    full_slide_text += shape.text.strip() + " "

                if shape.has_table:
                    full_slide_text += self.extract_table_text(shape) + " "
                
            # Delete unnecessary whitespace and add it to the slides text array.
            cleand_slide_text = re.sub(r"\s+", " ", full_slide_text.strip())

            slides_text.append(cleand_slide_text)

        # Check if the presentation had an text inside.
        if not any(slides_text):
            return None
        return slides_text
from pptx import Presentation
import asyncio
import os
import argparse
from dotenv import load_dotenv
from GPT_Explainer import gptExplainer
from PresentationHandler import PresentationHandler


def read_env():
    """
    This Method Will Read The '.env' File Were The Api Key Stored, And Retuen It.
    """
    load_dotenv()
    API_KEY = os.getenv("GEMINI_API_KEY")
    return API_KEY


async def main():
    """
    Main Function.
    """

    # Create 'argparse' Project Set The Program Description, And Adding The Presentation Path Argument.
    parser = argparse.ArgumentParser(description="Gemini Explainer For PowerPoint Slides")
    parser.add_argument('presentation_path', help="The Input Presentation Path", type=str)
    args = parser.parse_args()

    # Get The Open Ai Api Key.
    OPENAO_API_KEY = read_env()

    pptx_path = args.presentation_path

    read_presentation = PresentationHandler(pptx_path)

    # Open The Presentation And Read It.
    pptx_for_read = read_presentation.openPresentation()
    slide_list = read_presentation.read_presentation(pptx_for_read)

    # Get The Output File Name.
    output_file = read_presentation.reuturn_final_file_name()

    # Create An 'gptExplainer' Object, And Explain The Presentation.
    slide_Explain = gptExplainer(OPENAO_API_KEY, output_file)
    await slide_Explain.handle_presentation(slide_list)


if __name__ == "__main__":
    asyncio.run(main())

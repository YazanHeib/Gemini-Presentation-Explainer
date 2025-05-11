import pytest
from pptx import Presentation
import os
import sys
import asyncio
import json
from main import main


def get_input_len(presentation_path):
    """
    This Method Will Receives A Presentation And Return How Many Slides Its Conatain.
    """

    opend_presentation = Presentation(presentation_path)
    return len(opend_presentation.slides)


def test_gpt_expainer():
    """
    This Method Will Test The 'GPT_Explainer' Class, By Creating Objext. 
    And Check The Object Output, By Check 1. If The Output File Created.
    2. Check The Row Numbers Of The Output File.
    """

    # Set The Output And Input Files Name.
    input_file = "C++_Templates.pptx"
    output_file = "C++_Templates.json"

    # Check If The Input File is Exist And Remove it.
    if os.path.exists(output_file):
        os.remove(output_file)

    # Send The OutPut To The Main Method And Run.
    sys.argv = ["main.py", input_file]
    asyncio.run(main())

    # 1. Check If The Program Is Run And Create The Input File.
    assert os.path.exists(output_file)

    # Load The Input File, And Check The Dictionry Length, Have To Be Equal To Sildes Length.
    with open(output_file, "r", encoding="utf-8") as json_file:
        # Load The Data From The Output.
        output_data = json.load(json_file)

        # Json File Will Write In Dictionry Format, Check If It's in Dictionry.
        assert isinstance(output_data, dict)

        # The Dictionry Length Have To Be Equal To The Slides Number.
        slides_num = get_input_len(input_file)

        assert len(output_data) == slides_num

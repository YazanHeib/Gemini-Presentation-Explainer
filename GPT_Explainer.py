from pptx import Presentation
import json
import asyncio
import google.generativeai as genai


class gptExplainer:
    """
    At This Class Will Receives A Presentation Slides, And Will Send Each To Gemini To Get Explanation. 
    And Save All The Responses In JSON File.
    """

    def __init__(self, api_key, file_name):
        """
        Constructor That Gets A Gemini Api Key, And Initillize It, And Initillize A Semphore To Allow 3 Request We Can Send in 1 Minute.
        Also Will Initillize Empty Dictiornty To Save The Output, To Write In 'JSON' Format, And List To Save The Gemini Comments.
        """
        self.__api_key = api_key
        self.__file_name = file_name
        self.__semaphore = asyncio.Semaphore(3)
        self.__outpur_dict = {}
        self.__presentation_explanation = []

    
    def write_output_to_json(self, file_name, output):
        """
        This Method Will Receives File Name, And The The Slide Explanation In 'JSON' Format.
        First Will Will Open The File, And Write It To The Output File In Json Format, And Close The File.
        """

        try:
            with open(file_name, "w") as output_json_file:

                # Write The Output With 'dump()' Method, 'dump()' Will Will Conversions The Dictiory To Json String.
                json.dump(output, output_json_file, indent=5)

        except:
            raise FileExistsError("Error : Can't Exists The File, Please Try Again.")

    
    def get_chat_propmt(self, slide_text):
        """
        This Method Will Receives A Text That Extract From Slide In The Presentation.
        Will Return A Prompt That We Can Send To Gemini To Explain The Text. 
        """

        prompt = f'This text is from presentation slide:\n {slide_text}\nPlease explain it in English, clearly and simply.'
        return prompt

    
    def call_gemini_get_response(self, slide_text, gpt_model):
        """
        This Method Will Send A Slide To Gemini To Get An Explanation About.
        """

        # Create A Gemini Object With Model 'gemini-2.0-flash'.
        model = genai.GenerativeModel("gemini-2.0-flash")
        return model.generate_content(slide_text).text

    
    async def get_pgt_slide_explain(self, slide_text, slide_index, gpt_model, time_out):
        """
        This Method Will Receives A Slide Text And His Index, And The Limit 
        Time GeminiT Requests Will Be Send Simultaneously, And Return The Explanation Of This Slide.
        """

        # Limit The Gemini Requests Will Be Send Simultaneously To 3.
        async with self.__semaphore:

            try:
                # Limit The Time Of 3 Gemini Requests Will Be Send Simultaneously To One Minute.

                # Set Up The The Api Key.
                genai.configure(api_key=self.__api_key)
                loop = asyncio.get_event_loop()
                
                # Geting The Prompt Of The Slide To Send It To Chat GPt.
                prompt = self.get_chat_propmt(slide_text)
                

                # Run The Gemini Request. 
                response = await asyncio.wait_for(
                    loop.run_in_executor(None, lambda: self.call_gemini_get_response(prompt, gpt_model)),
                    timeout=time_out
                )

                return response

            # Exception Un Case Of Failure, Ands Reurn An Error Message.      
            except Exception as ex:
                #print(f"[DEBUG] Slide {slide_index + 1} failed:", ex)
                return f'Error : Slide {slide_index + 1} Can\'t Be Procced'

    
    def get_all_slide_respones(self, presentation_slides):
        """
        This Method Will Get The Presentation Slides In A List, And Also Will Get The Gemini Model Will Use.
        And Will Generates An Explanation For Each Slide, And Save Into 'presentation_explanation' List.
        """

        # For Each Slide Text In The Presentation.
        for i, slide in enumerate(presentation_slides):
            # Send Each Slide To 'get_gpt_slide_explain' To Fet Explaintion About, And Save The Explaintion To list.
            task = self.get_pgt_slide_explain(slide, i, "gemini-2.0-flash", 60)
            self.__presentation_explanation.append(task)

    
    async def handle_presentation(self, presentation_slides):
        """
        At This Method Will Send All The Presentation Slides To Get Explanation About, And Waits For All Gemini Responses. 
        In The End Will Write The Gemini Explanation To 'JSON' File.
        """

        # Send All The Presentation Slides To Get Explanation For Each Slide.
        self.get_all_slide_respones(presentation_slides)

        # Run All The Concurrent Aynchronous Tasks, And Return The Results.
        final_result = await asyncio.gather(*self.__presentation_explanation)

        for i, explanation in enumerate(final_result):
            # Save The Slide Explanation In The Dictniory.
            self.__outpur_dict[f'Slide Number: {i + 1}'] = {"Gemini Explanation: ": explanation}

            # Write The Final Output To Json File.
        self.write_output_to_json(self.__file_name, self.__outpur_dict)

import json
import asyncio
from google import genai
from google.genai import types


class gptExplainer:
    """
    At this class will receives a presentation slides, and will send each to Gemini to get explanation.
    And save all the responses in JSON file.
    """

    def __init__(self, api_key, file_name):
        """
        Initializes the Gemini API key, output file path, and semaphore
        to limit concurrent requests to three.
        Also initializes a dictionary for the JSON output and a list
        for storing slide explanation tasks.
        """
        self.__api_key = api_key
        self.__file_name = file_name
        self.__semaphore = asyncio.Semaphore(3)
        self.__request_lock = asyncio.Lock()
        self._last_request_time = 0.0
        self.__output_dict = {}
        self.__presentation_explanation = []

    def write_output_to_json(self, file_name, output):
        """
        This method will receives file name, and the slide explanation in 'JSON' format.
        First will open the file, and write it to the output file in Json format, and close the file.
        """

        try:
            with open(file_name, "w") as output_json_file:

                # Write the output with 'dump()' method, 'dump()' will will conversions the dictionary to Json string.
                json.dump(output, output_json_file, indent=5)

        except Exception as ex:
            raise RuntimeError(
                f"Error: Couldn't write the output to {file_name}"
            ) from ex

    def get_chat_propmt(self, slide_text):
        """
        This method will receives a text that extract from slide in the presentation.
        Will return a prompt that we can send to Gemini to explain the text.
        """

        prompt = f"This text is from presentation slide:\n {slide_text}\nPlease explain it in English, clearly and simply."
        return prompt

    def check_response_text(self, response):
        """
        Check if the geimni response is not empty or None.
        """
        if not response.text or not response.text.strip():
            raise RuntimeError("Gemini returned an empty response.")

    async def call_gemini_get_response(self, slide_text, gpt_model, time_out):
        """
        This method will send a slide to Gemini to get an explanation about.
        """

        # Create a Gemini object with model gpt_model.
        async with genai.Client(api_key=self.__api_key).aio as client:
            response = await client.models.generate_content(
                model=gpt_model,
                contents=slide_text,
                config=types.GenerateContentConfig(
                    http_options=types.HttpOptions(timeout=int(time_out * 1000))
                ),
            )

        self.check_response_text(response)
        return response.text

    async def get_pgt_slide_explain(self, slide_text, slide_index, gpt_model, time_out):
        """
        This method will receives a slide text and his index, and the limit
        time GeminiT requests will be sent simultaneously, and return the explanation of this slide.
        """

        if not slide_text.strip():
            return None

        # Limit the Gemini requests will be sent simultaneously to 3.
        async with self.__semaphore:

            try:
                await self.wait_for_request_slot()

                # Getting the prompt of the slide to send it to Gemini.
                prompt = self.get_chat_propmt(slide_text)

                # Run the Gemini request.
                response = await asyncio.wait_for(
                    self.call_gemini_get_response(prompt, gpt_model, time_out),
                    timeout=time_out,
                )
                return response

            # Exception un case of failure, ands raise an exception with an error message.
            except Exception as ex:
                # print(f"[DEBUG] Slide {slide_index + 1} failed:", ex)
                raise RuntimeError(
                    f"Error: Slide {slide_index + 1} couldn't be processed. Reason: {str(ex)}"
                ) from ex

    async def wait_for_request_slot(self):
        """
        Ensure a 5-second interval between Gemini requests.
        """

        async with self.__request_lock:
            loop = asyncio.get_running_loop()

            # Calculate the elapsed time since the last request.
            elapsed_time = loop.time() - self._last_request_time

            # Wait until 5 seconds have passed.
            await asyncio.sleep(max(0, 5 - elapsed_time))

            self._last_request_time = loop.time()

    def get_all_slide_respones(self, presentation_slides):
        """
        This method will get the presentation slides in a list, and also will get the Gemini model will use.
        And will generates an explanation for each slide, and save into 'presentation_explanation' list.
        """

        # Clear the list before adding new tasks
        self.__presentation_explanation = []

        # For each slide text in the presentation.
        for i, slide in enumerate(presentation_slides):
            # Send each slide to 'get_gpt_slide_explain' to fet explanation about, and save the explanation to list.
            task = self.get_pgt_slide_explain(slide, i, "gemini-3.1-flash-lite", 120)
            self.__presentation_explanation.append(task)

    async def handle_presentation(self, presentation_slides):
        """
        At this method will send all the presentation slides to get explanation about, and waits for all Gemini responses.
        In the end will write the Gemini explanation to 'JSON' file.
        """

        # Clear the output dictionary before processing new slides
        self.__output_dict = {}

        # Send all the presentation slides to get explanation for each slide.
        self.get_all_slide_respones(presentation_slides)

        # Run all the concurrent asynchronous tasks, and return the results.
        async with asyncio.TaskGroup() as task_group:
            tasks = [
                task_group.create_task(coro) for coro in self.__presentation_explanation
            ]

        final_result = [task.result() for task in tasks]

        for i, explanation in enumerate(final_result):
            # Save the slide explanation in the dictionary.
            self.__output_dict[f"Slide Number: {i + 1}"] = {
                "Gemini Explanation: ": explanation
            }

            # Write the final output to Json file.
        self.write_output_to_json(self.__file_name, self.__output_dict)
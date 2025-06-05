To Run This Project We Have To Do This Steps:

1. Run And Initillaze The Data Base:
 - Activate the Python virtual environment in the current folder : .\.venv\Scripts\Activate.ps1
 - Initillaze The Data Base : python -m DataBase.init_db   


2. After We Have To Run The Web Api, In A New Terimnal Window.
 - Activate the Python virtual environment in the current folder : .\.venv\Scripts\Activate.ps1
 - Run The Web API app By :  python -m Web_API.app

3. After We Run The Web Api And Initillaze The Data Base, We Have To Run The Explainer.
 - Activate the Python virtual environment in the current folder : .\.venv\Scripts\Activate.ps1
 - Run The Explainer : python -m  Explainer.Run_Explainer

4. Run The Test.
 - Activate the Python virtual environment in the current folder : .\.venv\Scripts\Activate.ps1
 - Run The Test Command : $env:PYTHONPATH="$PWD"
 - Run Pytest : pytest
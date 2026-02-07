# There is a virtual env in this projcet to activate it type in the terminal
    python -m venv venv

# If on mac/linux use: 
      source venv/bin/activate

# If on windows use: 
      venv\Scripts\activate 

# To deactivate the env(do this when done with the project) just type: 
      deactivate

# To install all the needed packages type
      pip install -r requirements.txt

# If you installed any packages while in this env run this to update requirements.txt
      pip freeze > requirements.txt

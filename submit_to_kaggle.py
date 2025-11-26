"""Submit solution to Kaggle competition."""
import os
from kaggle.api.kaggle_api_extended import KaggleApi

# Initialize API
api = KaggleApi()
api.authenticate()

# Submit
competition = 'santa-2025'
file_path = 'Santa_2025_Christmas_Tree_Packing_Olivier.csv'
message = 'Score 215.76 - Rotation search optimization'

print(f"Submitting {file_path} to {competition}...")
result = api.competition_submit(file_path, message, competition)
print(f"Submission successful!")
print(f"Result: {result}")

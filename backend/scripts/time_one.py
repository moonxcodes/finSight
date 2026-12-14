"""Ask one question and time the answer.

Usage: python -m scripts.time_one
       python -m scripts.time_one "Your own question here"
"""
import sys
import time

from app.config import LLM_MODEL
from app.rag import answer_question

question = sys.argv[1] if len(sys.argv) > 1 else \
    "What was Infosys's consolidated profit for the year in FY25?"

start = time.time()
result = answer_question(question, ["infosys_fy25"])
seconds = round(time.time() - start, 1)

print(f"Model:     {LLM_MODEL}")
print(f"Question:  {question}")
print(f"Answer:    {result['answer']}")
print(f"Cited:     {[c['page'] for c in result['citations']]}")
print(f"Time:      {seconds} seconds")
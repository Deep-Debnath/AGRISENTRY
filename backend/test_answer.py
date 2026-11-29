
from dotenv import load_dotenv
from rag.answer_generator import answer_question

load_dotenv()

question = "Why are my tomato leaves developing brown spots?"

print("\nFarmer's question:", question)
print("\nAGRISENTRY'S ANSWER:\n")

answer = answer_question(question)

print(answer)


from backend.services.llm_service import generate_llm_response


prompt = """
You are CodebaseMind, an AI repository assistant.

Explain what this Python statement does:

df.isnull().sum()
"""

try:
    answer = generate_llm_response(prompt)

    print("\nGroq API connection successful!")
    print("\nGenerated Answer:")
    print(answer)

except Exception as error:
    print("\nGroq API test failed:")
    print(error)

from tools.classifier import classify_article


title = "OpenAI introduces a new reasoning model"

description = """
OpenAI announced improvements in its reasoning
and problem-solving capabilities.
"""

content = """
The new model introduces improved reasoning,
mathematical problem solving and coding capabilities.
It is designed to help developers build advanced AI applications.
"""


category = classify_article(
    title,
    description,
    content
)


print("\n========== CLASSIFICATION RESULT ==========")

print("Article:", title)

print("Predicted category:", category)
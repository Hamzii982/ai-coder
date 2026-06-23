from setuptools import setup, find_packages

setup(
    name="ai-engineer",
    version="0.1.3",
    py_modules=["main"],
    packages=find_packages(include=["src", "src.*"]),
    install_requires=[
        "typer",
        "langchain-openai",
        "langchain",
        "langchain-anthropic",
        "langchain-google-genai",
        "langgraph",
        "rich",
        "python-dotenv",
    ],
    entry_points={
        "console_scripts": [
            "engineer=main:app",
        ],
    },
)
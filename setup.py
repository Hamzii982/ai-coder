from setuptools import setup

setup(
    name="ai-engineer",
    version="0.1.0",
    py_modules=["main"],
    install_requires=[
        "typer",
        "langchain-openai",
        "langchain",
    ],
    entry_points={
        "console_scripts": [
            "engineer=main:app",
        ],
    },
)
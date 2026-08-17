from src.tools.bash import execute_bash
from src.tools.read_file import read_file
from src.tools.list_files import list_files
from src.tools.search import grep_search
from src.tools.edit_file import edit_file
from src.tools.create_file import create_file
from src.tools.create_directory import create_directory
from src.tools.find_files import find_files
from src.tools.read_multiple_files import read_multiple_files
from src.tools.todo_write import todo_write
from src.tools.web_search import web_search
from src.tools.web_fetch import web_fetch
from src.subagents.explorer.task import task

# This is the function you'll import in your Agent/Node definition
tool_list = [
    execute_bash,
    read_file,
    list_files,
    grep_search,
    edit_file,
    create_file,
    create_directory,
    find_files,
    read_multiple_files,
    todo_write, 
    web_search, 
    web_fetch,
    task,
]
from src.tools.bash import execute_bash
from src.tools.read_file import read_file
from src.tools.list_files import list_files
from src.tools.search import grep_search
from src.tools.replace_str import replace_str
# from src.tools.modify_file_block import modify_file_block
from src.tools.edit_file_lines import edit_file_lines
from src.tools.create_file import create_file
from src.tools.create_directory import create_directory
from src.tools.find_files import find_files
from src.tools.read_multiple_files import read_multiple_files
from src.tools.search_codebase import search_codebase

# This is the function you'll import in your Agent/Node definition
tool_list = [execute_bash, read_file, list_files, grep_search, replace_str, edit_file_lines, create_file, create_directory, find_files, read_multiple_files, search_codebase]  # , modify_file_block]
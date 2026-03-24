from src.tools.bash import execute_bash
from src.tools.read_file import read_file
from src.tools.list_files import list_files
from src.tools.search import grep_search
from src.tools.replace_str import replace_str

# This is the function you'll import in your Agent/Node definition
tool_list = [execute_bash, read_file, list_files, grep_search, replace_str]
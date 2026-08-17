from src.tools.read_file import read_file
from src.tools.list_files import list_files
from src.tools.search import grep_search
from src.tools.find_files import find_files
from src.tools.read_multiple_files import read_multiple_files
from src.tools.web_search import web_search
from src.tools.web_fetch import web_fetch

# Tools available to the general-purpose explorer subagent. Deliberately
# excludes execute_bash, edit_file, create_file, create_directory, and
# todo_write -- a subagent dispatched to explore/research should not be
# able to modify the filesystem, run commands, or touch the parent's
# task list. It reports findings back as text; the parent agent decides
# what to do with them.
explorer_tool_list = [
    read_file,
    list_files,
    grep_search,
    find_files,
    read_multiple_files,
    web_search,
    web_fetch,
]
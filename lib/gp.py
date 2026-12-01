import shutil
from pathlib import Path

def usage():
    print("usage: grm <command> [args]\n \
    list        List maintained packages\n \
    in|install  Install the latest release of owner/repo\n \
    up|update   Check for packages latest versions then update interactively\n \
                you could specify one Package to update instead. up owner/repo\n\n \
    rm          Remove a package. rm owner/repo\n\n \
    environment(optional):\n \
    GRM_PROGRAMS_DIR    where packages live\n \
    GRM_BIN_DIRwhere    symlinks are made\n \
    GITHUB_TOKEN        lifts the 60 requests/hour API limit")

def formatChecker(repo):
    if '.' in repo or repo.startswith('/') or repo.endswith('/') or repo.count('/') != 1:
        print("Make Sure it Matche the owner/project format!")
        return None,None
    return repo.split('/', 1)

def confirmation(msg):
    while True:
        reply = input(f"{msg} - [y/n]: ")
        reply = reply.strip().lower()
        if reply == 'y':
            return True
        if reply == 'n':
            return False

def buildwall(wallwidith):
    if wallwidith > 1 or wallwidith < 0:
        return None
    twindowsize = shutil.get_terminal_size()
    width = twindowsize.columns
    wall = width * wallwidith
    for i in range(int(wall)):
        print("~", end="")
    print()

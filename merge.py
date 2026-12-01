#!/usr/bin/env python3.15
import sys
from service import (listpkgs,upall,upone,pkgdownload,pkgremove)
from lib.gp import usage,formatChecker

def main():
    argsize = len(sys.argv)
    if argsize == 1:
        print("Missing command\ntry grm --help for more information")
        sys.exit()

    flag = sys.argv[1].lower()
    match flag:
        case "list": listpkgs()

        case "in" | "install":
            if argsize < 3:
                print("specify a url")
                sys.exit(1)
            owner , project = formatChecker(sys.argv[2])
            if not owner:
                sys.exit(1)
            if pkgdownload(owner,project):
                sys.exit()
            sys.exit(1)

        case "up" | "update":
            if argsize >= 3:
                owner , project = formatChecker(sys.argv[2])
                if not owner:
                    sys.exit(1)
                if upone(owner,project):
                    sys.exit()
                sys.exit(1)

            if upall():
                sys.exit()
            sys.exit(1)

        case "rm":
            if argsize < 3:
                print("specify a url")
                sys.exit(1)
            owner , project = formatChecker(sys.argv[2])
            if not owner:
                sys.exit(1)
            if pkgremove(owner,pkgname):
                sys.exit()
            sys.exit(1)

        case ""|"help"|"-h"|"--help":
            usage()
            sys.exit()

        case _:
            print("unkown flag\ntry grm --help for more information")
            sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        raise SystemExit("\nGRM interrupted.")

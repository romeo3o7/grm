from pathlib import Path
from lib.metadata import rmd
from lib.ppath import (rtpkgs,getPpath,sansupkg)
from lib.remote import createGHsession
from lib.install import installpkg
from lib.candidate import selcand
from lib.gp import buildwall
from lib.models import Package,InstallStatus
from lib.transaction import deldir

def pkgup(session,programsdir,pkgdir):
    pkg = Package()
    mdfile = pkgdir / "metafile.grm"
    try:
        if not rmd(mdfile,pkg) or not sansupkg(pkg,programsdir,pkgdir):
            print(f"Path: {pkgdir}")
            return InstallStatus.FAIL
        return installpkg(session,pkg,programsdir,pkgdir)
    except Exception as err:
        print(err)
        return InstallStatus.FAIL

def upall():
    tgPaths , programsdir = rtpkgs()
    if programsdir is None or not tgPaths :
        print("No Programs Found")
        return False
    print("Updating and loading repositories:")
    updated = failed = utd = skip = 0
    with createGHsession() as session:
        for pkgdir in tgPaths:
            status = pkgup(session,programsdir,pkgdir)
            match status:
                case InstallStatus.IN:
                    updated += 1
                case InstallStatus.FAIL:
                    failed += 1
                case InstallStatus.UTD:
                    utd += 1
                case InstallStatus.SKIP:
                    skip += 1
    if updated > 0:
        print(f"{updated} Program/s were updated")
    if utd > 0:
        print(f"{utd}/{len(tgPaths)} Programs are up to date")
    if skip > 0 :
        print(f"{skip} Program/s were skipped by the user")
    if failed > 0:
        print(f"{failed} Program/s Failed")
        return False
    return True

def upone(owner,pkgname):
    programsdir = getPpath()
    if programsdir is None:
        return False
    pkgdir = programsdir / f"{owner}_{pkgname}"
    if not pkgdir.is_dir():
        print("Package Not Found\nUse list to see installed Packages")
        return False
    print(f"Updating {pkgname}..")
    with createGHsession() as session:
        status = pkgup(session,programsdir,pkgdir)

    match status:
        case InstallStatus.IN:
            print("updated")
        case InstallStatus.FAIL:
            print("Failed to update")
            return False
        case InstallStatus.UTD:
            print("Up to date")
        case InstallStatus.SKIP:
            print("skipped")

    return True

def listpkgs():
    tgPaths , programsdir = rtpkgs()
    print(f"Packages -> {len(tgPaths)}")
    print("Home path ->" , f"{programsdir}" if programsdir else "Not Found")
    wallwidth = 0.60
    buildwall(wallwidth)
    for pkgdir in tgPaths:
        pkg = Package()
        mdfile = pkgdir / "metafile.grm"
        try:
            if not rmd(mdfile,pkg) or not sansupkg(pkg,programsdir,pkgdir):
                print(f"Path = {pkgdir}, ", end="")
                print("STATUS = BAD")
                continue

            print(f"Package = {pkg.owner}/{pkg.name}; ", end="")
            print("STATUS = GOOD; ",end="" )
            print(f"Version = {pkg.version}")

        except Exception as err:
            print(f"rmd: {err}")

        finally: buildwall(wallwidth)

def pkgremove(owner,pkgname):
    programsdir = getPpath()
    if programsdir is None:
        return False
    pkgdir = programsdir / f"{owner}_{pkgname}"
    if not pkgdir.is_dir():
        print("Package Not Found\nUse list to see installed Packages")
        return False
    if deldir(pkgdir):
        print(f"Deleted {pkgdir}")
        return True
    return False


def pkgdownload(owner,pkgname):
    programsdir = getPpath()
    if programsdir is None:
        return False
    pkgdir = programsdir / f"{owner}_{pkgname}"
    if pkgdir.is_dir():
        print("Package already Exists")
        return False
    pkg = Package()
    pkg.name = pkgname
    pkg.owner = owner
    with createGHsession() as session:
         status = installpkg(session,pkg,programsdir,pkgdir)

    match status:
        case InstallStatus.IN:
            print(f"{pkg.name} is installed")
        case InstallStatus.FAIL:
            print(f"{pkg.name} Failed to install")
            return False
        case InstallStatus.SKIP:
            print("skipped")

    return True

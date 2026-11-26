from pathlib import Path
from lib.extract import extract
from lib.candidate import selcand
from lib.gp import confirmation
from lib.models import (Package,InstallStatus)
from lib.remote import remfileinstall,getrepo
from lib.metadata import wmd
from lib.ppath import (cachepath,sansupkg,malfile,extractaleFiles)
from lib.transaction import (deldir,stagenew,stageold,restorepkg)

def installpkg(session, pkg: Package,programsdir, packagedir):
    url = f"https://api.github.com/repos/{pkg.owner}/{pkg.name}/releases/latest"
    status , resJson, modified = getrepo(session,url,pkg.modified)
    if status == 1:
        return InstallStatus.FAIL
    elif status == 2:
        return InstallStatus.UTD

    if resJson is None:
        print(f"Response json missing for {url}")
        return InstallStatus.FAIL

    remoteVersion = resJson.get("tag_name")
    if not remoteVersion:
        print(f"Latest Version missing for {url}")
        return InstallStatus.FAIL
    if pkg.version != "" and remoteVersion == pkg.version:
        if not modified:
            return InstallStatus.UTD
        pkg.modified = modified
        mdpath = packagedir / "metafile.grm"
        wmd(mdpath,pkg)
        return InstallStatus.UTD

    print(f"{pkg.name}: Latest version Found: {remoteVersion}")

    if not confirmation("Do you wish to procced with the installation?"):
        return InstallStatus.SKIP

    candidate = selcand(resJson,pkg)
    if candidate is None:
        print(f"Couldn't find candidates for {url}")
        return InstallStatus.FAIL

    candname = candidate["name"]
    if malfile(candname):
        print(f"Bad file name: {candname}\nRejecting remote installation")
        return InstallStatus.FAIL
    candsize = candidate["size"]
    candtype = candidate["content_type"]
    candurl = candidate["browser_download_url"]

    print("Installing... ")
    print(f"size = {candsize // 1048576} MB")

    # cache path to install the remote file
    cpath = cachepath(programsdir)
    tfilepath = cpath / candname
    if not remfileinstall(session,candurl,tfilepath):
        return InstallStatus.FAIL
    filesize = tfilepath.stat().st_size
    if filesize != candsize:
        print(f"data lost. installed file size = {filesize}\nsize specifed by github = {candsize}. rejecting it")
        tfilepath.unlink()
        return InstallStatus.FAIL

    # transaction .stage dir to move the installed file to
    stagedir = stagenew(packagedir, tfilepath, candname)
    if not stagedir:
        tfilepath.unlink()
        return InstallStatus.FAIL

    pkg.assetName = candname
    pkg.version = remoteVersion
    pkg.modified = modified

    oldpkgdir = None

    try:
        stagedfilepath = stagedir / candname
        if stagedfilepath.name.lower().endswith(extractaleFiles()):
            if extract(stagedfilepath,stagedir,candtype):
                stagedfilepath.unlink()

        print("Performing transaction & Writing to md file...")
        mdpath = stagedir / "metafile.grm"
        wmd(mdpath, pkg)

        # if old pkg exist rename it to .bak, insuring packagedir doesn't exist
        oldpkgdir = stageold(packagedir)

        # the big move
        stagedir.rename(packagedir)

    except KeyboardInterrupt:
        if stagedir.exists():
            restorepkg(oldpkgdir, packagedir)
        raise
    except OSError as exc:
        print(f"Installation failed: {exc}")
        restorepkg(oldpkgdir, packagedir)
        return InstallStatus.FAIL
    finally:
        deldir(stagedir)

    if oldpkgdir is not None:
        deldir(oldpkgdir)

    print("DONE")
    return InstallStatus.IN

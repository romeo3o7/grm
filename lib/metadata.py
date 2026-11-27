from lib.models import Package

def wmd(fpath,pkg : Package):
    # make sure pkg fields are updated
    stagefile = fpath.with_suffix(fpath.suffix + ".stage")
    try:
        with open(stagefile,"w",encoding="utf-8") as file:
            file.write(f"Package:{pkg.name}\n")
            file.write(f"Owner:{pkg.owner}\n")
            file.write(f"Version:{pkg.version}\n")
            file.write(f"AssetName:{pkg.assetName}\n")
            file.write(f"Modified:{pkg.modified}\n")
        stagefile.replace(fpath)
    except OSError as err:
        print(f"failed to write to {fpath}: {err}")
        if stagefile.is_file():
            stagefile.remove()
        raise

def rmd(fpath, p : Package):
    seen = set()
    with open(fpath, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if ":" not in line:
                continue
            key, value = line.split(':', 1)
            key = key.strip()
            value = value.strip()
            match key:
                case "Owner":
                    if key in seen:
                        print("Dup key")
                        print(f"Problematic file {fpath}")
                        return False
                    else:
                        p.owner = value
                        seen.add(key)

                case "Package":
                    if key in seen:
                        print("Dup key")
                        print(f"Problematic file {fpath}")
                        return False
                    else:
                        p.name = value
                        seen.add(key)

                case "Version":
                    if key in seen:
                        print("Dup key")
                        print(f"Problematic file {fpath}")
                        return False
                    else:
                        p.version = value
                        seen.add(key)

                case "AssetName":
                    if key in seen:
                        print("Dup key")
                        print(f"Problematic file {fpath}")
                        return False
                    else:
                        p.assetName = value
                        seen.add(key)

                case "Modified":
                    if key in seen:
                        print("Dup key")
                        print(f"Problematic file {fpath}")
                        return False
                    else:
                        p.modified = value
                        seen.add(key)

                case _:
                    print("Unknow key")
                    print(f"Problematic file {fpath}")
                    return False

    if not p.owner or not p.version or not p.name:
        print("Important Fields are Missing")
        print(f"Problematic file {fpath}")
        return False

    return True

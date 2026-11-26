from lib.gp import confirmation

# True delete False keep
def extract(filepath, dst , candtype):
    print("Attempting file extraction...")
    import tarfile
    import zipfile
    from zipfile import BadZipFile
    if not filepath.is_file():
        print("Existing, Not a file!")
        return False
    try:
        if tarfile.is_tarfile(filepath):
            with tarfile.open(filepath, "r:*") as archive:
                archive.extractall(dst, filter="data")
            return True

        elif zipfile.is_zipfile(filepath):
            with zipfile.ZipFile(filepath) as archive:
                archive.extractall(dst)
            return True
        print(f"Unkown Type:{candtype}\n")
        return not confirmation("Keep?")
    except (EOFError, tarfile.TarError, BadZipFile) as err:
        print(f"Extraction failed: {err}")
        raise

import os
from pathlib import Path

def remfileinstall(session,url,dst):
    import requests
    try:
        with session.get(url, stream=True,timeout=10) as req:
            req.raise_for_status()
            downloaded = 0
            with open(dst,"wb") as f:
                for chunk in req.iter_content(chunk_size=512000):
                    f.write(chunk)
                    downloaded += len(chunk)
                    print(f"\rtotal downloaded size = {downloaded // 1048576} MB", end="", flush=True)
            print()
    except BaseException as err:
        print(f"\ninstallation failed: {err}")
        dst.unlink(missing_ok=True)
        raise
    return dst

# 1 = failure, 0 continue wih install flow, 2 no need/up to date
def getrepo(session,url,lastModified):
    import requests
    ghtoken = os.getenv("GITHUB_TOKEN", "").strip()
    headers = {
        "Accept": "application/vnd.github+json",
        **({"Authorization": f"Bearer {ghtoken}"} if ghtoken else {}),
        **({"If-Modified-Since": lastModified } if lastModified else {}),
    }
    try:
        res = session.get(url,headers=headers,timeout=5)
        # print(res.status_code)
        if res.status_code == 304:
            return 2 , None , None
        res.raise_for_status()
        remoteModified = res.headers.get("Last-Modified","")
        return 0, res.json(), remoteModified
    except requests.exceptions.ConnectionError as e:
        print(f"Could not connect to GitHub: {e}")
    except requests.exceptions.Timeout as e:
        print(f"GitHub request timed out: {e}")
    except requests.exceptions.RequestException as e:
        print(f"The request failed: {e}")
    return 1 , None , ""

def createGHsession():
    import requests
    headers = {
        "User-Agent": "grm/1.0",
    }
    session = requests.Session()
    session.headers.update(headers)
    return session

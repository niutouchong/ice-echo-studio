#!/usr/bin/env python3
"""Ice Echo 1.0.0 — retrieve the 14 public ZIPs and reproduce the original ZIP.

Usage: python3 get_ice_echo.py [--local] [--directory PATH]
Requires Python 3.9+ and about 3.1 GB free space, plus space for extraction.
No packages, account, key, or shell commands are required. Only the named files
are created. An existing complete file is verified before reuse.
Use --local for parts downloaded by hand. All requests are anonymous HTTPS.
"""
from __future__ import annotations
import argparse
import hashlib
from pathlib import Path
import shutil
import struct
import sys
import time
from urllib.parse import urlparse
from urllib.request import build_opener, Request, HTTPRedirectHandler
from zipfile import ZipFile

BASE = "https://github.com/niutouchong/ice-echo-studio/releases/download/v1.0.0/"
OUTPUT = "IceEcho-v1.zip"
SIZE = 1490109324
SHA256 = "93360aafd9ddaee08f037b73faca698453ed52917906dc22d999cd291865f235"
# filename, full size, SHA-256, entry count
PARTS = [
    ('IceEcho-Project.zip', 36189047, '58c9e1fbbc9bdc095ae77d528f9007a466b0fd17c674f402775ac3f7fe9a9d47', 30),
    ('IceEcho-S01-0001-0013.zip', 108083440, '404558d7e16e0d3cec55c7c5762322a93f9326b2fa7010125d162e7ca4ec6721', 13),
    ('IceEcho-S01-0014-0026.zip', 108978544, 'cdcb2946b4c98791fa8f50451a392eaa8239559bd3982aa26334cefcbd196b67', 13),
    ('IceEcho-S01-0027-0039.zip', 110185341, 'fe367bd0f6e1cd1480ef686fedd0fc90925a0bb66eff0a54b74df361a877074b', 13),
    ('IceEcho-S01-0040-0052.zip', 110948092, '5c6259baf39548fc8db66d80a77dc893a5d9ad36578782d39e8c1a7aa00df500', 13),
    ('IceEcho-S02-0053-0065.zip', 118055157, '22dcfa32b0d505d33d33b41ffe3a00f16c889b44f951f88634efb59a33b97c1c', 13),
    ('IceEcho-S02-0066-0078.zip', 113508784, '242b094160d9d01f0a0af85f986b221498b571198d1a89a96df6c3081f56ac6e', 13),
    ('IceEcho-S02-0079-0091.zip', 115614776, '7ecdc667b407a002c6f74b141fd3d1736cc9a4dac3f4e5dae31f871bbb4ecc09', 13),
    ('IceEcho-S02-0092-0104.zip', 120281166, '764374f400142061e220807f4412f4a45cbc9e313cefcbbdc1a767ee796b7222', 13),
    ('IceEcho-S03-0105-0117.zip', 115682322, 'db345a5b4987e986f2c4a01db0fc86f3d8b95e41b9e78b38cedaaaeb7cc75976', 13),
    ('IceEcho-S03-0118-0130.zip', 115320221, 'f0137c44fa7f72fc7d937a4a5f7aac6ae0e1812094eb1f61832eb293d55a1fa5', 13),
    ('IceEcho-S03-0131-0143.zip', 116064256, '1a26dcac8aab8608d499a87793d0999ee4b77e97b207c070b431d1cbaacfdfb4', 13),
    ('IceEcho-S03-0144-0156.zip', 117181443, '1f9e43231bd30a98cffdc7dfe7aa44002cc7f35e4b4786edb56ab99fad052344', 13),
    ('IceEcho-Review.zip', 84017021, 'e471cfeda4d4812e000433a677dcdeca2f93bef8b0c597310b59793aff6dcbe2', 57),
]

class ReleaseRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlparse(newurl)
        if (target.scheme != "https" or target.hostname not in {
                "github.com", "release-assets.githubusercontent.com",
                "objects.githubusercontent.com", "github-releases.githubusercontent.com"
        } or target.username or target.port not in (None, 443)):
            raise ValueError("Unexpected download host. Try manual downloads and --local.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def need(condition, message):
    if not condition:
        raise ValueError(message)

def valid(path, size, checksum):
    if path.is_symlink():
        raise ValueError("Please use a regular file: " + path.name)
    if not path.exists():
        return False
    need(path.is_file() and path.stat().st_size == size and digest(path) == checksum,
         "Check failed. Move the affected file aside and retry: " + path.name)
    return True

def get_part(folder, part, local):
    name, size, checksum, _ = part
    path = folder / name
    if valid(path, size, checksum):
        print("OK", name, flush=True)
        return
    need(not local, "Missing local part: " + name)
    partial = folder / (name + ".part")
    need(not partial.is_symlink() and (not partial.exists() or partial.is_file()),
         "Choose a new folder for partial downloads.")
    opener = build_opener(ReleaseRedirect())
    for attempt in range(4):
        offset = partial.stat().st_size if partial.exists() else 0
        need(0 <= offset <= size, "Check the size of " + partial.name)
        if offset == size:
            break
        headers = {"User-Agent": "IceEcho-Download/1.0", "Accept-Encoding": "identity"}
        if offset:
            headers["Range"] = "bytes=%d-" % offset
        try:
            with opener.open(Request(BASE + name, headers=headers), timeout=90) as response:
                if offset:
                    need(response.status == 206 and
                         response.headers.get("Content-Range") == f"bytes {offset}-{size-1}/{size}",
                         "Resume unavailable. Move the partial file aside: " + partial.name)
                else:
                    need(response.status == 200, "Unexpected response for " + name)
                print("GET", name, offset, "/", size, flush=True)
                with partial.open("ab" if partial.exists() else "xb") as out:
                    left = size - offset
                    while left:
                        buf = response.read(min(left, 1024 * 1024))
                        if not buf:
                            break
                        out.write(buf)
                        left -= len(buf)
                    if not left:
                        break
        except OSError as error:
            print("Retry", name, type(error).__name__, flush=True)
        if attempt < 3:
            time.sleep(2 ** attempt)
    if not partial.is_file() or partial.stat().st_size < size:
        raise OSError("Download interrupted. Run the same command again: " + name)
    need(valid(partial, size, checksum), "Missing download: " + name)
    need(not path.exists(), "Destination now exists: " + name)
    partial.rename(path)
    print("OK", name, flush=True)

def assemble(folder, target):
    # Copy original local ZIP records unchanged. Rebase only their catalog offsets.
    # Every input has already been checked against its published digest.
    temp = folder / (OUTPUT + ".building")
    directory = []
    try:
        dst = temp.open("xb")
    except FileExistsError:
        raise FileExistsError("Move the old unfinished assembly aside: " + temp.name)
    try:
        with dst:
            for name, _, _, count in PARTS:
                offset = dst.tell()
                with (folder / name).open("rb") as src:
                    with ZipFile(src) as z:
                        need(len(z.filelist) == count, "Entry count: " + name)
                        left = z.start_dir
                    src.seek(0)
                    while left:
                        data = src.read(min(left, 1024 * 1024))
                        need(data, "Incomplete data: " + name)
                        dst.write(data)
                        left -= len(data)
                    for _ in range(count):
                        item = bytearray(src.read(46))
                        need(item[:4] == b"PK\x01\x02", "Bad ZIP directory: " + name)
                        position = struct.unpack_from("<I", item, 42)[0]
                        struct.pack_into("<I", item, 42, offset + position)
                        extra = sum(struct.unpack_from("<3H", item, 28))
                        directory.append(item + src.read(extra))
            start = dst.tell()
            dst.writelines(directory)
            n = len(directory)
            need(n == 243, "The archive must contain 243 entries.")
            dst.write(struct.pack("<4s4H2IH", b"PK\x05\x06", 0, 0, n, n, dst.tell()-start, start, 0))
        need(valid(temp, SIZE, SHA256), "Failed to assemble the archive.")
        need(not target.exists() and not target.is_symlink(), "Destination exists: " + target.name)
        temp.rename(target)
    finally:
        if temp.is_file() and not temp.is_symlink():
            temp.unlink()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory", type=Path, default=Path.cwd(), help="Download and output directory")
    p.add_argument("--local", action="store_true", help="Do not use the network")
    args = p.parse_args()
    folder = args.directory
    folder.mkdir(exist_ok=True, parents=True)
    target = folder / OUTPUT
    if not valid(target, SIZE, SHA256):
        for part in PARTS:
            get_part(folder, part, args.local)
        need(shutil.disk_usage(folder).free > SIZE, "Free 1.5 GB to assemble the ZIP and retry.")
        assemble(folder, target)
    print("VERIFIED", OUTPUT, SIZE, SHA256)
    print("Extract IceEcho-v1.zip and open IceEcho/01_project/IceEcho.blend in Blender 4.5.18 LTS.")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        msg = str(e)
        print(type(e).__name__, msg if "://" not in msg else "Download error. Try again.", file=sys.stderr)
        sys.exit(1)

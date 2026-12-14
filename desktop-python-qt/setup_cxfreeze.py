#!/usr/bin/python3
# -*- coding: utf-8 -*-

# Author: Rahman Yazgan (rahmanyazgan@gmail.com)
# License: GPL v.3

import os
import sys
from cx_Freeze import Executable, setup

includes = ["atexit", "sqlite3", "PyQt5"]

includefiles = []
for f in ["images"]:
    if os.path.exists(f):
        includefiles.append(f)

excludes = [
    "tkinter",
    "unittest",
    "pydoc",
    "OpenSSL",
    "cryptography",
    "brotlicffi",
    "html5lib",
    "lxml",
    "cchardet",
    "chardet",
    "simplejson",
    "pyodide",
    "js",
    "win_inet_pton",
]
packages = ["widgets"]
path = []

base = "gui" if sys.platform == "win32" else None
icon_path = "images/paralogy.ico"

exe = Executable(
    script="main.pyw",
    base=base,
    target_name="Paralogy.exe",
    icon=icon_path,
)

setup(
    author="Rahman Yazgan",
    author_email="rahmanyazgan@gmail.com",
    name="Paralogy",
    version="1.0",
    description="Paralogy Kisisel Finans Uygulamasi",
    options={
        "build_exe": {
            "includes": includes,
            "include_files": includefiles,
            "excludes": excludes,
            "packages": packages,
            "path": path,
            "zip_include_packages": "*",
            "zip_exclude_packages": "",
        }
    },
    executables=[exe],
)

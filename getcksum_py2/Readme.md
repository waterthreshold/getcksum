# ChkSum (`getcksum`)

A simple byte-accumulation file checksum tool in Python using an MVC structure and Tkinter GUI.

## Project Layout

```text
getcksum/
├── src/
│   └── getcksum/
│       ├── __init__.py
│       ├── main.py
│       ├── model.py
│       ├── view.py
│       └── controller.py
├── tests/
│   └── test_model.py
├── assets/
│   └── app.ico
├── scripts/
│   └── build_exe.ps1
└── pyproject.toml
|___ requirements.txt
|__ Readme.md
```

## Run APP directly 
```
python src\main.py
```

##Run the unit tests from the project root: 
```
$env:PYTHONPATH="src"; python -m unittest discover -s tests -v
```

## Build Standalone
```
.\scripts\build_exe.ps1
```
-Clean rebuild without running tests:
```
 \scripts\build_exe.ps1 -Clean -SkipTests
 ```
 
 ## Create Virtual environment 
 ```
 python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install pyinstaller
```
-Deactive
```
.venv\Scripts\deactivate.bat
Remove-Item -Recurse -Force .venv
```
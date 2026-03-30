# Azure DevOps Ticket Git Helper

Language: English | [中文](README.zh-CN.md) | [Deutsch](README.de.md)

Lightweight Flet desktop tool that turns Azure DevOps ticket data into common Git text snippets.

## Features

- Enter a `Ticket ID` and `Ticket Title`
- Paste an Azure DevOps ticket URL to extract the ticket ID automatically
- Optionally fetch the ticket title with a PAT
- Built-in Chinese, English, and German UI, with automatic system-language detection
- Optionally remember login details, recent URL, PAT, and related settings
- Includes a connection test button for Azure DevOps API access
- Generates branch name, commit message, and push command automatically
- All generated outputs can be copied with one click

## Branch Rules

- Remove special characters while keeping letters, digits, spaces, underscores, and hyphens
- Replace spaces with underscores
- Collapse repeated underscores into one

## Requirements

- Python 3.10+
- Pipenv or pip

## Run Locally

With Pipenv:

```bash
pipenv install
pipenv run python main.py
```

With pip:

```bash
pip install flet
python main.py
```

## Azure DevOps Auto Fetch

- The app can extract a ticket ID from a pasted URL
- A PAT is usually required to fetch the ticket title automatically
- If "remember login info" is enabled, the app stores the recent URL, PAT, and settings in a local user config file
- In corporate VPN or intercepted-certificate environments, you can provide a `CA certificate path`
- SSL verification can be disabled for restricted environments, but using a proper CA certificate is safer
- Optional HTTP debug logging prints request and response details to the terminal

> Use the minimum PAT scope required, such as Work Items read access.

## Packaging

Build with Flet:

```bash
pip install flet
flet build macos -v
flet build windows -v
```

Build with PyInstaller:

```bash
pip install pyinstaller
pyinstaller --windowed --name TicketGitHelper main.py
```

Artifacts are typically located in:

- `build/macos/`
- `build/windows/`
- `dist/TicketGitHelper.app`
- `dist/TicketGitHelper.exe`

# Link Saver

A small, keyboard-first Windows desktop app for saving links, written in Python with wxPython. It was designed to work well with screen readers such as NVDA: it uses native controls, every field has an associated label, and everything can be done without a mouse.

## Features

- Save links with a required name, a required link and an optional description.
- Browse, view, edit and delete links entirely from the keyboard.
- Copy a link to the clipboard in a single step.
- Import and export your links as a JSON file.
- Interface in Spanish and English; the choice is remembered.
- Local storage in a single SQLite file. No account, no network access.

## Requirements

- Windows
- Python 3.13 (other recent 3.x versions should work)
- wxPython (the only external dependency, see `requirements.txt`)

## Installation

From the project folder:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Running the app

```powershell
.\venv\Scripts\python.exe main.py
```

## How to use

### Main window

The window is titled **Link Saver** and shows the list of saved links, each identified by its name. Use the up and down arrow keys to move through the list. Press Tab from the list to reach the **New link** button.

### Keyboard shortcuts

| Where | Key | Action |
|---|---|---|
| Anywhere | Ctrl+N | New link |
| Anywhere | Ctrl+L | Move focus to the link list |
| Anywhere | Alt | Open the menu bar |
| Link list | Enter | View the selected link |
| Link list | F2 | Edit the selected link |
| Link list | Delete | Delete the selected link (asks for confirmation) |
| Any link window | Escape | Close the window without saving |

### Menus

- **File**: New link, Import, Export, Language, Exit.
- **View**: Link list (moves focus to the list).
- **Help**: Contact, Report a problem (opens the project's issues page), About.

### Adding a link

Choose **New link** (Ctrl+N or the button). Fill in the name, the link and, optionally, the description, then choose **Save**. Escape or **Cancel** closes the window without saving.

### Viewing a link

Press Enter on a list item. A window opens with three read-only fields (name, link, description) and focus on the name. Press Tab to move through the fields. The last control is **Copy link and go back**: it copies the link to the clipboard, announces that it was copied, closes the window and returns focus to the same item in the list. Escape also closes the window and returns to the list.

### Editing a link

Press F2 on a list item. The same window opens with editable fields, focus on the name, and **Save** and **Cancel** buttons.

### Deleting a link

Press Delete on a list item. A confirmation asks **Yes** or **No**, with focus on **No** by default. Afterwards focus returns to the list.

### Validation

When saving, the name and the link must contain something other than spaces. If one or both are missing, a message says which. When you close the message, focus goes to the first field with a problem.

## Import and export

- **Export** saves all your links to a JSON file at a location you choose.
- **Import** reads a JSON file and tells you how many links were imported.

Links whose address already exists (compared ignoring case and surrounding spaces) are skipped, and so are repeated links inside the file. Entries without a name or a link are skipped too. The summary tells you how many were skipped. If the file is not in the expected format, nothing is imported.

### File format

```json
{
  "format": "link-saver",
  "version": 1,
  "links": [
    {
      "name": "Example",
      "link": "https://example.com",
      "description": "Optional text"
    }
  ]
}
```

## Languages

The interface is available in Spanish and English. By default it uses the system language, falling back to Spanish if it cannot be detected. Change it from **File > Language**; the choice is saved and applied the next time you start the app.

## Data and settings

Both files are created next to the program:

- `link_saver.db`: the SQLite database with your links.
- `settings.json`: your language choice.

To back up or move your links, use Export, or copy `link_saver.db`.

## Configuration

The contact address and the GitHub repository address live in one place, `config.py`:

- `CONTACT_URL`
- `GITHUB_REPO_URL` (the issues page is derived from it)

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Entry point |
| `ui.py` | Main window, menus and the link dialog |
| `database.py` | SQLite storage, validation, import and export |
| `translations.py` | All visible text, one dictionary per language |
| `config.py` | Paths, URLs, language settings |
| `tests/test_core.py` | Tests that run without a window |

## Building the executable and installer

For end users who do not have Python:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\build.ps1
```

This creates `dist\LinkSaver\LinkSaver.exe`, a self-contained folder. To make a setup wizard, install [Inno Setup 6](https://jrsoftware.org/isinfo.php) and compile `installer.iss`; the result is `installer_output\LinkSaver-Setup-<version>.exe`.

The installed app stores its database and settings in `%APPDATA%\Link Saver`, because the install folder may not be writable. To run it as a portable app, create an empty `portable.txt` next to `LinkSaver.exe`; the data is then kept in the program folder.

## Running the tests

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests
```

The tests cover the database, validation, import/export and translations. They do not open any window.

## Accessibility notes

- Native wx controls only; no custom-drawn widgets.
- Each field has a label created right before it so screen readers associate them.
- Logical tab order, and no reliance on color or the mouse.
- Behavior with NVDA has not yet been verified in practice; feedback is welcome.

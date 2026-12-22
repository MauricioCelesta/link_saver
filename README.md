# Link Saver

A small, keyboard-first Windows desktop app for saving links. It is designed to work well with screen readers: it uses native controls, every field has an associated label, and everything can be done without a mouse. It has been tested with NVDA.

- **Just want to use it?** Go to [Download and install](#download-and-install). You do not need Python.
- **Want to collaborate?** Go to [Contributing](#contributing).

## Features

- Save links with a required name, a required link and an optional description.
- Browse, view, edit and delete links entirely from the keyboard.
- Copy a link to the clipboard in a single step.
- Import and export your links as a JSON file.
- Interface in Spanish and English; the choice is remembered.
- Local storage in a single SQLite file. No account needed.

## Download and install

**[Download Link Saver 1.0.0 for Windows](https://github.com/MauricioCelesta/link_saver/releases/download/v1.0.0/LinkSaver-Setup-1.0.0.exe)**

Other versions are on the [releases page](https://github.com/MauricioCelesta/link_saver/releases).

1. Run `LinkSaver-Setup-1.0.0.exe`.
2. The installer is not code-signed, so Windows SmartScreen may show an "unknown publisher" warning. Choose **More info**, then **Run anyway**.
3. Follow the setup wizard.
4. Open **Link Saver** from the Start menu.

## How to use

### Main window

The window is titled **Link Saver** and shows the list of saved links, each identified by its name. Use the up and down arrow keys to move through the list. Press Tab from the list to reach the **New link** button.

### Keyboard shortcuts

| Where | Key | Action |
|---|---|---|
| Main window | Ctrl+N | New link |
| Main window | Ctrl+L | Move focus to the link list |
| Main window | Alt | Open the menu bar |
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

Press Enter on a list item. A window opens with three read-only fields (name, link, description) and focus on the name. Press Tab to move through the fields. The last control is **Copy link and go back**: it copies the link to the clipboard, shows a message saying it was copied, closes the window and returns focus to the same item in the list. Escape also closes the window and returns to the list.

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

## Your data

The installed app keeps two files in `%APPDATA%\Link Saver`:

- `link_saver.db`: the database with your links.
- `settings.json`: your language choice.

Updating or uninstalling the app does not delete them. To back up or move your links, use **Export**, or copy `link_saver.db`.

## Accessibility

- Tested with NVDA: all commands and keyboard shortcuts work.
- Native controls only; no custom-drawn widgets.
- Each field has its own label.
- Logical tab order, and no reliance on color or the mouse.

## Contributing

Link Saver is written in Python with wxPython. To work on the code you need Windows, Git and Python 3.13 (other recent 3.x versions should work).

### Get the code

```powershell
git clone https://github.com/MauricioCelesta/link_saver.git
```

```powershell
cd link_saver
```

### Set up and run

```powershell
python -m venv venv
```

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

```powershell
.\venv\Scripts\python.exe main.py
```

When running from source, `link_saver.db` and `settings.json` are created in the project folder.

### Run the tests

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests
```

The tests cover the database, validation, import/export and translations. They do not open any window.

### Build the executable and installer

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

```powershell
.\build.ps1
```

This creates `dist\LinkSaver\LinkSaver.exe`, a self-contained folder. To make the setup wizard, install [Inno Setup 6](https://jrsoftware.org/isinfo.php) and compile `installer.iss`; the result is `installer_output\LinkSaver-Setup-<version>.exe`.

To run the built app as a portable app, create an empty `portable.txt` next to `LinkSaver.exe`; the data is then kept in the program folder.

### Project structure

| File | Purpose |
|---|---|
| `main.py` | Entry point |
| `ui.py` | Main window, menus and the link dialog |
| `database.py` | SQLite storage, validation, import and export |
| `translations.py` | All visible text, one dictionary per language |
| `config.py` | Paths, URLs, language settings |
| `tests/test_core.py` | Tests that run without a window |
| `build.ps1` | Builds the executable |
| `installer.iss` | Inno Setup script for the installer |

The contact address and the repository address are set in `config.py` (`CONTACT_URL` and `GITHUB_REPO_URL`).

## License

Link Saver is released under the [MIT License](LICENSE).

## Help and feedback

For help or suggestions, [contact me through my website](https://mauriciocelesta.com/contacto). To report a bug, use the [issues page](https://github.com/MauricioCelesta/link_saver/issues).

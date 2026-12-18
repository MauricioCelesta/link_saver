"""Punto de entrada de Link Saver."""
import wx

import config
import translations
from database import LinkDatabase


def main():
    translations.set_language(config.get_language())
    app = wx.App(False)
    from ui import MainFrame  # después de fijar el idioma

    db = LinkDatabase()
    frame = MainFrame(db)
    frame.Show()
    app.MainLoop()
    db.close()


if __name__ == "__main__":
    main()

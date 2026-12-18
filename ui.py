"""Interfaz gráfica (wxPython). Los textos vienen de translations.t()."""
import webbrowser

import wx

import config
import database
from translations import LANGUAGE_NAMES, get_language, t


def _message(parent, text, title, style=wx.OK | wx.ICON_INFORMATION):
    dlg = wx.MessageDialog(parent, text, title, style)
    try:
        return dlg.ShowModal()
    finally:
        dlg.Destroy()


class FocusableTextCtrl(wx.TextCtrl):
    """Campo de texto que recibe el foco con Tab incluso siendo de solo lectura.

    En Windows, wx excluye del recorrido con Tab los campos de una línea que son
    de solo lectura; sin esto, Tab saltaría Nombre y Enlace en la vista.
    """

    def AcceptsFocus(self):
        return self.IsShown() and self.IsEnabled()

    def AcceptsFocusFromKeyboard(self):
        return self.AcceptsFocus()


class LinkDialog(wx.Dialog):
    """Ventana para crear ("new"), editar ("edit") o ver ("view") un enlace."""

    def __init__(self, parent, mode, link=None):
        link = link or {"name": "", "link": "", "description": ""}
        if mode == "new":
            title = t("title_new")
        elif mode == "edit":
            title = t("title_edit", name=link["name"])
        else:
            title = t("title_view", name=link["name"])
        super().__init__(parent, title=title, style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
        self.mode = mode
        readonly = mode == "view"
        ro = wx.TE_READONLY if readonly else 0

        # Cada etiqueta se crea justo antes de su campo: así NVDA la asocia.
        sizer = wx.BoxSizer(wx.VERTICAL)

        def add_field(label, value, extra_style=0, height=-1, grow=0):
            lbl = wx.StaticText(self, label=label)
            ctrl = FocusableTextCtrl(self, value=value, style=ro | extra_style, size=(420, height))
            sizer.Add(lbl, 0, wx.LEFT | wx.RIGHT | wx.TOP, 10)
            sizer.Add(ctrl, grow, wx.ALL | wx.EXPAND, 10)
            return ctrl

        self.name_ctrl = add_field(t("label_name"), link["name"])
        self.link_ctrl = add_field(t("label_link"), link["link"])
        self.desc_ctrl = add_field(
            t("label_description"), link["description"], wx.TE_MULTILINE, 110, 1
        )

        buttons = wx.BoxSizer(wx.HORIZONTAL)
        if readonly:
            self.copy_btn = wx.Button(self, label=t("btn_copy_return"))
            self.copy_btn.Bind(wx.EVT_BUTTON, self.on_copy)
            buttons.Add(self.copy_btn, 0, wx.ALL, 10)
        else:
            self.save_btn = wx.Button(self, label=t("btn_save"))
            self.cancel_btn = wx.Button(self, wx.ID_CANCEL, label=t("btn_cancel"))
            self.save_btn.Bind(wx.EVT_BUTTON, self.on_save)
            self.save_btn.SetDefault()
            buttons.Add(self.save_btn, 0, wx.ALL, 10)
            buttons.Add(self.cancel_btn, 0, wx.ALL, 10)
        sizer.Add(buttons, 0, wx.ALIGN_RIGHT)

        self.SetSizerAndFit(sizer)
        self.Bind(wx.EVT_CHAR_HOOK, self.on_char_hook)
        self.Bind(wx.EVT_SHOW, self.on_show)
        self.CentreOnParent()

    def on_show(self, event):
        if event.IsShown():
            wx.CallAfter(self.name_ctrl.SetFocus)
        event.Skip()

    def on_char_hook(self, event):
        if event.GetKeyCode() == wx.WXK_ESCAPE:
            self.EndModal(wx.ID_CANCEL)
        else:
            event.Skip()

    def values(self):
        return (
            self.name_ctrl.GetValue().strip(),
            self.link_ctrl.GetValue().strip(),
            self.desc_ctrl.GetValue().strip(),
        )

    def on_save(self, event):
        name, link, _ = self.values()
        missing = database.validate_link(name, link)
        if missing:
            if len(missing) == 2:
                text = t("msg_missing_both")
            elif missing[0] == "name":
                text = t("msg_missing_name")
            else:
                text = t("msg_missing_link")
            _message(self, text, t("title_validation"), wx.OK | wx.ICON_WARNING)
            target = self.name_ctrl if missing[0] == "name" else self.link_ctrl
            wx.CallAfter(target.SetFocus)
            return
        self.EndModal(wx.ID_OK)

    def on_copy(self, event):
        ok = False
        if wx.TheClipboard.Open():
            try:
                ok = wx.TheClipboard.SetData(wx.TextDataObject(self.link_ctrl.GetValue()))
                wx.TheClipboard.Flush()
            finally:
                wx.TheClipboard.Close()
        if ok:
            _message(self, t("msg_copied"), t("title_copied"))
            self.EndModal(wx.ID_OK)
        else:
            _message(self, t("msg_copy_failed"), t("title_error"), wx.OK | wx.ICON_ERROR)


class MainFrame(wx.Frame):
    def __init__(self, db):
        super().__init__(None, title=t("app_title"), size=(640, 480))
        self.db = db
        self.ids = []

        panel = wx.Panel(self)
        label = wx.StaticText(panel, label=t("list_label"))
        self.listbox = wx.ListBox(panel, style=wx.LB_SINGLE)
        self.new_btn = wx.Button(panel, label=t("btn_new"))

        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 10)
        sizer.Add(self.listbox, 1, wx.ALL | wx.EXPAND, 10)
        sizer.Add(self.new_btn, 0, wx.ALL, 10)
        panel.SetSizer(sizer)

        # EVT_CHAR_HOOK en el marco (no EVT_KEY_DOWN en la lista): Windows trata
        # Enter como tecla de navegación de diálogo y nunca la entrega a la lista.
        self.Bind(wx.EVT_CHAR_HOOK, self.on_char_hook)
        self.new_btn.Bind(wx.EVT_BUTTON, lambda e: self.new_link())

        self.build_menu()
        self.refresh()
        self.Centre()
        wx.CallAfter(self.listbox.SetFocus)

    # --- Menús --------------------------------------------------------------
    def build_menu(self):
        bar = wx.MenuBar()

        file_menu = wx.Menu()
        item_new = file_menu.Append(wx.ID_ANY, t("item_new"))
        file_menu.AppendSeparator()
        item_import = file_menu.Append(wx.ID_ANY, t("item_import"))
        item_export = file_menu.Append(wx.ID_ANY, t("item_export"))
        file_menu.AppendSeparator()
        lang_menu = wx.Menu()
        for code, name in LANGUAGE_NAMES.items():
            item = lang_menu.AppendRadioItem(wx.ID_ANY, name)
            item.Check(code == get_language())
            self.Bind(wx.EVT_MENU, lambda e, c=code: self.change_language(c), item)
        file_menu.AppendSubMenu(lang_menu, t("item_language"))
        file_menu.AppendSeparator()
        item_exit = file_menu.Append(wx.ID_EXIT, t("item_exit"))

        view_menu = wx.Menu()
        item_list = view_menu.Append(wx.ID_ANY, t("item_link_list"))

        help_menu = wx.Menu()
        item_contact = help_menu.Append(wx.ID_ANY, t("item_contact"))
        item_report = help_menu.Append(wx.ID_ANY, t("item_report"))
        item_about = help_menu.Append(wx.ID_ABOUT, t("item_about"))

        bar.Append(file_menu, t("menu_file"))
        bar.Append(view_menu, t("menu_view"))
        bar.Append(help_menu, t("menu_help"))
        self.SetMenuBar(bar)

        self.Bind(wx.EVT_MENU, lambda e: self.new_link(), item_new)
        self.Bind(wx.EVT_MENU, lambda e: self.import_links(), item_import)
        self.Bind(wx.EVT_MENU, lambda e: self.export_links(), item_export)
        self.Bind(wx.EVT_MENU, lambda e: self.Close(), item_exit)
        self.Bind(wx.EVT_MENU, lambda e: self.focus_list(), item_list)
        self.Bind(wx.EVT_MENU, lambda e: self.open_url(config.CONTACT_URL), item_contact)
        self.Bind(wx.EVT_MENU, lambda e: self.open_url(config.ISSUES_URL), item_report)
        self.Bind(wx.EVT_MENU, lambda e: self.about(), item_about)

    # --- Lista --------------------------------------------------------------
    def refresh(self, select_id=None):
        previous = self.selected_id()
        links = self.db.list_all()
        self.ids = [l["id"] for l in links]
        self.listbox.Set([l["name"] for l in links])
        target = select_id if select_id is not None else previous
        if target in self.ids:
            self.listbox.SetSelection(self.ids.index(target))
        elif self.ids:
            self.listbox.SetSelection(0)

    def selected_id(self):
        index = self.listbox.GetSelection()
        if index == wx.NOT_FOUND or index >= len(self.ids):
            return None
        return self.ids[index]

    def focus_list(self):
        self.listbox.SetFocus()

    def on_char_hook(self, event):
        key = event.GetKeyCode()
        if wx.Window.FindFocus() is not self.listbox:
            # Fuera de la lista (p. ej. el botón Nuevo enlace) las teclas actúan normal.
            event.Skip()
        elif event.HasAnyModifiers():
            event.Skip()
        elif key in (wx.WXK_RETURN, wx.WXK_NUMPAD_ENTER):
            self.view_selected()
        elif key == wx.WXK_F2:
            self.edit_selected()
        elif key in (wx.WXK_DELETE, wx.WXK_NUMPAD_DELETE):
            self.delete_selected()
        else:
            event.Skip()

    # --- Acciones -----------------------------------------------------------
    def new_link(self):
        dlg = LinkDialog(self, "new")
        try:
            if dlg.ShowModal() == wx.ID_OK:
                new_id = self.db.add(*dlg.values())
                self.refresh(new_id)
        finally:
            dlg.Destroy()
        self.focus_list()

    def view_selected(self):
        link_id = self.selected_id()
        if link_id is None:
            return
        dlg = LinkDialog(self, "view", self.db.get(link_id))
        try:
            dlg.ShowModal()
        finally:
            dlg.Destroy()
        self.focus_list()

    def edit_selected(self):
        link_id = self.selected_id()
        if link_id is None:
            return
        dlg = LinkDialog(self, "edit", self.db.get(link_id))
        try:
            if dlg.ShowModal() == wx.ID_OK:
                self.db.update(link_id, *dlg.values())
                self.refresh(link_id)
        finally:
            dlg.Destroy()
        self.focus_list()

    def delete_selected(self):
        link_id = self.selected_id()
        if link_id is None:
            return
        link = self.db.get(link_id)
        index = self.listbox.GetSelection()
        dlg = wx.MessageDialog(
            self,
            t("msg_delete", name=link["name"]),
            t("title_delete"),
            wx.YES_NO | wx.NO_DEFAULT | wx.ICON_QUESTION,
        )
        dlg.SetYesNoLabels(t("btn_yes"), t("btn_no"))
        try:
            answer = dlg.ShowModal()
        finally:
            dlg.Destroy()
        if answer == wx.ID_YES:
            self.db.delete(link_id)
            self.refresh()
            if self.ids:
                self.listbox.SetSelection(min(index, len(self.ids) - 1))
        self.focus_list()

    # --- Importar / exportar -----------------------------------------------
    def export_links(self):
        dlg = wx.FileDialog(
            self,
            t("title_export"),
            defaultFile=t("default_export_name"),
            wildcard=t("wildcard_json"),
            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT,
        )
        try:
            if dlg.ShowModal() != wx.ID_OK:
                self.focus_list()
                return
            path = dlg.GetPath()
        finally:
            dlg.Destroy()
        try:
            count = self.db.export_json(path)
        except OSError as exc:
            _message(self, t("msg_file_error", error=exc), t("title_error"), wx.OK | wx.ICON_ERROR)
        else:
            _message(self, t("msg_exported", count=count), t("title_export"))
        self.focus_list()

    def import_links(self):
        dlg = wx.FileDialog(
            self,
            t("title_import"),
            wildcard=t("wildcard_json"),
            style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST,
        )
        try:
            if dlg.ShowModal() != wx.ID_OK:
                self.focus_list()
                return
            path = dlg.GetPath()
        finally:
            dlg.Destroy()
        try:
            imported, dups, invalid = self.db.import_json(path)
        except database.ImportFormatError:
            _message(self, t("msg_import_bad_format"), t("title_error"), wx.OK | wx.ICON_ERROR)
        except OSError as exc:
            _message(self, t("msg_file_error", error=exc), t("title_error"), wx.OK | wx.ICON_ERROR)
        else:
            lines = [t("msg_imported", count=imported)]
            if dups:
                lines.append(t("msg_imported_dups", count=dups))
            if invalid:
                lines.append(t("msg_imported_invalid", count=invalid))
            self.refresh()
            _message(self, "\n".join(lines), t("title_import"))
        self.focus_list()

    # --- Idioma y ayuda -----------------------------------------------------
    def change_language(self, code):
        if code == get_language():
            return
        config.set_language(code)
        from translations import TRANSLATIONS

        text = TRANSLATIONS[code]["msg_language_saved"]
        title = TRANSLATIONS[code]["title_language"]
        _message(self, text, title)
        self.focus_list()

    def open_url(self, url):
        try:
            webbrowser.open(url)
        except Exception:
            _message(self, t("msg_browser_failed"), t("title_error"), wx.OK | wx.ICON_ERROR)

    def about(self):
        _message(
            self,
            t("msg_about", version=config.APP_VERSION),
            t("title_about"),
        )
        self.focus_list()

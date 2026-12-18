"""Textos de la interfaz, un diccionario por idioma. Todo texto visible sale de aquí."""

_language = "es"

LANGUAGE_NAMES = {"es": "&Español", "en": "&English"}

TRANSLATIONS = {
    "es": {
        "app_title": "Link Saver",
        # Menús
        "menu_file": "&Archivo",
        "menu_view": "&Ver",
        "menu_help": "A&yuda",
        "item_new": "&Nuevo enlace\tCtrl+N",
        "item_import": "&Importar...",
        "item_export": "&Exportar...",
        "item_language": "I&dioma",
        "item_exit": "&Salir\tAlt+F4",
        "item_link_list": "&Lista de enlaces\tCtrl+L",
        "item_contact": "&Contacto",
        "item_report": "&Reportar un problema",
        "item_about": "&Acerca de",
        # Ventana principal
        "list_label": "Enlaces",
        "btn_new": "Nuevo enlace",
        # Diálogo de enlace
        "label_name": "Nombre",
        "label_link": "Enlace",
        "label_description": "Descripción",
        "btn_save": "Guardar",
        "btn_cancel": "Cancelar",
        "btn_copy_return": "Copiar enlace y volver",
        "title_new": "Nuevo enlace",
        "title_edit": "Editar enlace: {name}",
        "title_view": "Enlace: {name}",
        # Validación
        "title_validation": "Faltan datos",
        "msg_missing_name": "Falta el nombre.",
        "msg_missing_link": "Falta el enlace.",
        "msg_missing_both": "Faltan el nombre y el enlace.",
        # Copiar
        "title_copied": "Copiado",
        "msg_copied": "Enlace copiado al portapapeles.",
        "msg_copy_failed": "No se pudo copiar el enlace al portapapeles.",
        # Borrar
        "title_delete": "Borrar enlace",
        "msg_delete": "¿Borrar el enlace «{name}»?",
        "btn_yes": "Sí",
        "btn_no": "No",
        # Importar y exportar
        "title_export": "Exportar enlaces",
        "title_import": "Importar enlaces",
        "wildcard_json": "Archivos JSON (*.json)|*.json",
        "default_export_name": "link_saver_enlaces.json",
        "msg_exported": "Se exportaron {count} enlaces.",
        "msg_imported": "Se importaron {count} enlaces.",
        "msg_imported_dups": "Se omitieron {count} enlaces repetidos.",
        "msg_imported_invalid": "Se omitieron {count} entradas sin nombre o sin enlace.",
        "msg_import_bad_format": "El archivo no tiene el formato de Link Saver. No se importó nada.",
        "msg_file_error": "No se pudo acceder al archivo: {error}",
        "title_error": "Error",
        # Idioma
        "title_language": "Idioma",
        "msg_language_saved": "Idioma guardado. Se aplicará al reiniciar Link Saver.",
        # Ayuda
        "title_about": "Acerca de Link Saver",
        "msg_about": "Link Saver\nVersión {version}",
        "msg_browser_failed": "No se pudo abrir el navegador.",
    },
    "en": {
        "app_title": "Link Saver",
        "menu_file": "&File",
        "menu_view": "&View",
        "menu_help": "&Help",
        "item_new": "&New link\tCtrl+N",
        "item_import": "&Import...",
        "item_export": "&Export...",
        "item_language": "&Language",
        "item_exit": "E&xit\tAlt+F4",
        "item_link_list": "&Link list\tCtrl+L",
        "item_contact": "&Contact",
        "item_report": "&Report a problem",
        "item_about": "&About",
        "list_label": "Links",
        "btn_new": "New link",
        "label_name": "Name",
        "label_link": "Link",
        "label_description": "Description",
        "btn_save": "Save",
        "btn_cancel": "Cancel",
        "btn_copy_return": "Copy link and go back",
        "title_new": "New link",
        "title_edit": "Edit link: {name}",
        "title_view": "Link: {name}",
        "title_validation": "Missing data",
        "msg_missing_name": "The name is missing.",
        "msg_missing_link": "The link is missing.",
        "msg_missing_both": "The name and the link are missing.",
        "title_copied": "Copied",
        "msg_copied": "Link copied to the clipboard.",
        "msg_copy_failed": "The link could not be copied to the clipboard.",
        "title_delete": "Delete link",
        "msg_delete": "Delete the link \"{name}\"?",
        "btn_yes": "Yes",
        "btn_no": "No",
        "title_export": "Export links",
        "title_import": "Import links",
        "wildcard_json": "JSON files (*.json)|*.json",
        "default_export_name": "link_saver_links.json",
        "msg_exported": "{count} links exported.",
        "msg_imported": "{count} links imported.",
        "msg_imported_dups": "{count} repeated links were skipped.",
        "msg_imported_invalid": "{count} entries without a name or link were skipped.",
        "msg_import_bad_format": "The file is not in the Link Saver format. Nothing was imported.",
        "msg_file_error": "The file could not be accessed: {error}",
        "title_error": "Error",
        "title_language": "Language",
        "msg_language_saved": "Language saved. It will apply when you restart Link Saver.",
        "title_about": "About Link Saver",
        "msg_about": "Link Saver\nVersion {version}",
        "msg_browser_failed": "The browser could not be opened.",
    },
}


def set_language(code):
    global _language
    _language = code if code in TRANSLATIONS else "es"


def get_language():
    return _language


def t(key, **kwargs):
    text = TRANSLATIONS[_language][key]
    return text.format(**kwargs) if kwargs else text

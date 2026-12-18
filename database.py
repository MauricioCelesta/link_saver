"""Base de datos SQLite, validación e importación/exportación JSON."""
import json
import sqlite3

import config


class ImportFormatError(Exception):
    """El archivo no tiene el formato esperado."""


def validate_link(name, link):
    """Devuelve la lista de campos que faltan: [], ['name'], ['link'] o ambos.

    Un campo con solo espacios cuenta como vacío.
    """
    missing = []
    if not (name or "").strip():
        missing.append("name")
    if not (link or "").strip():
        missing.append("link")
    return missing


def _norm_link(link):
    return link.strip().casefold()


class LinkDatabase:
    def __init__(self, path=None):
        self.path = path or config.DB_PATH
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        with self.conn:
            self.conn.execute(
                """CREATE TABLE IF NOT EXISTS links (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    link TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT ''
                )"""
            )

    def close(self):
        self.conn.close()

    # --- CRUD ---------------------------------------------------------------
    def add(self, name, link, description=""):
        if validate_link(name, link):
            raise ValueError("name or link missing")
        with self.conn:
            cur = self.conn.execute(
                "INSERT INTO links (name, link, description) VALUES (?, ?, ?)",
                (name.strip(), link.strip(), (description or "").strip()),
            )
        return cur.lastrowid

    def update(self, link_id, name, link, description=""):
        if validate_link(name, link):
            raise ValueError("name or link missing")
        with self.conn:
            self.conn.execute(
                "UPDATE links SET name=?, link=?, description=? WHERE id=?",
                (name.strip(), link.strip(), (description or "").strip(), link_id),
            )

    def delete(self, link_id):
        with self.conn:
            self.conn.execute("DELETE FROM links WHERE id=?", (link_id,))

    def get(self, link_id):
        row = self.conn.execute("SELECT * FROM links WHERE id=?", (link_id,)).fetchone()
        return dict(row) if row else None

    def list_all(self):
        rows = self.conn.execute(
            "SELECT * FROM links ORDER BY name COLLATE NOCASE, id"
        ).fetchall()
        return [dict(r) for r in rows]

    # --- Exportar / importar ------------------------------------------------
    def export_json(self, path):
        """Guarda todos los enlaces en un JSON. Devuelve cuántos se exportaron."""
        links = [
            {"name": r["name"], "link": r["link"], "description": r["description"]}
            for r in self.list_all()
        ]
        data = {
            "format": config.EXPORT_FORMAT_NAME,
            "version": config.EXPORT_FORMAT_VERSION,
            "links": links,
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return len(links)

    def import_json(self, path):
        """Importa enlaces desde un JSON.

        Devuelve (importados, duplicados, invalidos).
        Lanza ImportFormatError si el formato no es correcto (no se importa nada).
        Duplicado: enlace igual (sin distinguir mayúsculas ni espacios en los
        extremos) a uno ya guardado o repetido dentro del mismo archivo; se omite.
        Inválido: entrada con nombre o enlace vacío; se omite.
        """
        try:
            with open(path, "r", encoding="utf-8-sig") as f:
                data = json.load(f)
        except (ValueError, UnicodeDecodeError) as exc:
            raise ImportFormatError("not valid JSON") from exc

        if (
            not isinstance(data, dict)
            or data.get("format") != config.EXPORT_FORMAT_NAME
            or not isinstance(data.get("links"), list)
        ):
            raise ImportFormatError("unexpected structure")

        entries = []
        for item in data["links"]:
            if not isinstance(item, dict):
                raise ImportFormatError("entry is not an object")
            name, link = item.get("name"), item.get("link")
            desc = item.get("description", "")
            if desc is None:
                desc = ""
            if not isinstance(name, str) or not isinstance(link, str) or not isinstance(desc, str):
                raise ImportFormatError("entry fields have wrong types")
            entries.append((name, link, desc))

        existing = {_norm_link(r["link"]) for r in self.list_all()}
        imported = duplicates = invalid = 0
        with self.conn:
            for name, link, desc in entries:
                if validate_link(name, link):
                    invalid += 1
                    continue
                key = _norm_link(link)
                if key in existing:
                    duplicates += 1
                    continue
                existing.add(key)
                self.conn.execute(
                    "INSERT INTO links (name, link, description) VALUES (?, ?, ?)",
                    (name.strip(), link.strip(), desc.strip()),
                )
                imported += 1
        return imported, duplicates, invalid

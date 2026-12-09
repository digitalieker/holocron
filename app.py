"""Visualizador local, somente leitura, do backup Astrea."""
import csv
from datetime import datetime
import io
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from zipfile import ZipFile
import accounts

BACKUP = Path(os.environ.get(
    "HOLOCRON_ASTREA_ZIP",
    r"D:\Holocron - Djuric Advocacia\backup-astrea\BACKUP_TOTAL_4815242330439680_2026-10-27.zip",
))
ROOT = Path(__file__).resolve().parent
TABLES = {
    "processos": "Processos.csv", "contatos": "Contatos.csv", "usuarios": "Usuário.csv",
    "honorarios": "Honorários.csv", "despesas": "Despesas.csv", "entradas": "Entradas.csv",
}
RELATED = {
    "tarefas": ("Tarefas.csv", "Processo"),
    "eventos": ("Eventos.csv", "Processo"),
    "historicos": ("Históricos.csv", "Processo"),
    "audiencias": ("Audiências.csv", "Processo"),
    "documentos": ("Documentos.csv", "Código do processo"),
    "honorarios": ("Honorários.csv", "Processo"),
    "despesas": ("Despesas.csv", "Processo"),
}


def archives():
    """Backup total seguido de diferenciais em ordem cronológica."""
    additions = sorted(BACKUP.parent.glob("BACKUP_DIFFERENTIAL_*.zip"))
    return [BACKUP, *additions]


def read_table(name):
    records = {}
    for path in archives():
        with ZipFile(path) as archive:
            entry = next((item for item in archive.namelist()
                          if item.casefold() == TABLES[name].casefold()), None)
            if entry is None and name == "usuarios":
                entry = next((item for item in archive.namelist() if item.startswith("Usu")), None)
            if entry is None:
                raise FileNotFoundError(TABLES[name])
            with archive.open(entry) as source:
                stream = io.TextIOWrapper(source, encoding="utf-8-sig", errors="replace", newline="")
                for row in csv.DictReader(stream):
                    code = row.get("Código")
                    if code:
                        records[code] = row
    return list(records.values())


def related_rows(process_id):
    """Consulta vínculos pelo identificador do processo, sem alterar o backup."""
    result = {}
    for category, (filename, key) in RELATED.items():
        records = {}
        for path in archives():
            with ZipFile(path) as archive:
                entry = next((item for item in archive.namelist()
                              if item.casefold() == filename.casefold()), None)
                if entry is None:
                    continue
                with archive.open(entry) as source:
                    stream = io.TextIOWrapper(source, encoding="utf-8-sig", errors="replace", newline="")
                    for row in csv.DictReader(stream):
                        code = row.get("Código")
                        if code in records:
                            del records[code]
                        if process_id in re.findall(r"\d{12,20}", row.get(key, "")):
                            if code:
                                records[code] = row
        result[category] = list(records.values())
    return result


def process_order(row):
    value = row.get("Última movimentação", "")
    try:
        return datetime.strptime(value, "%d/%m/%Y %H:%M")
    except ValueError:
        return datetime.min


class Handler(BaseHTTPRequestHandler):
    def session_token(self):
        cookie = self.headers.get("Cookie", "")
        return next((part.strip()[8:] for part in cookie.split(";") if part.strip().startswith("session=")), None)

    def current_user(self):
        return accounts.session(self.session_token())

    def do_POST(self):
        if self.path not in ("/api/login", "/api/activate", "/api/invite", "/api/logout"):
            return self.send_error(404)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 4096:
                return self.send_error(413)
            data = json.loads(self.rfile.read(length))
            if self.path == "/api/logout":
                accounts.logout(self.session_token())
                return self.send_json({"ok": True}, headers={"Set-Cookie": "session=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0"})
            if self.path == "/api/activate":
                return self.send_json({"login": accounts.activate(data["token"], data["password"])})
            if self.path == "/api/login":
                token = accounts.authenticate(data["login"], data["password"])
                if token is None:
                    return self.send_json({"erro": "Credenciais inválidas"}, 401)
                return self.send_json({"ok": True}, headers={"Set-Cookie": f"session={token}; HttpOnly; SameSite=Strict; Path=/; Max-Age=28800"})
            if self.path == "/api/invite":
                user = self.current_user()
                if user is None or user["login"] != accounts.ADMIN_EMAIL:
                    return self.send_json({"erro": "Acesso restrito"}, 403)
                return self.send_json({"erro": "Convites da equipe serão liberados com as permissões por perfil"}, 409)
        except (KeyError, ValueError, PermissionError, OSError) as error:
            return self.send_json({"erro": str(error)}, 400)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/status":
            user = self.current_user()
            return self.send_json({"disponivel": BACKUP.is_file(), "usuario": user["login"] if user else None,
                                   "administrador": bool(user and user["login"] == accounts.ADMIN_EMAIL)})
        if parsed.path.startswith("/api/"):
            user = self.current_user()
            if user is None:
                return self.send_json({"erro": "Faça login"}, 401)
            if user["login"] != accounts.ADMIN_EMAIL:
                return self.send_json({"erro": "Acesso à versão de teste restrito ao administrador"}, 403)
            if parsed.path.startswith("/api/processo/"):
                process_id = parsed.path.removeprefix("/api/processo/")
                if not re.fullmatch(r"\d{12,20}", process_id):
                    return self.send_error(400)
                try:
                    if not any(row.get("Código") == process_id for row in read_table("processos")):
                        return self.send_error(404)
                    return self.send_json(related_rows(process_id))
                except (OSError, ValueError) as error:
                    return self.send_json({"erro": str(error)}, 500)
            if parsed.path.startswith("/api/contato/"):
                contact_id = parsed.path.removeprefix("/api/contato/")
                if not re.fullmatch(r"\d{12,20}", contact_id):
                    return self.send_error(400)
                try:
                    if not any(row.get("Código") == contact_id for row in read_table("contatos")):
                        return self.send_error(404)
                    processes = [row for row in read_table("processos")
                                 if contact_id in re.findall(r"\d{12,20}", row.get("Clientes", ""))]
                    return self.send_json({"processos": processes})
                except (OSError, ValueError) as error:
                    return self.send_json({"erro": str(error)}, 500)
            name = parsed.path.removeprefix("/api/")
            if name not in TABLES:
                return self.send_error(404)
            try:
                rows = read_table(name)
                if name == "processos":
                    contacts = {row.get("Código"): row.get("Nome", "") for row in read_table("contatos")}
                    users = {row.get("Código"): row.get("Apelido") or row.get("Login", "")
                             for row in read_table("usuarios")}
                    for row in rows:
                        client_ids = re.findall(r"\d{12,20}", row.get("Clientes", ""))
                        row["Cliente"] = ", ".join(contacts.get(code, code) for code in client_ids)
                        row["Responsável nome"] = users.get(row.get("Responsável"), "")
                query = parse_qs(parsed.query)
                if "id" in query:
                    rows = [row for row in rows if row.get("Código") == query["id"][0]]
                else:
                    if "q" in query:
                        term = query["q"][0].casefold()
                        rows = [row for row in rows if term in " ".join(row.values()).casefold()]
                    if name == "processos":
                        status = query.get("status", ["ativos"])[0]
                        if status != "todos":
                            target = "ativo" if status == "ativos" else "inativo"
                            rows = [row for row in rows if row.get("Status", "").casefold() == target]
                        rows.sort(key=process_order, reverse=True)
                    elif name == "contatos":
                        rows.sort(key=lambda row: row.get("Nome", "").casefold())
                    start = max(0, int(query.get("offset", ["0"])[0]))
                    rows_total = len(rows)
                    return self.send_json({"total": rows_total, "items": rows[start:start + 30]})
                return self.send_json({"total": len(rows), "items": rows})
            except (OSError, ValueError, KeyError) as error:
                return self.send_json({"erro": str(error)}, 500)
        if parsed.path not in ("/", "/index.html", "/visual.js"):
            return self.send_error(404)
        content = (ROOT / ("visual.js" if parsed.path == "/visual.js" else "index.html")).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/javascript; charset=utf-8" if parsed.path == "/visual.js" else "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def send_json(self, payload, status=200, headers=None):
        content = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


if __name__ == "__main__":
    print("Holocron em http://127.0.0.1:8765")
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()

"""Client du serveur MCP de Palmier Pro (HTTP « streamable », local, ouvert seulement quand l'app tourne).

Palmier Pro est un éditeur vidéo pour Mac Apple Silicon (macOS 26) qui se pilote par MCP. Le kit l'utilise pour poser
le montage long : la timeline se construit en quelques secondes, se relit et se retouche sans rien re-rendre, et
l'export se fait une seule fois à la fin. Ce module ne parle que le protocole ; la pose est dans `palmier.py`.
"""
import json
import os
import urllib.error
import urllib.request

URL_DEFAUT = "http://127.0.0.1:19789/mcp"


class PalmierIndisponible(RuntimeError):
    """Le serveur de Palmier Pro ne répond pas (app fermée ou absente)."""


class ErreurPalmier(RuntimeError):
    """Un outil de Palmier a refusé l'appel ; le message est le sien."""


class Client:
    def __init__(self, url=None, delai_s=3600):
        # YI_PALMIER_URL : un autre serveur (les tests du kit en donnent un qui ne répond pas)
        self.url, self.delai_s = url or os.environ.get("YI_PALMIER_URL") or URL_DEFAUT, delai_s
        self.session = None
        self.projet = None
        self.appels = 0
        self._id = 0

    def _poster(self, corps):
        entetes = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if self.session:
            entetes["Mcp-Session-Id"] = self.session
        requete = urllib.request.Request(self.url, data=json.dumps(corps).encode(), headers=entetes, method="POST")
        try:
            with urllib.request.urlopen(requete, timeout=self.delai_s) as r:
                self.session = r.headers.get("Mcp-Session-Id") or self.session
                brut = r.read().decode()
        except urllib.error.URLError as e:
            if isinstance(e, urllib.error.HTTPError):
                raise
            raise PalmierIndisponible(f"Palmier Pro ne répond pas sur {self.url} : ouvre l'app (Mac Apple Silicon, "
                                      f"macOS 26) ou monte avec `yi monter assembler`") from e
        if not brut.strip():
            return None
        if not brut.lstrip().startswith("{"):       # flux SSE (lignes event:, id:, data:)
            messages = [json.loads(l[5:]) for l in brut.splitlines() if l.startswith("data:") and l[5:].strip()]
            return next((m for m in messages if "id" in m), messages[-1] if messages else None)
        return json.loads(brut)

    def ouvrir(self):
        if self.session:
            return self
        self._poster({"jsonrpc": "2.0", "id": 0, "method": "initialize",
                      "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                                 "clientInfo": {"name": "youtube-ingenieur", "version": "1"}}})
        self._poster({"jsonrpc": "2.0", "method": "notifications/initialized"})
        return self

    def _rpc(self, methode, params):
        self.ouvrir()
        self._id += 1
        corps = {"jsonrpc": "2.0", "id": self._id, "method": methode, "params": params}
        try:
            return self._poster(corps)
        except urllib.error.HTTPError as e:
            if e.code not in (400, 404):
                raise
            self.session = None          # session expirée (Palmier relancé) : on en rouvre une
            self.ouvrir()
            return self._poster(corps)

    def outils(self):
        return self._rpc("tools/list", {})["result"]["tools"]

    def appeler(self, outil, **arguments):
        """Appelle un outil et renvoie sa réponse décodée (le JSON du dernier bloc texte)."""
        if self.projet and outil != "manage_project":
            arguments.setdefault("projectId", self.projet)
        rep = self._rpc("tools/call", {"name": outil, "arguments": arguments})
        self.appels += 1
        if rep is None:
            return None
        if "error" in rep:
            raise ErreurPalmier(f"{outil} : {rep['error'].get('message', rep['error'])}")
        res = rep.get("result", {})
        textes = [c["text"] for c in res.get("content", []) if c.get("type") == "text"]
        if res.get("isError"):
            raise ErreurPalmier(f"{outil} : {' '.join(textes)[:2000]}")
        sortie = None
        for t in textes:
            try:
                sortie = json.loads(t)
            except ValueError:
                sortie = t
        return sortie


__all__ = ["Client", "ErreurPalmier", "PalmierIndisponible", "URL_DEFAUT"]

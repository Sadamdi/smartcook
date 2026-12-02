"""Shared connection for the VPS helpers. Credentials live in creds.json next
to this file (gitignored), or in SC_SSH_HOST / SC_SSH_PORT / SC_SSH_USER /
SC_SSH_PASSWORD. Never commit creds.json."""
import json
import os

import paramiko

HERE = os.path.dirname(os.path.abspath(__file__))


def creds():
    c = {}
    path = os.path.join(HERE, "creds.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            c = json.load(fh)
    return {
        "host": os.environ.get("SC_SSH_HOST", c.get("host")),
        "port": int(os.environ.get("SC_SSH_PORT", c.get("port", 22))),
        "user": os.environ.get("SC_SSH_USER", c.get("user", "root")),
        "password": os.environ.get("SC_SSH_PASSWORD", c.get("password")),
        "key": os.environ.get("SC_SSH_KEY", c.get("key")),
    }


def connect():
    c = creds()
    if not c["host"]:
        raise SystemExit("No host: fill creds.json (see creds.example.json).")
    cli = paramiko.SSHClient()
    cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    cli.connect(c["host"], port=c["port"], username=c["user"],
                password=c["password"], key_filename=c["key"] or None,
                timeout=30, allow_agent=False, look_for_keys=False)
    return cli

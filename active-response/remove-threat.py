#!/usr/bin/python3
"""
Réponse active Wazuh — suppression d'un fichier suspect dans un répertoire temporaire.

Emplacement sur l'agent : /var/ossec/active-response/bin/remove-threat.py
Droits : chown root:wazuh ; chmod 750
Déclenché par les règles 100200 / 100201 (voir config/manager/).

Wazuh transmet l'alerte complète en JSON sur l'entrée standard.
Le script extrait les chemins /tmp, /var/tmp ou /dev/shm du full_log
et supprime les fichiers trouvés. Chaque action est journalisée.
"""
import sys
import json
import re
import os
import datetime

LOG = "/var/ossec/logs/active-responses.log"


def log(msg):
    with open(LOG, "a") as f:
        f.write(f"{datetime.datetime.now():%Y/%m/%d %H:%M:%S} remove-threat: {msg}\n")


data = json.loads(sys.stdin.readline())
if data.get("command") != "add":
    sys.exit(0)

alert = data["parameters"]["alert"]
full_log = alert.get("full_log", "")

for path in set(re.findall(r'"?(/(?:tmp|var/tmp|dev/shm)/[^"\s]+)', full_log)):
    if os.path.isfile(path):
        os.remove(path)
        log(f"fichier supprimé {path} (rule {alert['rule']['id']}, agent {alert['agent']['name']})")
    else:
        log(f"aucun fichier à {path} (rule {alert['rule']['id']})")

# Libérer le cyberdétective — Laboratoire EDR avec Wazuh

Projet scolaire de cybersécurité réalisé à **La Plateforme_** (Marseille).
Mise en place d'un EDR open source et de tout son cycle dans un laboratoire
**isolé** : surveiller les terminaux, détecter une attaque, y répondre
automatiquement et centraliser les alertes dans un SIEM.

> ⚠️ **Cadre légal et éthique** — Toutes les attaques ont été simulées sur mes
> propres machines virtuelles, dans un réseau NAT isolé, à des fins
> **pédagogiques**. Le compte `stagiaire` et son mot de passe faible ont été
> créés uniquement pour l'exercice. Aucun système tiers n'a été ciblé.

---

## Le projet en bref

| Job | Objectif | Résultat |
|---|---|---|
| 01 | Documentation EDR | AV / EPP / EDR / XDR / SIEM / MDR, marché, limites |
| 02 | Installation de Wazuh | Manager + Indexer + Dashboard **4.14** (all-in-one) |
| 03 | Agents et surveillance | 2 agents ; fichiers (FIM), processus (auditd), réseau |
| 04 | Simulation d'attaque | Brute-force SSH → accès → reconnaissance → backdoor |
| 05 | Règles personnalisées | « Download & Execute » : niveau 3 → **12 / 13** (T1105, T1059.004) |
| 06 | Réponse active | Blocage IP en **~1 s**, suppression du payload en **~7 s** |
| Bonus | Intégration SIEM | Wazuh → Logstash → Elasticsearch → Kibana |

**Laboratoire** (VMware Workstation, NAT `192.168.159.0/24`) :

| Machine | IP | Rôle |
|---|---|---|
| wazuh-server (Debian 13) | 192.168.159.130 | Manager, Indexer, Dashboard |
| victim-vm (Debian 12) | 192.168.159.131 | Cible + agent |
| kali-like-vm (Debian 12) | 192.168.159.132 | Attaquant + agent |
| zabbix-server | 192.168.159.134 | SIEM Elastic 7.17 |

---

## Ce que montre le lab

- **Angles morts des règles par défaut** : la règle brute-force (5763) exige 8 échecs
  en 120 s — un mot de passe trouvé au 7e essai ne déclenche aucune alerte, et la
  connexion réussie qui suit reste au niveau 3.
- **Règles personnalisées** : le téléchargement d'un outil dans `/tmp` puis son
  exécution passent d'un « Audit: Command » de niveau 3 à une alerte critique taguée MITRE.
- **Réponse ≠ prévention** : la réponse active agit après l'alerte. Avec 5 s
  d'attente, le payload s'exécute avant d'être supprimé.
- **Le bruit** : la surveillance par commande et auditd génèrent des centaines
  d'événements par heure ; le réglage (tuning) est indispensable.

![Règles personnalisées](docs/images/05_regles_perso.png)

---

## Contenu du dépôt

```
docs/             Rapport complet (PDF) + captures d'écran
presentation/     Support de soutenance (.pptx)
config/agent/     Bloc ossec.conf de l'agent + règles auditd
config/manager/   Règles personnalisées (local_rules.xml) + réponse active + syslog_output
active-response/  Script remove-threat.py (suppression du payload)
siem/logstash/    Pipeline Logstash (UDP 5514 → Elasticsearch)
attack/           Commandes de simulation + payload de test inoffensif
```

## Reproduire

```bash
# wazuh-server
curl -sO https://packages.wazuh.com/4.14/wazuh-install.sh && sudo bash ./wazuh-install.sh -a

# agents (Debian)
curl -s https://packages.wazuh.com/key/GPG-KEY-WAZUH | gpg --dearmor -o /usr/share/keyrings/wazuh.gpg
echo "deb [signed-by=/usr/share/keyrings/wazuh.gpg] https://packages.wazuh.com/4.x/apt/ stable main" \
  > /etc/apt/sources.list.d/wazuh.list
apt update && WAZUH_MANAGER="192.168.159.130" WAZUH_AGENT_NAME="victim-vm" apt install -y wazuh-agent
```

Puis appliquer les fichiers de `config/`, `active-response/` et `siem/` (chaque
fichier indique son emplacement), et suivre [`attack/simulation.md`](attack/simulation.md).

> L'intégration Elastic utilise `syslog_output` + Logstash (entrée UDP), un choix
> fait pour ne pas installer Logstash sur wazuh-server. L'intégration officielle
> Wazuh passe par Logstash et le plugin `logstash-input-opensearch`.

---

## Compétences mises en œuvre

Déploiement d'un EDR/XDR · surveillance d'intégrité (FIM) · auditd ·
écriture de règles de détection · MITRE ATT&CK · réponse automatisée ·
scripting Python · intégration SIEM (Logstash, Elasticsearch, Kibana) ·
administration Linux.

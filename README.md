# help

Un petit sélecteur interactif de dépôts GitHub pour `lukecoulon`, sans dépendance Python externe.

## Utilisation

```bash
git clone https://github.com/lukeCOULON/help.git
cd help/
python3 setup.py
.venv/bin/python help.py
```

Sous Windows, lancez `py -3 setup.py`, puis
`.venv\Scripts\python.exe help.py`. L'installateur prépare l'environnement
ARLU ; Git doit rester installé et disponible dans le `PATH`.

Le programme récupère les dépôts publics du compte, place les dépôts épinglés en tête quand GitHub les expose, puis clone le choix à côté du dossier `help/`. Appuyez sur Entrée pour revenir au menu. Le dossier cloné est supprimé à la fermeture ou lors du choix d’un autre dépôt. Le dossier `help/` est également supprimé à la fermeture.

Pour conserver le clone et `help/` pendant les tests :

```bash
git clone https://github.com/lukeCOULON/help.git
cd help/
.venv/bin/python help.py --test
```

`git` doit être installé et accessible dans le `PATH`. Les dépôts supplémentaires peuvent être ajoutés dans le fichier caché `.help.json` sous la forme `{ "repositories": [{ "name": "...", "url": "https://github.com/...git" }] }`.

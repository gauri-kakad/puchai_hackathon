import os, json
from pathlib import Path
DB = Path('./pantry.db.json')

class Pantry:
    def __init__(self):
        if not DB.exists():
            DB.write_text('[]')
        self._load()

    def _load(self):
        self.items = json.loads(DB.read_text())

    def _save(self):
        DB.write_text(json.dumps(self.items, indent=2))

    def add_item(self, item):
        # merge by name (case-insensitive)
        name = item['name'].strip().lower()
        for it in self.items:
            if it['name'].lower() == name:
                it['qty'] = float(it.get('qty',1)) + float(item.get('qty',1))
                self._save()
                return
        self.items.append(item)
        self._save()

    def list_items(self):
        return self.items

    def clear(self):
        self.items = []
        self._save()

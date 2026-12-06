"""Мини-модель метаданных Iceberg: каталог, metadata.json, manifest list, manifest, файлы данных."""
import uuid


def uid(label):
    return uuid.uuid5(uuid.NAMESPACE_DNS, label).hex[:6]


class Table:
    def __init__(self):
        self.metadata = [f"00000-{uid('meta0')}.metadata.json"]  # по одному на commit
        self.snapshots = []   # {id, ts, op, list}
        self.lists = {}       # manifest list -> имена manifest
        self.manifests = {}   # manifest -> [(статус, файл данных)]
        self.storage = {}     # файлы данных: имя -> строк
        self.clock = 0

    def commit(self, op, added=None, removed=()):
        self.clock += 1
        sid = len(self.snapshots) + 1
        added = added or {}
        self.storage.update(added)
        manifest = f"m{sid}-{uid('m' + str(sid))}.avro"
        self.manifests[manifest] = [("added", f) for f in added] + [("deleted", f) for f in removed]
        parent = self.lists[self.snapshots[-1]["list"]] if self.snapshots else []
        mlist = f"snap-{sid}-{uid('l' + str(sid))}.avro"
        self.lists[mlist] = parent + [manifest]
        self.snapshots.append({"id": sid, "ts": self.clock, "op": op, "list": mlist})
        self.metadata.append(f"{len(self.metadata):05d}-{uid('meta' + str(len(self.metadata)))}.metadata.json")

    def live(self, snap):
        files = {}
        for m in self.lists[snap["list"]]:
            for status, f in self.manifests[m]:
                files[f] = status == "added"
        return [f for f, ok in files.items() if ok]

    def vacuum(self, max_age, min_keep):
        keep = [s for s in self.snapshots if self.clock - s["ts"] <= max_age]
        keep = self.snapshots[-min_keep:] if len(keep) < min_keep else keep
        used = {f for s in keep for f in self.live(s)}
        self.storage = {f: n for f, n in self.storage.items() if f in used}
        self.snapshots = keep
        self.metadata.append(f"{len(self.metadata):05d}-{uid('meta' + str(len(self.metadata)))}.metadata.json")

    def show(self, title):
        cur = self.live(self.snapshots[-1]) if self.snapshots else []
        print(f"{title:<10} metadata: {self.metadata[-1][:5]}  snapshots: {len(self.snapshots)}  "
              f"файлов в snapshot: {len(cur)}  файлов в хранилище: {len(self.storage)}")


t = Table()
t.show("create")
t.commit("append", {f"{c}-{i}.parquet": n for c, rows in
                    {"action": (3, 1), "comedy": (2, 2), "docs": (1, 1)}.items()
                    for i, n in enumerate(rows)})
t.show("insert")
t.commit("delete", removed=[f for f in t.storage if f.startswith("docs")])
t.show("delete")
before = t.snapshots[0]
print("time travel, snapshot 1:", sum(t.storage[f] for f in t.live(before)), "строк;",
      "сейчас:", sum(t.storage[f] for f in t.live(t.snapshots[-1])), "строк")
t.commit("replace", {"action-all.parquet": 4, "comedy-all.parquet": 4},
         removed=[f for f in t.live(t.snapshots[-1])])
t.show("optimize")
t.vacuum(max_age=0, min_keep=1)
t.show("vacuum")
print("оставшиеся файлы:", sorted(t.storage))

# =========================
# BACKUP MY FINANCE - salin semua collection MYFFAFIN_* ke file JSON (dijalankan GitHub Actions)
# - Memakai user database READ-ONLY (MONGODB_URI di GitHub Secrets), jadi tidak bisa mengubah data
# - Format: satu file .jsonl per collection (Extended JSON kanonik: Decimal128, tanggal, ObjectId tetap persis)
#   + manifest.json (waktu, jumlah dokumen per collection). Dipulihkan dengan backend/scripts/restore_backup.py
# Jalankan lokal (opsional):  MONGODB_URI=... MONGODB_DB=DBMYFIN python dump.py out
# =========================
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from bson import json_util
from pymongo import MongoClient

sPREFIX = "MYFFAFIN_"


def dump(pDb, pOutDir: Path) -> dict:
    pOutDir.mkdir(parents=True, exist_ok=True)
    vCounts = {}
    for sName in sorted(n for n in pDb.list_collection_names() if n.startswith(sPREFIX)):
        nDocs = 0
        with open(pOutDir / f"{sName}.jsonl", "w", encoding="utf-8") as vFile:
            for vDoc in pDb[sName].find().sort("_id", 1):
                vFile.write(json_util.dumps(vDoc, json_options=json_util.CANONICAL_JSON_OPTIONS) + "\n")
                nDocs += 1
        vCounts[sName] = nDocs
    vManifest = {
        "App": "MYFFAFIN",
        "Database": pDb.name,
        "Format": 1,
        "CreatedUtc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "Collections": vCounts,
        "TotalDocuments": sum(vCounts.values()),
    }
    (pOutDir / "manifest.json").write_text(json.dumps(vManifest, indent=2), encoding="utf-8")
    return vManifest


def main() -> int:
    sUri, sDb = os.environ.get("MONGODB_URI", ""), os.environ.get("MONGODB_DB", "DBMYFIN")
    if not sUri:
        print("MONGODB_URI is empty (set it in GitHub → Settings → Secrets → Actions).")
        return 1
    pOut = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
    vClient = MongoClient(sUri, appname="MYFFAFIN-backup", serverSelectionTimeoutMS=15000, tz_aware=True)
    vManifest = dump(vClient[sDb], pOut)
    for sName, n in vManifest["Collections"].items():
        print(f"  {sName:28s} {n:6d}")
    print(f"Total {vManifest['TotalDocuments']} documents from {sDb}")
    if not vManifest["Collections"]:
        print("No MYFFAFIN_ collections found: wrong database name or user has no read access.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

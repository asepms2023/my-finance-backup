# my-finance-backup (PRIVATE)

Backup mingguan database MY FINANCE (DBMYFIN) ke GitHub Actions Artifacts.
Repo ini **harus private**: artifact berisi seluruh data keuangan.

- Jadwal: setiap Minggu 02:00 WIB (+ bisa manual: Actions → Weekly backup → Run workflow)
- Hasil: Actions → run → bagian **Artifacts** → `myfinance-DBMYFIN-YYYY-MM-DD_HHMM` (disimpan 90 hari)
- Isi: `manifest.json` + satu file `.jsonl` per collection `MYFFAFIN_*`
- Secret: `MONGODB_URI_READONLY` (Settings → Secrets and variables → Actions), user database **read-only**

## Pulihkan
Unduh artifact (.zip), lalu dari folder `backend` repo my-finance (pastikan `.env` → `MONGODB_DB=DVMYFIN`):

    python -m scripts.restore_backup "D:\Downloads\myfinance-DBMYFIN-....zip"

Uji pemulihan ke DVMYFIN sekali sebelum go-live, lalu setiap 3 bulan.

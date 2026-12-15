# ERD dan kontrak data

**Data Owner/reviewer** {{isi}} · **Status** {{Draft/In Review}} · **Sumber** [PRD](PRD.md), [Architecture](ARCHITECTURE.md)

{{Buat Mermaid ER diagram untuk tabel/relasi yang relevan. Jika memakai MongoDB, catat bentuk dokumen, embedding/references dan aturan konsistensi. Untuk data virtual/read-only, catat sumber dan kontrak akses. Untuk artefak S3, cache Redis, dan dataset evaluasi, cantumkan key/lifecycle yang berlaku.}}

| Entitas/objek | Storage, owner dan sumber utama | PK/ID dan relasi | Akses, tujuannya dan R-ID | Retensi/penghapusan |
| --- | --- | --- | --- | --- |
| {{entitas}} | {{DB/S3/Snowflake/Redis dan owner}} | {{PK/FK/cardinality/cache key}} | {{role dan alasan}} | {{durasi, TTL dan metode}} |

| Entitas.field | Tipe/nullability dan constraint | Klasifikasi dan masking | Index/cluster/key dan alasan | Lineage |
| --- | --- | --- | --- | --- |
| {{isi}} | {{tipe/schema}} | {{level dan kontrol akses}} | {{query path}} | {{asal, transform, tujuan}} |

Untuk Sidal, catat generator root, dialek, schema/DDL, query, akses dan bidang data yang dihasilkan per sumber atau modul. Tandai data analytics read-only sesuai desain. Untuk Simona, atributkan setiap tabel dan migrasi ke modul pemilik serta catat proyeksi event lintas modul.

## Perubahan, migrasi, kualitas

{{Urutan expand/contract jika berlaku, kompatibilitas baca/tulis lama, backfill idempoten, audit, ketepatan waktu/kelengkapan, test rollback atau restore, serta backup. Jika tanpa penyimpanan, tulis N/A beralasan dan identifikasi kontrak data in/out. Dokumentasikan kontrol untuk prompt, log, data eval, dan referensi yang mungkin ikut tersimpan.}}

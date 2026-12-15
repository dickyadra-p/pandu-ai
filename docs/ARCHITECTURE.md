# Architectural Design

**Owner** {{isi}} · **Status** {{Draft/In Review}} · **Input** [PRD](PRD.md), [Risk Register](governance/RISK_REGISTER.md)

## Konteks dan keputusan

{{Masalah teknis terkait R-ID, opsi dan trade-off, pilihan runtime dan alasan. Tautkan DEC-ID. Buat diagram konteks Mermaid berisi aktor, komponen, penyedia eksternal, data flow, dan trust boundary.}}

| Komponen/asset | Tanggung jawab, kontrak dan owner | Scope data/hak | Kegagalan dan fallback |
| --- | --- | --- | --- |
| {{Golang/Python/React/n8n/service lain}} | {{API/event/schema, versi, R-ID}} | {{role dan pemilik izin}} | {{timeout, retry, idempotency, degradasi}} |

| Arus data | Dari → ke | Field/klasifikasi dan tujuan | Kontrol, retensi, lokasi, persetujuan |
| --- | --- | --- | --- |
| {{DF-001}} | {{komponen atau batas vendor}} | {{kategori dan referensi ERD}} | {{masking, izin, enkripsi, retensi, owner}} |

## Keputusan implementasi per kebutuhan

- **AI runtime** — {{ID/provider/endpoint, quota, versi prompt dan model, validasi schema, human-in-the-loop, fallback, kill switch, trace/biaya. Rujuk inventaris}}
- **Agen dan n8n** — {{tool allowlist, identity, auth, timeouts, approval sebelum aksi sensitif, replay, deduplikasi/idempotensi, audit}}
- **Persistence dan data** — {{S3, pilihan DB, Snowflake/Metabase, Redis TTL dan isolasi key, partition/index/migrasi sesuai ERD}}
- **Keamanan** — {{trust boundary, authn/authz, least privilege, secrets per env, akses provider, logging teredaksi, kontrol output dan model}}
- **Reliabilitas** — {{SLO, p95/p99 dan budget, observability dashboard, profiling, quota, concurrency, backpressure/rate limit, dependency health}}
- **Infrastruktur** — {{local, lokasi staging dan gap terhadap prod, production AWS/Kubernetes, namespace dan resource limit, autoscaling, deploy/rollback}}
- **Drift dan lifecycle** — {{monitor data/prompt/model, deprecation, fallback dan rollback, exit/retirement}}
- **Reuse** — {{referensikan registri aset internal di Project Context, versi yang dipakai dan sambungan ke project setup}}

Untuk Go, jelaskan bounded context dan pilihan Siboy atau Simona. Pada Simona, cantumkan ownership data setiap modul, event publik, lag, retry, idempotensi, dan pemeriksaan boundary. Untuk desain lintas repo yang ditulis melalui Context Circuit, tautkan sumber `sources/system-design/` yang tepat serta versi dan keputusan yang relevan.

Di G2, dokumentasikan trust boundary yang diubah dan siapa yang boleh membaca, menyetujui atau memicu efek samping. Untuk agent dengan aksi, catat titik pemeriksaan izin di jalur tulis, versi objek yang disetujui, perilaku retry, audit event dan fallback. Tautkan test serta kontrol ke [Standar Engineering](governance/ENGINEERING_STANDARD.md).

## Titik review G2

{{Perubahan schema atau kontrak yang harus selesai sebelum kerja paralel, risiko residual yang diajukan, syarat yang masih TBD, dan approver domain. Tautkan Decision Log dan Approval Log.}}

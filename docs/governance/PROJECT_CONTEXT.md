# Project Context

| Item | Isi |
| --- | --- |
| Proyek, repo, versi atau rilis target | {{isi}} |
| Fase aktif dan scope tulis | {{fase, direktori yang disetujui}} |
| Business Owner dan perwakilan pengguna | {{nama/peran, kontak internal}} |
| Wewenang PRD dan Intent | {{PM/Doc Owner, User Requester, approver bisnis/IT yang berlaku, approver outcome Intent, dasar delegasi}} |
| Wewenang planning dan execute | {{pemberi instruksi untuk tiap tahap, Lead reviewer Plan, pengganti dan rujukan delegasi}} |
| AI Engineer Lead dan AI Engineer | {{isi}} |
| Data Owner, QA, Security/Privacy, Infra/SRE | {{nama/peran atau N/A beralasan}} |
| On-call dan pengganti | {{isi saat ditunjuk}} |
| Anggaran, deadline, batas procurement | {{isi atau TBD}} |
| Data, klasifikasi, lingkungan, dan akses | {{referensi, tanpa credential}} |
| Aturan perusahaan yang relevan | {{tautan dan versi}} |
| Tier awal dan asumsi terbesar | {{tier, alasan, Risk ID}} |
| Profil kontrol AI | {{pilih semua PROF-ID yang berlaku, pemicu, scope, pemilik dan TBD}} |
| Batas kemampuan agent | {{direktori dan tools, runner lokal/staging, akses yang eksplisit}} |

## Rujukan sistem kerja

| Rujukan | Nilai |
| --- | --- |
| PRD resmi dan Registry | {{PRD ID@versi, tautan dan status terverifikasi}} |
| Context Circuit | {{workspace, template dan CLI pin, repo ID, rujukan Intent/Plan}} |
| Repo governance bersama dan delivery | {{repo/commit/path, data owner, pipeline dan batas akses}} |

Rujuk [kontrol minimum dan profil](CONTROL_PROFILES.md) untuk memilih profil, lalu tautkan keputusan applicability dan pemeriksaan wajib di [Risk Register](RISK_REGISTER.md).

## Pilihan stack

Setiap baris diisi `Dipakai`, `N/A`, atau `TBD` beserta alasan. Pilih komponen sesuai kebutuhan dan standar proyek.

| Domain | Pilihan SiCepat | Keputusan dan referensi |
| --- | --- | --- |
| Data analitik dan pelaporan | Snowflake, Metabase | {{warehouse/view, dashboard/source of truth}} |
| Service dan AI pipeline | Golang, Python | {{runtime, pembagian service, versi}} |
| UI | React dan Design System SiCepat | {{komponen dan versi}} |
| Storage objek | AWS S3 | {{bucket logis, klasifikasi, lifecycle, akses}} |
| Database utama | MariaDB, MongoDB, PostgreSQL | {{pilih per kebutuhan data}} |
| Cache | Redis | {{TTL, isolasi key, cache invalidation}} |
| Infrastruktur | Local, staging server kantor/AWS, production AWS dan Kubernetes | {{cluster/namespace logis, jalur rilis}} |
| LLM kandidat | Gemini Flash / Flash-Lite | {{keputusan, model ID, endpoint, region, quota dan versi}} |
| Automasi | n8n | {{workflow ID/versi, trigger, ACL dan batas efek samping}} |

## Aset internal yang digunakan ulang

| Aset | Referensi resmi dan versi | Pemilik, aturan pakai, status |
| --- | --- | --- |
| Siboy | {{isi}} | {{isi}} |
| Simona | {{versi template dan CLI Siboy}} | {{dipakai untuk beberapa bounded context dalam satu binary}} |
| Sidal | {{pin generator dan runtime; lokasi sidal.yaml}} | {{review query atau regenerasi berdasarkan repo}} |
| Silib | {{isi}} | {{isi}} |
| Context Circuit | {{isi}} | {{isi}} |
| Design System SiCepat | {{isi}} | {{isi}} |

# Persiapan dan referensi PRD SiCepat

PRD resmi mengikuti **SOP-PM-001** di ClickUp. Gunakan file ini untuk menyusun bahan dari BRD dan Problem Statement sebelum review PM. Setelah PRD resmi tersedia, tautkan versi yang sedang dipakai engineering dan ringkas hanya konteks yang dibutuhkan di repo. Gunakan struktur dan tabel resmi dari [template PRD SiCepat](https://gitlab.sicepat.tech/platform/agent-plugins/-/blob/dc534c3fc3620f0c69eb372e90edae23cec40c8c/plugins/sicepat-clickup/skills/prd/references/template_structure.md).

## Kendali dokumen

| Item | Nilai |
| --- | --- |
| Nama resmi | {{PRD - Business Capability - Document Title}} |
| Document ID, revisi dan status | {{PRD-SYSTEM-YYYY-SEQ, versi, status dari sumber}} |
| Jenis dan Primary System | {{New Product atau New Features, sistem utama}} |
| Business Capability, aplikasi dan target release | {{isi berdasarkan placement yang disepakati}} |
| PM, FDE, Tech Lead, System Owner dan pihak bisnis | {{role/nama yang telah ditunjuk}} |
| ClickUp Doc, Registry Task dan bukti approval bisnis/IT | {{tautan atau Pending, dicatat setelah tersedia}} |
| Sumber discovery dan change request | [BRD](BRD.md), [Problem Statement](discovery/PROBLEM_STATEMENT.md), {{EVD-ID/CR-ID}} |

## Checklist preflight Registry PRD

Untuk proyek yang sudah memiliki tujuan ClickUp, jalankan pemeriksaan dengan akses baca sebelum membuat Doc atau Registry task. Gunakan list tujuan yang tepat untuk `New Product` atau `New Features`.

| Pemeriksaan | Kriteria lulus | Bukti proyek |
| --- | --- | --- |
| Tujuan dan status awal | Workspace, space, Documentation Hub dan list cocok dengan PRD Kind. Status awal diambil dari konfigurasi list tujuan | {{Registry-list, workspace/list URL dan ID, status awal, tanggal cek}} |
| Business Capability | Field bertipe Dropdown tersedia di list tujuan. Opsi capability yang disepakati dapat dipilih | {{Business-capability, field ID, label opsi, option ID jika tersedia}} |
| Doc Owner | Field bertipe People tersedia di list tujuan. PM penanggung jawab sudah dikonfirmasi dan dapat dipilih | {{Doc-owner, field ID, PM terkonfirmasi, rujukan penunjukan}} |
| Hasil preflight | Ketiga pemeriksaan di atas punya bukti dari tujuan yang sama | {{Pass, Pending, Blocked, atau Not run, reviewer, tanggal, dan rujukan bukti}} |

Periksa kedua field sebagai bagian wajib dari SOP meski ClickUp mengembalikan `required: false`. Verifikasi ID pada list tujuan, termasuk field yang diwarisi. Catat `Pending` bila akses, tujuan, atau nilai belum terkonfirmasi. Catat `Blocked` bila list tujuan terverifikasi belum menyediakan field, tipe, atau opsi yang dibutuhkan. Untuk perbaikan konfigurasi, siapkan usulan ke Tech Lead dan EPO Admin agar definisi field existing ditautkan ke list tujuan. Ulangi pemeriksaan setelah perubahan disetujui dan diterapkan oleh pemilik konfigurasi.

Publikasi PRD resmi mensyaratkan preflight live `Pass` pada tujuan yang sama dan otorisasi penulisan melalui alur resmi. Untuk latihan lokal, catat preflight live `Not run` serta hasil fixture `synthetic`. Setelah penulisan, catat ID dan revisi PRD, URL Doc/Registry dan persetujuan bisnis/IT sebelum menutup G1. [Bukti gate](governance/GATE_EVIDENCE.md) · [SOP-PM-001](https://app.clickup.com/9018427820/docs/8crmjdc-112598/8crmjdc-2992278) · [SOP-CLK-002](https://app.clickup.com/9018427820/docs/8crmjdc-112598/8crmjdc-2988038)

## Bahan untuk halaman resmi

| Halaman SOP | Bahan yang disiapkan dan referensi |
| --- | --- |
| 1 · Main Page | {{Document Control, Project Information, Executive Summary, output dan manfaat, indeks subpages}} |
| 2 · Description | {{konteks dan dependensi proses}} |
| 3 · Problem Statement | {{pain points, akar masalah dan EVD-ID}} |
| 4 · Objectives | {{tujuan primer, sekunder dan OUT-ID}} |
| 5 · Scope | {{in, out, asumsi, constraint dan batas AI}} |
| 6 · Success Metrics & KPIs | {{baseline, target, metode dan horizon pengukuran}} |
| 7 · User Stories & Requirements | {{persona, story, acceptance Given/When/Then, aturan bisnis dan traceability}} |
| 8 · Non-Functional Requirements | {{kualitas, latency, ketersediaan, security, scale, akses, biaya dan compliance}} |
| 9 · User Interface & Design | {{UI/UX plan, flow, mockup, aksesibilitas dan fallback, jika berlaku}} |
| 10 · Technical Specifications | {{referensi Architecture/ERD, API, data, integrasi atau TBD}} |
| 11 · Dependencies & Risks | {{risiko, dependency owner, opsi, mitigasi dan rollback}} |
| 12 · Timeline & Milestones | {{milestone dan kriteria lanjut}} |
| 13 · Target Audience | {{segmen, akses, pelatihan dan adopsi}} |
| 14 · Implementation Plan | {{pendekatan, test, UAT, rollout dan komunikasi, rujuk Plan Context Circuit saat ada}} |
| 15 · Approvals & Version History | {{approval bisnis/IT, riwayat revisi dan lampiran referensi}} |

## Requirement yang dirujuk engineering

| REQ-ID / US-ID | AC-ID dan kondisi terukur | B-ID / OUT-ID | TC-ID atau referensi | Versi PRD dan disposisi |
| --- | --- | --- | --- | --- |
| {{REQ-001 / US-001}} | {{AC-001.1, Given/When/Then}} | {{B-ID / OUT-ID}} | {{TC-ID atau Pending}} | {{draft, versi approved atau CR}} |

Pakai ID resmi setelah tersedia. Untuk data lama yang memakai `R-*`, rekam alias eksplisit ke `REQ-*` di [Traceability](governance/TRACEABILITY.md). Batas input, output, tindakan agent, review manusia, abstain, fallback, dan feedback tetap menjadi requirement atau batas produk yang bisa ditelusuri.

## Serah terima

PM mengelola Doc dan Registry melalui alur resmi. Catat bukti preflight pada checklist di atas dan rujuk approval PRD di [Approval Log](governance/APPROVALS.md). Untuk pekerjaan yang memakai Intent dan Plan, lihat [Integrasi SiCepat](governance/INTEGRATION.md).

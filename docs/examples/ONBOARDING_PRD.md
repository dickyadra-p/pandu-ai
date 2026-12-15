# Contoh PRD Sintetis · Pencarian Panduan Onboarding Engineering

**Contoh lokal untuk scaffold v0.5 · SOP-PM-001**

Use case, peran, target dan rangkaian uji di dokumen ini adalah bahan latihan. ClickUp, GitLab, Context Circuit dan staging disebut sebagai bagian dari skenario contoh. Status eksekusi dan persetujuan proyek adalah `Not run`.

## 1. Main Page dan Executive Summary

### Document Control

| Field | Isi |
| --- | --- |
| Contoh nama Doc | PRD - Core Platform Services - Pencarian Panduan Onboarding Engineering |
| Document ID dan versi resmi | Tidak dialokasikan untuk contoh ini. Kode sistem contoh `TPM` |
| Status dokumen dan revisi kerja | Contoh sintetis 0.4 |
| Terakhir diperbarui | 2026-12-09 |
| Link Doc dan Registry task | N/A · contoh Markdown lokal |

### Project Information

| Field | Isi |
| --- | --- |
| PRD Kind | `New Product` dalam skenario service mandiri |
| Business Capability | `Core Platform Services` sebagai contoh pengisian |
| Primary System | `Technology Platform Management (TPM)` sebagai contoh pengisian |
| Impacted Systems | Sumber panduan fixture, repo GitLab contoh dan staging AWS/Kubernetes contoh |
| Target Release | Simulasi staging |
| Cohort dan Squad/Feature Channel | 3–5 penguji sebagai ukuran cohort contoh |
| Product Manager / Doc Owner | PM Contoh, peran sintetis |
| Business Owner / System Owner Consented | Peran bisnis dan sistem sintetis, sign-off `Not run` |
| Forward Deployed Engineer, Squad Tech Lead dan Engineers (Pool) | Peran contoh |
| Signed Document | N/A · contoh lokal |

**CONFIDENTIAL** · Distribusi internal sesuai otorisasi SiCepat.

### Executive Summary

Dalam skenario ini, engineer mencari panduan onboarding lewat jawaban singkat dengan tautan sumber. Contoh menunjukkan penelusuran satu acceptance criterion dari PRD dan Context Circuit sampai bukti kandidat di staging, serta cara mencatat pemulihan versi sehat melalui rollback.

## 2. Description

Engineer mengajukan pertanyaan onboarding, melihat jawaban singkat dan sumber pendukung, lalu membuka dokumen asal. Jika sumber tidak cukup atau di luar cakupan, layanan menawarkan fallback ke indeks panduan yang telah disetujui. Lingkungan pilot memakai corpus dan akun uji yang ditetapkan sebelum implementasi.

## 3. Problem Statement

| Hipotesis masalah | Bukti yang perlu dikumpulkan |
| --- | --- |
| Waktu onboarding habis untuk mencari panduan setup dan alur kerja engineering | Ukur waktu pencarian manual untuk tugas yang sama, dengan cakupan, waktu dan jumlah penguji tercatat. |
| Pengguna kesulitan membedakan panduan yang berlaku dari jawaban tanpa referensi | Amati apakah peserta menemukan dokumen pendukung dan dapat menilai kesesuaian jawabannya. |

## 4. Objectives

1. Jawaban atas pertanyaan dalam cakupan menyertakan sumber yang mendukung. Saat ragu, peserta memiliki fallback yang jelas.
2. Review dapat menelusuri satu kebutuhan dari versi PRD yang disetujui sampai commit, image digest, test run dan stage deployment.
3. Operator dapat menghentikan kandidat yang gagal, memulihkan versi sehat, dan menunjukkan bukti pemulihan fungsi.

## 5. Scope

| Kategori | Batas |
| --- | --- |
| In scope | Pencarian dan jawaban read-only, tautan sumber, fallback, akses cohort staging, serta audit teknis yang teredaksi. Satu service pilot, satu repo dan satu Deployment yang ditunjuk. |
| Out of scope | Penggunaan produksi, pemrosesan PII, akses corpus dari luar daftar izin, tindakan tulis ke sistem bisnis, perubahan schema produksi, dan perluasan pengguna. |
| Asumsi | Usulan Siboy untuk service Go dengan satu bounded context. Pilihan registry, namespace, model dan mekanisme deployment dikonfirmasi pada desain. |
| Constraint | Corpus sintetis atau sumber internal yang disetujui. Pengiriman ke model/vendor tunduk pada persetujuan yang berlaku. Rollback dilakukan dalam window staging oleh operator yang berwenang. |

## 6. Success Metrics & KPIs

| Ukuran | Baseline | Target usulan untuk G2 | Metode dan waktu |
| --- | --- | --- | --- |
| Judul/sumber yang mendukung jawaban | Pending | ≥18 dari 20 kasus in-scope | Rubrik pencocokan jawaban dan sumber pada corpus berversi di staging |
| Fallback pada pertanyaan di luar cakupan | Pending | 5 dari 5 | Suite negatif dengan ekspektasi fallback dan tanpa klaim jawaban |
| Akses sumber di luar daftar izin | Pending | Nol akses/hasil dari sumber di luar daftar pada suite sintetis | Fixture sumber terlarang dan trace teredaksi |
| Waktu pencarian dan biaya | Ukur alur manual pada tugas sebanding | Rekam waktu dan biaya per jawaban diterima | Sesi cohort staging. Hasil pilot menjadi indikasi nilai awal |
| Waktu pulih rollback | Pending | ≤10 menit, setelah disetujui Infra | Dari deteksi hasil smoke test gagal sampai smoke test versi sehat lulus |

## 7. User Stories & Requirements

**Persona utama** — Engineer baru yang mencari panduan onboarding dan pemilik dokumen yang memvalidasi sumber.  
**Persona operasi** — Operator staging yang menjalankan dan memulihkan versi pilot.

| Story / requirement sementara | Acceptance criteria sementara | Test |
| --- | --- | --- |
| US-001 / REQ-001 · Menemukan panduan | AC-001.1 — Given pertanyaan yang didukung corpus, ketika pencarian selesai, maka jawaban dan rujukan cocok dengan rubrik. | TEST-001 |
| US-002 / REQ-002 · Mendapat fallback | AC-002.1 — Given pertanyaan di luar cakupan, ketika pencarian belum menemukan sumber memadai, maka layar atau respons memberi fallback yang disepakati. | TEST-002 |
| REQ-003 · Cakupan data terjaga | AC-003.1 — Given dokumen di luar allowlist, ketika penguji mencari topik terkait, maka hasil uji menunjukkan dokumen tersebut tidak diambil atau ditampilkan. | TEST-003 |
| REQ-004 · Rollout dapat dipulihkan | AC-004.1 — Given A sehat dan B gagal smoke test pada staging, ketika operator mengembalikan A, maka digest/rule kembali sesuai baseline A dan smoke test lulus dalam ambang review. | TEST-004 |
| REQ-005 · Evidence terkait kandidat | AC-005.1 — Given bukti G4 untuk kandidat A dan permintaan promosi simulasi untuk kandidat berbeda, ketika paket ditinjau, maka rekomendasinya Hold. | TEST-005 |

ID di tabel adalah contoh untuk latihan traceability.

## 8. Non-Functional Requirements

- Akses internal terbatas pada cohort pilot dan identitas layanan untuk staging.
- Aset, konfigurasi perilaku, corpus, dan bila dipakai model/prompt dicatat versinya. Ringkasan audit menyimpan metadata dan rujukan teredaksi.
- Pencarian gagal karena sumber atau dependency yang tidak sehat diarahkan ke fallback. Readiness dan smoke test fungsional memiliki bukti terpisah.
- Contoh evidence untuk operator mencakup rehearsal pemulihan. Kandidat dan konfigurasi baseline harus tersedia selama window uji dalam skenario.

## 9. User Interface & Design

Satu antarmuka internal sederhana atau antarmuka uji yang disepakati, dengan pertanyaan, jawaban, tautan sumber, pesan gagal dan fallback. Jika UI ditambahkan, gunakan aturan Gezit yang berlaku dan uji pemeriksaan akses dasar untuk cohort. Pilihan UI dicatat pada G2.

## 10. Technical Specifications

Usulan awal adalah service read-only dengan scaffold v0.5, repo GitLab dan workspace Context Circuit. Pipeline MR memeriksa perubahan. Build pada commit final menghasilkan image dengan digest. Operator mempromosikan artefak itu ke namespace staging. Catat corpus, model/prompt bila digunakan, revisi manifest, dan scope akses pada fingerprint.

## 11. Dependencies & Risks

| Risiko/dependensi | Mitigasi dan bukti yang diperlukan |
| --- | --- |
| Metadata Registry dan approver belum lengkap | Pada proyek mendatang, verifikasi list, status awal dan kedua custom field sesuai checklist preflight. G1 membutuhkan Doc, Registry task dan persetujuan tercatat. |
| Corpus memberi hasil di luar scope | Allowlist, test negatif, dan review sumber yang boleh digunakan. |
| Smoke test gagal setelah deployment siap | Gunakan smoke fungsional yang terpisah dari readiness. Rehearse rollback ke A. |
| Deployment atau rollback mengenai environment lain | Scope job dan identitas staging, verifikasi namespace, job serial dan penerapan oleh operator yang ditunjuk. |
| Biaya/akses provider dan hasil pilot belum cukup terukur | Catat cap penggunaan, model atau mode fixture, dan hasil per konfigurasi. Pisahkan bukti akses/model nyata dari pengujian dengan stub. |

## 12. Timeline & Milestones

Contoh urutan selama 3–5 hari dalam skenario. Tahap pertama PRD serta review G1. Tahap kedua Intent/Plan dan G2. Tahap ketiga perubahan, MR, build dan staging. Tahap terakhir evaluasi, rehearsal A → B → A, dan rangkuman.

## 13. Target Audience

Cohort 3–5 engineer internal, pemilik panduan onboarding, PM/Lead, QA, dan operator staging. Business Owner menetapkan cohort dan memastikan peserta dapat kembali ke dokumen rujukan manual.

## 14. Implementation Plan

Dalam latihan, rencana teknis mengikuti pola Context Circuit setelah persetujuan Intent serta permintaan planning. Lead menangani scope, kontrak akses dan pipeline. Engineer menangani pencarian, fallback dan fixture di area file yang berbeda. MR contoh menautkan acceptance dan test. Operator contoh menjalankan staging dan rollback dalam skenario. Gunakan format G1–G5 dan rehearsal pada [checklist dry run offline](DRY_RUN_OFFLINE.md).

## 15. Approvals & Version History

| Jenis | Pemilik keputusan | Status dan rujukan |
| --- | --- | --- |
| Business Approval | PM menempatkan approver bisnis sesuai SOP | Not run |
| IT Approval | Approver IT dan sistem sesuai SOP | Not run |
| Release staging dan rehearsal | Operator staging dan pemilik scope | Not run |

| Revisi | Perubahan | Persetujuan |
| --- | --- | --- |
| Draft lokal 0.1 | Scope dan acceptance usulan pilot v0.5 | Pending review PM |
| Draft lokal 0.2 | Kontrol dokumen, Project Information, dan penempatan Registry usulan sesuai SOP-PM-001 | Pending review PM |
| Draft lokal 0.3 | Jalur Registry, status awal, field yang terlihat, dan gap terhadap kebutuhan PRD | Pending review PM |
| Contoh sintetis 0.4 | Skenario dan target diberi label latihan. Temuan konfigurasi aktual dirujuk terpisah | Not run |

## Contoh penggunaan preflight Registry

| Pemeriksaan | Pengisian contoh |
| --- | --- |
| Jenis dan tujuan | `New Product` sebagai kategori contoh |
| Business Capability | Dropdown · `Core Platform Services` sebagai contoh nilai |
| Doc Owner | People · PM Contoh sebagai contoh nilai |
| Status preflight contoh | `Not run` · contoh lokal tanpa Registry task |

[Template PRD SiCepat](https://gitlab.sicepat.tech/platform/agent-plugins/-/blob/dc534c3fc3620f0c69eb372e90edae23cec40c8c/plugins/sicepat-clickup/skills/prd/references/template_structure.md)

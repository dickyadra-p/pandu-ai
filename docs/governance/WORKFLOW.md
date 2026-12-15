# Standar workflow AI Engineering SiCepat

**Status dokumen** — Usulan untuk adopsi internal. Ikuti [integrasi PRD dan Context Circuit](INTEGRATION.md) untuk artefak resmi serta titik handoff. AI Engineer Lead menetapkan pemilik, reviewer, dan jalur keputusan proyek sesuai kebijakan SiCepat yang berlaku. [Rujukan eksternal](REFERENCES.md) mendasari pemetaan kontrol.

## Alur dan keputusan

```mermaid
flowchart LR
  A["Discovery · G1"] --> B["Design · G2"]
  B --> C["Build · G3"]
  C --> D["Evaluation · G4"]
  D --> E["Deploy · G5"]
  E --> F["Operate dan ukur outcome"]
  D -->|"Perbaikan atau uji ulang"| C
  F -->|"Temuan atau perubahan material"| A
```

| Gate | Bukti minimum | Peran yang memutuskan |
| --- | --- | --- |
| G1 · Discovery | Problem Statement, BRD dan PRD resmi SOP-PM-001 konsisten. Rujuk [preflight Registry](../PRD.md#checklist-preflight-registry-prd), versi PRD, dan bukti approval bisnis/IT. Baseline terukur atau rencana ukur disetujui dengan keterbatasan jelas. Target, readiness SDM/cost/scope/culture, pembanding nilai awal, owner, tier dan profil awal tercatat | Business Owner menyetujui problem dan kedua dokumen bersama perwakilan pengguna. Lead menyetujui kelayakan dan tier awal |
| G2 · Design | Arsitektur dan ERD, atau N/A beralasan, kontrol minimum dan profil yang berlaku, ambang kualitas dan nilai, risiko residual, project setup/skills, desain UI jika relevan, dataset/rubrik dan ambang evaluasi, serta Plan Context Circuit yang telah dipresentasikan untuk paket kerja yang berlaku | Lead menyetujui desain. Business Owner menyetujui target penerimaan. Data Owner, Security/Privacy, dan Infra/SRE menyetujui kontrol di domainnya jika berlaku |
| G3 · Build | Kandidat dengan commit/artifact yang dapat diidentifikasi. Review rekan, checks per PR, status task, perubahan, keputusan, dan findings tercatat. Kandidat siap di staging | Lead mengesahkan kandidat. Jika Lead yang menulis perubahan, Engineer melakukan review rekan. Reviewer domain ikut jika kontrolnya berubah. Eksekusi mengikuti permintaan execute yang eksplisit |
| G4 · Evaluation | Matriks requirement-test lengkap, bukti kandidat yang sama, uji AI dan teknis yang berlaku, uji skenario bisnis/UAT, hasil audit, kapasitas dan rekomendasi release | Lead menyetujui kualitas, Business Owner menerima UAT, QA atau reviewer yang ditunjuk meninjau bukti. Security/Privacy dan Infra/SRE menyetujui hasil di domainnya jika berlaku |
| G5 · Deploy | G4 untuk kandidat yang sama, rencana rollout/rollback yang sudah direhearsal, monitoring, on-call, mitigasi, bukti nilai dan keputusan pilot atau rollout untuk scope yang jelas | Business Owner memberi persetujuan rilis bisnis, Lead memberi persetujuan teknis, Infra/SRE atau release owner mengotorisasi dan menjalankan rilis. Security/Privacy ikut jika ada risiko di domainnya |

- Status gate `Pending`, `Approved`, `Blocked`, atau `Superseded`. Tautkan bukti, identitas dan keputusan eksplisit setiap approver di [Approval Log](APPROVALS.md). Agent menyiapkan bukti, menguji asumsi yang menentukan, dan merekomendasikan status. Pemilik keputusan menyetujui atau menolak secara eksplisit sesuai [Cara Membahas Keputusan](DECISION_PRACTICE.md).
- Kegagalan kontrol wajib memblokir gate dan menghasilkan rekomendasi No-Go untuk scope rilis yang dinilai. Bukti wajib yang hilang atau usang menahan persetujuan dan menghasilkan Hold di G5. Nilai yang belum terukur dapat diuji melalui pilot terbatas setelah kontrol dan syarat pilot terpenuhi. Rinci keputusan di [Go/No-Go](../deploy/GO_NO_GO.md). Untuk pengecualian kontrol nonkritis yang memang diperbolehkan kebijakan, simpan alasan, risiko residual, mitigasi, owner, expiry, dan persetujuan Lead serta pemilik domain di [Risk Register](RISK_REGISTER.md). Akses data, syarat keamanan atau keselamatan yang bersifat wajib, keputusan produksi, dan kemampuan rollback memerlukan bukti penuh. Ambang gagal hanya bisa berubah melalui keputusan baru dan evaluasi ulang.
- N/A memerlukan alasan, reviewer dan bukti applicability sebelum gate dinyatakan lulus. Gate bergantung pada persetujuan tahap sebelumnya yang masih berlaku.

Gunakan [Bukti Gate](GATE_EVIDENCE.md) untuk menentukan bukti minimum per transisi. Pada gate live, cocokkan mode `live`, sumber, revisi/fingerprint, environment, scope, masa berlaku dan keputusan manusia. Simpan hasil pemeriksaan fixture sebagai `synthetic`. Gunakan [Standar Engineering](ENGINEERING_STANDARD.md) untuk check MR, staging, audit, TDD dan promosi artefak.

## Peran

- **Business Owner** memiliki proses, biaya/manfaat, target outcome, keputusan bisnis, dan adopsi. Perwakilan pengguna memvalidasi proses dan UAT.
- **AI Engineer Lead** memimpin konsultasi, pilihan teknis, pembagian kerja, review risiko, verifikasi evidence, dan keputusan teknis.
- **AI Engineer** membuat artefak, mengimplementasikan tugas, menguji, mengaitkan bukti, dan melakukan review silang.
- **Data Owner, Security/Privacy, QA, Infra/SRE** ditunjuk sesuai proyek sebagai pemilik data/kontrol, reviewer, atau operator. Tetapkan nama atau kelompok sah dan penggantinya di [Project Context](PROJECT_CONTEXT.md). Proyek dengan dua engineer tetap bisa melibatkan reviewer domain.
- **Agent** merangkum, mengajukan Q&A, memperbarui file dalam scope, menyiapkan rekomendasi, dan menjalankan pemeriksaan lokal yang diizinkan. Persetujuan, penerimaan risiko, dan tindakan produksi ada pada manusia yang berwenang.

## Tier risiko awal

Pilih tier tertinggi yang terpenuhi. Lead mengonfirmasi dengan pemilik kontrol terkait. Jika paparan belum jelas, gunakan kontrol tier tertinggi yang mungkin sampai pertanyaan terjawab.

| Tier | Contoh pemicu | Kontrol tambahan di atas baseline |
| --- | --- | --- |
| 1 · Terbatas | Penggunaan internal, data publik atau sintetis, bantuan baca saja, dampak kecil dan mudah dibalik | Pemeriksaan baseline termasuk eval relevan, fallback manusia, logging minimal, dan release record |
| 2 · Terkendali | Data internal rahasia, output ke pelanggan yang dibatasi, integrasi read-only dengan data pribadi yang sudah disetujui, atau aksi internal yang reversibel dan membutuhkan konfirmasi manusia | Review domain, eval kasus tepi per segmen yang terdampak, pilot terbatas, log tindakan, batas akses/biaya, dan eskalasi insiden |
| 3 · Tinggi | Data pribadi sensitif/skala besar atau skenario yang berpotensi merugikan hak, pembayaran, klaim, atau keputusan ketenagakerjaan secara material. Aksi agent dengan dampak luas/sulit dibalik juga masuk tier ini | Review independen domain, keputusan manusia sebelum dampak material, penilaian dampak bersama Privacy bila berlaku, rehearsal rollback, dampak kegagalan tiap kelompok terdampak, pemantauan lebih rapat, dan evaluasi ulang setelah perubahan material |

## Kontrol minimum dan profil

Gunakan [kontrol minimum dan profil AI](CONTROL_PROFILES.md) sebagai rujukan. Catat pilihan profil sementara pada G1. Tinjau per kontrol pada G2 dan ikat bukti kandidat pada G4. Jika sebuah use case menyentuh beberapa profil, penuhi kombinasi kontrol yang berlaku. Perkecil scope bila perlu dan tinjau ulang evidence untuk scope itu.

## Umpan balik dan perubahan

Kebutuhan atau outcome berubah → buka ulang Discovery. Data, provider/model, prompt sistem, alat atau hak akses, kebijakan guardrail, kontrak, atau pola deployment berubah material → buka ulang review Design. Perubahan implementasi → perbarui Build dan ulangi test terdampak. Catat keputusan, dampak ke requirement/risk/test, dan persetujuan lama yang disupersede. Tautkan G4 dan G5 yang baru ke kandidat baru sebelum produksi. Perbaikan pascarilis mengikuti jalur yang sama sesuai dampaknya.

Secara konseptual, pemilik/kebijakan adalah **Govern**, Discovery dan Design adalah **Map**, Evaluation dan monitoring adalah **Measure**, dan mitigasi, release, serta respons insiden adalah **Manage**. [NIST AI RMF](https://airc.nist.gov/airmf-resources/airmf/)

# Scaffold AI Governance SiCepat

> Versi 0.6.0 P1 · Paket final scaffold. Gunakan nama, target, persetujuan dan bukti dari proyek yang mengadopsinya.

Untuk repo yang akan mengadopsi scaffold, mulai dari [checklist adopsi proyek](docs/governance/PROJECT_ADOPTION_CHECKLIST.md). Checklist menautkan pemilihan profil, handoff SOP PRD dan Intent–Plan, verifikasi GitLab, serta review G4/G5.
Bukti Pass, Hold dan No-Go onboarding sudah dibundel bersama [laporan runner GitLab resmi](docs/examples/ci/official-runner/Hasil-Uji-Runner-GitLab-Resmi-Profile-Eval-301867.md).

## Kepemilikan repo

| Komponen | Dikelola di |
| --- | --- |
| Template, prompt, profil kontrol, kontrak bukti dan runner evaluasi offline | Repo scaffold ini |
| Skill `sicepat-testing`, workflow tes yang dibawanya, dan distribusi skill | Lane skill testing. Proyek dapat merujuk laporan tes dari lane itu sebagai bukti dengan versi dan scope yang tercatat. |
| CLI, workspace dan record Intent–Plan native | Context Circuit. Scaffold menyimpan rujukan versi, keputusan, dan bukti handoff di dokumen proyek. [Kontrak integrasi](docs/governance/INTEGRATION.md) |

Untuk simulasi G1–G5, berikan fixture Context Circuit yang dipin sebagai input eksternal. Runner evaluasi profil bisa dijalankan tanpa fixture atau CLI tersebut. [Dry run G1–G5](docs/examples/DRY_RUN_OFFLINE.md) · [Dry run profil](docs/examples/PROJECT_EVAL_OFFLINE.md)

## Review scaffold

Buka [workflow dan persetujuan](docs/governance/WORKFLOW.md) untuk meninjau alur tim, lalu baca [integrasi PRD dan Context Circuit](docs/governance/INTEGRATION.md) dan lihat [katalog prompt per dokumen](docs/prompts/INDEX.md) untuk mencocokkan template dengan promptnya. [Contoh sintetis](docs/examples/SYNTHETIC_WALKTHROUGH.md) memperlihatkan cara satu kebutuhan ditelusuri hingga evaluasi dan pengukuran hasil.

Gunakan [cara membahas keputusan](docs/governance/DECISION_PRACTICE.md) untuk Q&A dan rekomendasi agent, [kontrol minimum dan profil](docs/governance/CONTROL_PROFILES.md) untuk memilih pemeriksaan, dan [Go/No-Go](docs/deploy/GO_NO_GO.md) untuk menilai kandidat serta scope dari bukti dan nilai bisnis.

[Standar engineering dari PR sampai rilis](docs/governance/ENGINEERING_STANDARD.md) memetakan security-focused engineering, TDD, audit defensif, CI/CD, check wajib dan bukti tiap gate. [Contoh PR sampai canary](docs/examples/PR_TO_DEPLOY.md) menunjukkan penerapannya pada fitur agent yang menyimpan draf internal.

Gunakan [format dan validator bukti gate](docs/governance/GATE_EVIDENCE.md) sebelum transisi, serta [referensi GitLab CI/CD dan rollback](docs/examples/ci/CI_CD.md) saat menyiapkan jalur rilis proyek.

Untuk latihan dan regresi, gunakan [dry run offline satu perintah](docs/examples/DRY_RUN_OFFLINE.md). Contoh itu mencakup evaluasi per profil, baseline, ROI dan A → B → A.

Untuk proyek dengan `PROF-RAG`, coba [suite evaluasi RAG offline](docs/examples/RAG_EVAL_OFFLINE.md). Setelah demo, siapkan kasus dan adapter milik proyek dengan [prompt Evaluation Design](docs/prompts/design/EVALUATION.md).

Untuk kontrak serving, coba [suite inference offline](docs/examples/INFERENCE_EVAL_OFFLINE.md) pada fixture onboarding. Runner memeriksa versi model efektif, schema request/response, dan toleransi output.

Untuk fitur dengan `PROF-ACTION`, coba [suite agentic offline](docs/examples/AGENTIC_EVAL_OFFLINE.md) pada fixture checklist onboarding. Runner memeriksa izin tool, approval, perubahan state, dan idempotensi retry.

Untuk proyek harness, coba [suite harness offline](docs/examples/HARNESS_EVAL_OFFLINE.md) pada fixture onboarding. Runner memeriksa isolasi state, urutan replay, dan perilaku saat grader gagal.

Untuk proyek klasifikasi ML/DL, coba [suite ML/DL offline](docs/examples/ML_DL_EVAL_OFFLINE.md) pada fixture onboarding. Runner memeriksa lineage, split anti-leakage, dan metrik tiap kelas.

Jalankan [dry run suite proyek](docs/examples/PROJECT_EVAL_OFFLINE.md) untuk menggabungkan suite yang dipilih, bukti G4, dan rekomendasi lokal dengan satu perintah.

[Job evaluasi profil GitLab](docs/examples/ci/CI_CD.md) menjalankan manifest yang sama pada stage test dan menyimpan bukti G4 serta rekomendasi Go/No-Go.

## Saat ada konteks proyek

Saat intake, perubahan scope, atau menentukan pekerjaan berikutnya, minta agent membaca [PROJECT_ADAPTATION.md](PROJECT_ADAPTATION.md) dan konteks proyek. Mode REVIEW menghasilkan satu usulan PR dengan gap, scope, kriteria selesai, dan bukti yang diperlukan.

1. Siapkan salinan scaffold di repo proyek saat adopsi dimulai. Untuk repo aktif, gabungkan `README.md`, `CONTRIBUTING.md`, dan `SECURITY.md` dengan dokumen yang sudah berlaku.
2. Pilih satu file yang sudah ada di katalog, lalu salin blok dari prompt pasangannya. Isi konteks atau rujukan bukti yang diizinkan. Jika agent tidak memiliki akses repo, sertakan isi file yang ingin disesuaikan.
3. Pilih `REVIEW` untuk usulan. Pilih `EDIT` bila agent boleh mengubah file target itu. Pindah ke dokumen berikutnya setelah sumber yang diperlukan tersedia. Rekam keputusan manusia di [Approval Log](docs/governance/APPROVALS.md) dan alasannya di [Decision Log](docs/build/DECISION.md).

## Workflow

| Fase | Artefak utama | Hasil review manusia |
| --- | --- | --- |
| Discovery | [Problem Statement](docs/discovery/PROBLEM_STATEMENT.md), [BRD](docs/BRD.md), [PRD](docs/PRD.md), [bukti dan Q&A](docs/discovery/EVIDENCE.md) | Sepakat atas masalah, baseline, target, dan batas rilis |
| Design | [Architecture](docs/ARCHITECTURE.md), [ERD](docs/ERD.md), [Project Setup](docs/design/PROJECT_SETUP.md), [Skills](docs/design/SKILLS.md), [Evaluation](docs/design/EVALUATION.md), [Implementation Plan](docs/design/IMPLEMENTATION_PLAN.md), [UI/UX](docs/design/UI_UX_PLAN.md) jika relevan | Desain, kontrol, ambang evaluasi, dan sprint siap |
| Build | [CONTRIBUTING](CONTRIBUTING.md), [Tasklist](docs/build/TASKLIST.md), [Backlog](docs/build/BACKLOG.md), [Changelog](docs/build/CHANGELOG.md), [Decision](docs/build/DECISION.md), [SECURITY](SECURITY.md) | Perubahan lolos review dan kandidat rilis bisa diuji |
| Evaluation | [Test Plan](docs/evaluation/TEST_PLAN.md), [Capacity Plan](docs/evaluation/CAPACITY_PLAN.md), [Security Assessment](docs/evaluation/SECURITY_ASSESSMENT.md), [Audit](docs/evaluation/AUDIT.md), [Results](docs/evaluation/RESULTS.md) | Hasil uji dan temuan ditinjau untuk kandidat yang sama |
| Deploy & Operate | [Release Plan](docs/deploy/RELEASE_PLAN.md), [Go/No-Go](docs/deploy/GO_NO_GO.md), [Runbook](docs/deploy/RUNBOOK.md), [Outcome Review](docs/deploy/OUTCOME_REVIEW.md) | Keputusan produksi, handover on-call, dan jadwal pengukuran outcome |

[Aturan workflow](docs/governance/WORKFLOW.md) menjelaskan tier risiko, persetujuan dan alur perubahan. Gunakan [AI Inventory](docs/governance/AI_INVENTORY.md), [Risk Register](docs/governance/RISK_REGISTER.md), dan [Traceability Matrix](docs/governance/TRACEABILITY.md) lintas fase. BRD, PRD, ERD, dan Architecture berada langsung di `docs/`. Dokumen lain mengikuti folder fase atau folder lintas fase. `README.md`, `CONTRIBUTING.md`, dan `SECURITY.md` berada di root repo.

## Template profil proyek

- Nama proyek, produk, pengguna, dan pemilik proses bisnis — {{isi setelah Discovery}}
- Requirement dan target rilis — [PRD](docs/PRD.md)
- Komponen, data, dan dependensi — [Architecture](docs/ARCHITECTURE.md)
- Pemilik teknis, data, dan on-call — [Project Context](docs/governance/PROJECT_CONTEXT.md)

## Template petunjuk menjalankan proyek

| Kebutuhan | Instruksi yang diisi dari repo atau runtime resmi |
| --- | --- |
| Prasyarat dan versi | {{toolchain dan versi yang didukung}} |
| Local setup | {{langkah instalasi, referensi config tanpa secret, run dan seed sintetis}} |
| Checks | {{perintah format, lint, test, build, dan eval yang terverifikasi}} |
| Staging | {{referensi lingkungan kantor/AWS dan cara meminta akses}} |
| Production | {{pipeline AWS/Kubernetes, versi rilis, referensi dashboard dan runbook}} |

Isi instruksi yang bisa diikuti engineer baru dan tautkan [kontribusi](CONTRIBUTING.md) serta [pelaporan temuan](SECURITY.md).

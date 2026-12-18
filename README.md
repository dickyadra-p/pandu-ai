# SiPandu

**Panduan Proyek AI SiCepat · Versi 0.6.0 P1**

Scaffold untuk tim SiCepat yang membangun atau mengadopsi proyek AI. Repo ini menyediakan template Markdown, prompt untuk menyesuaikan template, dan alat untuk menyiapkan bukti rilis. Alurnya menghubungkan kebutuhan bisnis di PRD SiCepat dengan Intent–Plan Context Circuit, perubahan di PR, hasil evaluasi, dan keputusan Go/No-Go. [Checklist adopsi](docs/governance/PROJECT_ADOPTION_CHECKLIST.md)

## Mulai di sini

Jika ingin melihat cara bukti dibuat, jalankan demo chatbot onboarding dari root repo dengan Python 3.9 atau lebih baru. Runner membaca fixture lokal dan menulis hasil evaluasi RAG dalam JSON. [Demo RAG offline](docs/examples/RAG_EVAL_OFFLINE.md)

```sh
demo_dir="$(mktemp -d)"
python3 tools/evaluation/rag/run.py --output "$demo_dir/rag-demo.json"
```

Untuk memakai scaffold pada proyek sendiri, ikuti urutan ini.

1. Salin template yang diperlukan ke repo proyek. Pada repo aktif, gabungkan `README.md`, `CONTRIBUTING.md`, dan `SECURITY.md` dengan dokumen yang sudah dipakai tim.
2. Isi konteks proyek dengan masalah, pengguna, owner, baseline, batas akses dan lingkungan uji. Pilih tier risiko dan semua profil yang dipicu oleh data, kemampuan sistem, atau dampaknya. [Project Context](docs/governance/PROJECT_CONTEXT.md) · [Kontrol minimum dan profil](docs/governance/CONTROL_PROFILES.md)
3. Minta agent membaca instruksi adaptasi dan repo dalam mode `REVIEW`. Hasilnya satu usulan PR dengan gap, scope, acceptance criteria dan bukti yang harus dikumpulkan. [Adaptasi proyek dan contoh chatbot](PROJECT_ADAPTATION.md)
4. Untuk mengisi dokumen, pilih **satu prompt untuk satu Markdown yang sudah ada**. Berikan konteks proyek pada prompt yang menargetkan file tersebut. `REVIEW` menghasilkan usulan. `EDIT` menerapkan perubahan pada file target yang ditentukan. [Katalog prompt](docs/prompts/INDEX.md)
5. Pakai checklist adopsi untuk membawa kandidat dari PRD ke review rilis. Rekam alasan keputusan di Decision Log dan persetujuan eksplisit dari pemilik keputusan di Approval Log. [Checklist adopsi](docs/governance/PROJECT_ADOPTION_CHECKLIST.md) · [Decision Log](docs/build/DECISION.md) · [Approval Log](docs/governance/APPROVALS.md)

Adopsi disesuaikan dengan profil: agent dapat merekomendasikan N/A untuk check kondisional, disertai bukti dan batas scope; pemilik domain yang berwenang harus mengonfirmasi. [Aturan dan contoh](docs/examples/APPLICABILITY_OFFLINE.md).

Untuk menyusun daftar awal berdasarkan profil, gunakan [usulan check profil offline](docs/examples/PROFILE_MAPPING_OFFLINE.md) dan [kontrak review approval manusia](docs/governance/APPROVAL_VERIFICATION.md). Hasilnya memerlukan review pemilik domain dan bukan inventory CI yang disetujui.

## Contoh review proyek AI

Tim dapat mencoba contoh sintetis untuk inference, agentic, harness, dan ML/DL: [konteks, pertanyaan engineer, acceptance dan evidence](docs/examples/PROFILE_REVIEW_EXAMPLES.md). Jalankan dari root repo dengan Python 3.9+:

```sh
review_dir="$(mktemp -d)"
python3 tools/evaluation/verify_profile_reviews.py --output "$review_dir/profile-reviews.json"
```

Review ini memakai observasi fixture, bukan approval manusia atau evaluasi produk nyata. Pemetaan adalah daftar awal; pilih check berdasarkan perilaku, data, dan dampak proyek, lalu lengkapi dengan pemilik domain.

## Workflow agent dan skill portabel

Mulai, resume, dan koordinasi proyek dengan [workflow agent](docs/governance/AGENT_WORKFLOW.md). Skill repo di `skills/` menyediakan entrypoint untuk [workflow](skills/sipandu-workflow/SKILL.md), [adaptasi dokumen](skills/sipandu-docs/SKILL.md), dan [konsistensi](skills/sipandu-consistency/SKILL.md); ikuti mekanisme discovery atau instalasi host yang dipakai tim. Skill ini melengkapi Context Circuit dan `sicepat-testing`, yang tetap dikelola terpisah.

Lihat [contoh workflow dan validasi offline](docs/examples/AGENT_WORKFLOW_OFFLINE.md) untuk intake proyek existing, resume, bukti kandidat dan checkpoint sandbox. Rekomendasi agent bukan approval manusia.

## Alur proyek dan bukti tiap gate

| Gate | Kerja dan bukti utama | Pemilik review atau keputusan |
| --- | --- | --- |
| **G1 · Discovery** | Sepakati masalah, baseline, target dan scope. Tautkan sumber dan Q&A ke BRD serta PRD resmi. [Problem Statement](docs/discovery/PROBLEM_STATEMENT.md) · [BRD](docs/BRD.md) · [PRD](docs/PRD.md) · [Bukti Discovery](docs/discovery/EVIDENCE.md) | PM menyiapkan PRD. Business Owner atau User Requester dan approver IT memberi sign-off sesuai SOP. |
| **G2 · Design** | Tautkan PRD@versi ke Intent dan Plan. Bekukan desain, pemicu kontrol, skenario, ambang uji dan pembagian kerja. [Architecture](docs/ARCHITECTURE.md) · [ERD](docs/ERD.md) · [Project Setup](docs/design/PROJECT_SETUP.md) · [Skills](docs/design/SKILLS.md) · [Evaluation](docs/design/EVALUATION.md) · [Implementation Plan](docs/design/IMPLEMENTATION_PLAN.md) · [UI/UX](docs/design/UI_UX_PLAN.md) | Pemilik outcome menyetujui Intent sesuai mandat. Lead mereview desain dan Plan. Pemegang mandat memberi permintaan planning serta execute. |
| **G3 · Build** | Implementasikan PR, lakukan review rekan, jalankan CI dan rekam commit serta artefak kandidat. [CONTRIBUTING](CONTRIBUTING.md) · [Tasklist](docs/build/TASKLIST.md) · [Backlog](docs/build/BACKLOG.md) · [Changelog](docs/build/CHANGELOG.md) · [Decision](docs/build/DECISION.md) · [SECURITY](SECURITY.md) | Engineer lain mereview perubahan. Lead mengesahkan kandidat. Release owner mengotorisasi operasi di staging. |
| **G4 · Evaluation** | Cocokkan fingerprint workload dan scope dengan kandidat. Tinjau readiness, smoke, suite yang berlaku, audit, UAT sesuai scope dan rehearsal rollback. [Test Plan](docs/evaluation/TEST_PLAN.md) · [Capacity Plan](docs/evaluation/CAPACITY_PLAN.md) · [Security Assessment](docs/evaluation/SECURITY_ASSESSMENT.md) · [Audit](docs/evaluation/AUDIT.md) · [Results](docs/evaluation/RESULTS.md) | QA mereview bukti, Lead menilai kualitas teknis, dan Business Owner menerima UAT sesuai scope. Reviewer domain ikut sesuai risiko. |
| **G5 · Release dan Operate** | Gunakan keputusan G4 yang masih berlaku, kesiapan operasi, baseline manfaat dan biaya untuk memilih pilot atau rollout. Tetapkan window, stop rule, operator, dan jadwal pengukuran outcome. [Release Plan](docs/deploy/RELEASE_PLAN.md) · [Go/No-Go](docs/deploy/GO_NO_GO.md) · [Runbook](docs/deploy/RUNBOOK.md) · [Outcome Review](docs/deploy/OUTCOME_REVIEW.md) | Business Owner menyetujui sisi bisnis, Lead menyetujui sisi teknis, dan release owner mengotorisasi operasi. |

Agent mengusulkan keputusan dan menguji asumsi yang bisa mengubah rekomendasi. Pemilik keputusan kemudian mencatat persetujuan sesuai mandat. Gunakan AI Inventory, Risk Register dan Traceability Matrix untuk menjaga hubungan requirement, tes, risiko, kandidat dan approval. [Workflow dan peran](docs/governance/WORKFLOW.md) · [Praktik keputusan](docs/governance/DECISION_PRACTICE.md) · [AI Inventory](docs/governance/AI_INVENTORY.md) · [Risk Register](docs/governance/RISK_REGISTER.md) · [Traceability Matrix](docs/governance/TRACEABILITY.md)

## Evaluasi dan bukti kandidat

Pilih suite berdasarkan perilaku produk yang masuk scope. Gunakan kasus berlabel, ambang yang disepakati, dan data uji yang diizinkan. Sesuaikan adapter capture dengan proyek, lalu jalankan evaluasi terhadap hasil yang direkam. [Prompt Evaluation Design](docs/prompts/design/EVALUATION.md) · [Dry run suite proyek](docs/examples/PROJECT_EVAL_OFFLINE.md)

| Suite | Contoh yang diperiksa |
| --- | --- |
| [RAG](docs/examples/RAG_EVAL_OFFLINE.md) | Holdout, akses dokumen, cache, sitasi, dan fallback |
| [Inference](docs/examples/INFERENCE_EVAL_OFFLINE.md) | Versi model efektif, schema request/response, dan toleransi output |
| [Agentic](docs/examples/AGENTIC_EVAL_OFFLINE.md) | Izin tool, approval, efek samping, dan idempotensi retry |
| [Harness](docs/examples/HARNESS_EVAL_OFFLINE.md) | Isolasi state, urutan replay, dan penanganan kegagalan grader |
| [ML/DL](docs/examples/ML_DL_EVAL_OFFLINE.md) | Lineage, split anti-leakage, dan metrik per kelas |

Simpan hasil dengan TEST-ID, expected/observed, sumber, scope, dan fingerprint kandidat. Fingerprint mengikat materi yang relevan seperti commit, digest image, konfigurasi, model, prompt, corpus, index dan kebijakan akses. Pipeline GitLab dapat mengarsipkan laporan suite dan rekomendasi gate. [Kontrak dan validator bukti](docs/governance/GATE_EVIDENCE.md) · [GitLab CI/CD dan rollback](docs/examples/ci/CI_CD.md) · [Standar engineering](docs/governance/ENGINEERING_STANDARD.md)

Bukti wajib yang kurang, kedaluwarsa, atau mengarah ke fingerprint lain menghasilkan **Hold**. Kegagalan kontrol wajib yang terverifikasi menghasilkan **No-Go**. Pemilik gate menyetujui ruang lingkup pilot atau rollout berdasarkan paket bukti yang berlaku, termasuk kesiapan pemulihan dan nilai bisnis. [Go/No-Go](docs/deploy/GO_NO_GO.md)

## Referensi dan contoh lengkap

| Bagian | Fungsi |
| --- | --- |
| Scaffold ini | Template, prompt, kontrol per profil, kontrak bukti dan runner replay. Project owner menetapkan target dan mengisi bukti sesuai konteks proyek. |
| Context Circuit | CLI, workspace dan record Intent–Plan native. Scaffold menautkan revisi serta keputusan yang berlaku. [Integrasi SOP dan Context Circuit](docs/governance/INTEGRATION.md) |
| Skill `sicepat-testing` | Workflow testing dikelola di lane testing. Tautkan hasil tes sebagai bukti dengan versi, scope dan kandidat yang diperiksa. |

BRD, PRD, ERD dan Architecture berada di root `docs/`. Folder fase memuat dokumen teknis lainnya. `docs/governance/` berisi kontrol lintas fase, `docs/prompts/` berisi prompt per target, `docs/examples/` berisi contoh, dan `tools/` berisi runner serta validator.

Latihan onboarding sintetis memperlihatkan alur G1–G5 dan rollback A → B → A. Latihan lengkap memakai fixture Context Circuit yang dipin sebagai input eksternal. Demo suite profil memakai capture lokal. [Walkthrough onboarding](docs/examples/SYNTHETIC_WALKTHROUGH.md) · [Dry run G1–G5](docs/examples/DRY_RUN_OFFLINE.md) · [Contoh PR sampai canary](docs/examples/PR_TO_DEPLOY.md) · [Bukti runner GitLab](docs/examples/ci/official-runner/Hasil-Uji-Runner-GitLab-Resmi-Profile-Eval-301867.md)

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

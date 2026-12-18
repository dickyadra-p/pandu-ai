# Katalog prompt per dokumen

Setiap file di katalog ini berisi satu prompt untuk menyesuaikan satu template Markdown yang sudah tersedia. Template dapat direview dalam keadaan generik. Saat ada proyek, pilih dokumen yang ingin diperbarui lalu tempel prompt dan konteks yang relevan.

[Integrasi PRD dan Context Circuit](../governance/INTEGRATION.md) menentukan sumber untuk setiap dokumen.

Gunakan [praktik diskusi keputusan](../governance/DECISION_PRACTICE.md) dan [kontrol minimum serta profil](../governance/CONTROL_PROFILES.md) saat menyusun bukti. Agent memberi rekomendasi dan menantang asumsi. Pemilik keputusan menyatakan persetujuan.

[Standar Engineering](../governance/ENGINEERING_STANDARD.md) mendefinisikan check wajib, TDD, audit, CI/CD dan bukti gate yang dipakai prompt terkait.

## Cara pakai

1. Pilih pasangan template dan prompt di bawah. Pertahankan path template.
2. Salin blok dari file prompt yang dipilih. Isi konteks dengan informasi yang diizinkan. Jika agent tidak dapat membaca repo, sertakan isi template yang sudah ada.
3. Gunakan mode `REVIEW` untuk melihat usulan. Ubah ke `EDIT` jika agent boleh mengedit file yang sudah ada tersebut.
4. Simpan keputusan yang sudah disepakati memakai prompt dokumen yang sesuai. Gunakan versi yang ditinjau sebagai input dokumen berikutnya.

## Discovery

| Template existing | Prompt untuk menyesuaikan |
| --- | --- |
| [docs/discovery/EVIDENCE.md](../discovery/EVIDENCE.md) | [Prompt Discovery Evidence dan Q&A](discovery/EVIDENCE.md) |
| [docs/discovery/PROBLEM_STATEMENT.md](../discovery/PROBLEM_STATEMENT.md) | [Prompt Problem Statement](discovery/PROBLEM_STATEMENT.md) |
| [docs/BRD.md](../BRD.md) | [Prompt BRD](discovery/BRD.md) |
| [docs/PRD.md](../PRD.md) | [Prompt PRD](discovery/PRD.md) |

## Design

| Template existing | Prompt untuk menyesuaikan |
| --- | --- |
| [docs/ARCHITECTURE.md](../ARCHITECTURE.md) | [Prompt Architectural Design](design/ARCHITECTURE.md) |
| [docs/ERD.md](../ERD.md) | [Prompt ERD dan kontrak data](design/ERD.md) |
| [docs/design/PROJECT_SETUP.md](../design/PROJECT_SETUP.md) | [Prompt Project Setup dan Code Guidelines](design/PROJECT_SETUP.md) |
| [README.md](../../README.md) | [Prompt README](design/README.md) |
| [docs/design/SKILLS.md](../design/SKILLS.md) | [Prompt Skill Selection](design/SKILLS.md) |
| [docs/design/UI_UX_PLAN.md](../design/UI_UX_PLAN.md) | [Prompt UI/UX Plan](design/UI_UX_PLAN.md) |
| [docs/design/EVALUATION.md](../design/EVALUATION.md) | [Prompt Evaluation Design](design/EVALUATION.md) |
| [docs/design/IMPLEMENTATION_PLAN.md](../design/IMPLEMENTATION_PLAN.md) | [Prompt Implementation Plan](design/IMPLEMENTATION_PLAN.md) |

## Build

| Template existing | Prompt untuk menyesuaikan |
| --- | --- |
| [CONTRIBUTING.md](../../CONTRIBUTING.md) | [Prompt CONTRIBUTING](build/CONTRIBUTING.md) |
| [SECURITY.md](../../SECURITY.md) | [Prompt SECURITY](build/SECURITY.md) |
| [docs/build/TASKLIST.md](../build/TASKLIST.md) | [Prompt Sprint Tasklist](build/TASKLIST.md) |
| [docs/build/BACKLOG.md](../build/BACKLOG.md) | [Prompt Backlog](build/BACKLOG.md) |
| [docs/build/CHANGELOG.md](../build/CHANGELOG.md) | [Prompt Changelog](build/CHANGELOG.md) |
| [docs/build/DECISION.md](../build/DECISION.md) | [Prompt Decision Log](build/DECISION.md) |

## Evaluation

| Template existing | Prompt untuk menyesuaikan |
| --- | --- |
| [docs/evaluation/TEST_PLAN.md](../evaluation/TEST_PLAN.md) | [Prompt Test Plan](evaluation/TEST_PLAN.md) |
| [docs/evaluation/CAPACITY_PLAN.md](../evaluation/CAPACITY_PLAN.md) | [Prompt Capacity, Concurrency & Stress Test Plan](evaluation/CAPACITY_PLAN.md) |
| [docs/evaluation/SECURITY_ASSESSMENT.md](../evaluation/SECURITY_ASSESSMENT.md) | [Prompt Security Assessment](evaluation/SECURITY_ASSESSMENT.md) |
| [docs/evaluation/AUDIT.md](../evaluation/AUDIT.md) | [Prompt Release Audit](evaluation/AUDIT.md) |
| [docs/evaluation/RESULTS.md](../evaluation/RESULTS.md) | [Prompt Evaluation Results](evaluation/RESULTS.md) |

## Deploy & Operate

| Template existing | Prompt untuk menyesuaikan |
| --- | --- |
| [docs/deploy/RELEASE_PLAN.md](../deploy/RELEASE_PLAN.md) | [Prompt Release Plan](deploy/RELEASE_PLAN.md) |
| [docs/deploy/GO_NO_GO.md](../deploy/GO_NO_GO.md) | [Prompt Go / No-Go Record](deploy/GO_NO_GO.md) |
| [docs/deploy/RUNBOOK.md](../deploy/RUNBOOK.md) | [Prompt Runbook Operasi AI](deploy/RUNBOOK.md) |
| [docs/deploy/OUTCOME_REVIEW.md](../deploy/OUTCOME_REVIEW.md) | [Prompt Outcome Review](deploy/OUTCOME_REVIEW.md) |

## Governance lintas fase

| Template existing | Prompt untuk menyesuaikan |
| --- | --- |
| [docs/governance/INTAKE_REVIEW.md](../governance/INTAKE_REVIEW.md) | [Prompt Intake Review](governance/INTAKE_REVIEW.md) |
| [docs/governance/SESSION_HANDOFF.md](../governance/SESSION_HANDOFF.md) | [Prompt Session Handoff](governance/SESSION_HANDOFF.md) |
| [docs/governance/PROJECT_CONTEXT.md](../governance/PROJECT_CONTEXT.md) | [Prompt Project Context](governance/PROJECT_CONTEXT.md) |
| [docs/governance/APPROVALS.md](../governance/APPROVALS.md) | [Prompt Approval Log](governance/APPROVALS.md) |
| [docs/governance/RISK_REGISTER.md](../governance/RISK_REGISTER.md) | [Prompt Risk Register](governance/RISK_REGISTER.md) |
| [docs/governance/AI_INVENTORY.md](../governance/AI_INVENTORY.md) | [Prompt AI System Inventory](governance/AI_INVENTORY.md) |
| [docs/governance/TRACEABILITY.md](../governance/TRACEABILITY.md) | [Prompt Traceability Matrix](governance/TRACEABILITY.md) |

# Hasil uji runner GitLab resmi · evaluasi profil

Pada 15 Desember 2026, pipeline manual memakai repo fixture privat yang dibuat khusus untuk onboarding sintetis. Pipeline menjalankan tiga job pada stage `test` untuk commit `d5bd1b46`. Runner instance **#90** memakai Docker autoscaler, GitLab Runner **19.4.1**, dan Python **3.11.18** pada image `python:3.11-slim`. [Repo fixture privat](https://gitlab.sicepat.tech/dicky.pratama/ai-governance-runner-fixture) · [Pipeline #301867](https://gitlab.sicepat.tech/dicky.pratama/ai-governance-runner-fixture/-/pipelines/301867)

| Skenario | Job | Status GitLab dan exit | Review G4 | Rekomendasi | Artifact |
| --- | --- | --- | --- | --- | --- |
| Pass | [#895749](https://gitlab.sicepat.tech/dicky.pratama/ai-governance-runner-fixture/-/jobs/895749) | passed · 0 | Ready for review | Go untuk pilot terbatas | HTTP 201 · 7 file |
| Hold | [#895750](https://gitlab.sicepat.tech/dicky.pratama/ai-governance-runner-fixture/-/jobs/895750) | failed · 2 | Hold | Hold | HTTP 201 · 7 file |
| No-Go | [#895751](https://gitlab.sicepat.tech/dicky.pratama/ai-governance-runner-fixture/-/jobs/895751) | failed · 3 | No-Go | No-Go | HTTP 201 · 7 file |

Pipeline berstatus **Failed** sesuai rancangan. Job Hold dan No-Go mengembalikan exit nonzero sehingga jalur verifikasi wajib terhenti. Pass sintetis menghasilkan rekomendasi Go untuk pilot terbatas, sementara validator promosi tetap Hold dan persetujuan rilis aktual berstatus Not run.

Ketiga arsip diunduh dari GitLab dan berisi `REVIEW.md`, `review.json`, dua file target, serta report RAG, inference, dan harness. SHA-256 tiap report cocok dengan rujukan pada `review.json`. Ketiganya memakai fingerprint target gabungan `sha256:dbf3b30f559698a887c1c9e8394da578506f4dd094a6a23a9f785497caba2227`. Skenario No-Go mengonfirmasi check versi efektif inference gagal pada target tersebut. [Arsip resmi dan bukti verifikasi](Bukti-Runner-GitLab-Resmi-Profile-Eval-301867.zip)

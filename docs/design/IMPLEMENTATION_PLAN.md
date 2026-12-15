# Ringkasan Implementation Plan

**Lead** {{isi}} · **AI Engineer** {{isi}} · **Target rilis** {{isi}}

| Tahap | Artefak dan revisi | Pemegang wewenang dan keputusan | Bukti dan waktu |
| --- | --- | --- | --- |
| G1 dan review Intent | {{PRD@versi, REQ-ID dan Intent@revisi}} | {{PM/Doc Owner, approver Intent yang ditunjuk}} | {{Doc/Registry, keputusan Intent atau Pending}} |
| Permintaan planning | {{PRD@versi dan Intent@revisi}} | {{peminta yang berwenang dan instruksi}} | {{rujukan permintaan atau Pending}} |
| Review Plan dan permintaan execute | {{Plan@revisi, repo ID dan scope}} | {{Lead/reviewer domain dan peminta execute yang berwenang}} | {{presentasi Plan, review dan rujukan execute atau Pending}} |

| Sprint/milestone | Tujuan dan REQ-ID | Area Lead | Area Engineer | Dependency dan gate | Bukti selesai |
| --- | --- | --- | --- | --- | --- |
| {{Sprint}} | {{increment}} | {{TASK/File globs}} | {{TASK/File globs}} | {{Plan/approval, urutan merge}} | {{TC/TEST-ID, MR dan demo}} |

Plan native adalah spec yang dijalankan. Context Circuit mengatur record Intent, Plan, dependensi, pemilihan repo dan worktree. Tautkan di sini setelah ada. Tuliskan approach, urutan kerja, checks, dan concern files melalui alur [Context Circuit](../governance/INTEGRATION.md).

## Cara kerja dua engineer

1. Lead memecah pekerjaan dan menetapkan owner per task, reviewer silang, dependensi dan cakupan file di Plan dan [Tasklist](../build/TASKLIST.md).
2. Pilih unit kerja dengan file berbeda. Bekukan kontrak sebelum kerja paralel. Untuk schema, kontrak, bootstrap modul, lockfile, pipeline dan manifest bersama, tetapkan satu editor dan urutan merge.
3. Gunakan worktree yang disiapkan dari permintaan execute, sesuai aturan repo. Untuk beberapa Plan gunakan urutan Context Circuit dan cocokkan dengan scope file yang disepakati.
4. Catat progres dan hasil uji di task, MR atau dokumen evidence. Himpun keputusan di [Decision Log](../build/DECISION.md), dan pertahankan Plan yang dieksekusi untuk riwayat.

## Dependency dan rollout

{{Tautkan akses, input, review domain, milestone staging, migrasi, feature flag dan rollback ke Plan atau Release Plan.}}

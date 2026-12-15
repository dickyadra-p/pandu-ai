# Integrasi SOP SiCepat dan Context Circuit

## Tempat setiap keputusan dicatat

| Informasi | Sumber utama | Yang dicatat di scaffold |
| --- | --- | --- |
| Masalah, readiness, baseline dan usulan | Problem Statement dan BRD | Bukti teredaksi, B-ID dan OUT-ID |
| PRD, scope/acceptance produk dan sign-off bisnis/IT | ClickUp Doc dan Registry Task SOP-PM-001 | `docs/PRD.md` untuk intake dan referensi ID, revisi, Doc dan Registry. Perubahan approved mengikuti jalur PM dan CR yang berlaku |
| Outcome sebuah increment | Intent Context Circuit | Intent ID dan referensi bukti di Traceability |
| Urutan implementasi, dependensi, rincian worktree dan checks | Plan native Context Circuit | Ringkasan milestone dan tautan Plan di Implementation Plan |
| Prioritas, assignment dan status task | ClickUp execution tasks | Tasklist dan Backlog mencatat tautan, batas file, dan tindak lanjut |
| Gate, risiko, evaluasi dan rilis | Bukti GitLab/QA/Security, Approval Log, Results dan Go/No-Go | Versioned references, fingerprint, keputusan manusia dan hasil operator |

Simpan satu pemilik dokumen bersama untuk proyek multi-repo. Gunakan tautan versi tetap atau `repo-id@commit:path` bila dibutuhkan. Crosswalk minimal memuat sistem sumber, ID, versi, tautan dan tanggal review. Akses dan bukti sensitif mengikuti pemilik data atau sistem asal.

## Alur dan wewenang dari awal

| Tahap | Yang dilakukan | Yang memberi keputusan dan bukti |
| --- | --- | --- |
| Joint Discovery | PM, FDE atau engineer pendamping, dan User Requester membahas masalah serta kelayakan. Catat output, outcome, baseline dan scope dalam bahan discovery | PM memimpin dan mencatat masukan bisnis serta teknis. Libatkan System Owner jika sistem inti terdampak |
| Draft PRD dan squad | PM/FDE menyusun kebutuhan serta acceptance. PM menjalankan preflight dan mencatat Doc/Registry resmi setelah otorisasi. Tentukan squad, sistem terdampak dan pemilik peran | PM sebagai Doc Owner berkoordinasi dengan Squad Lead dan System Owner |
| Sign-off PRD · G1 | Presentasikan PRD@versi dan tautkan pekerjaan squad | User Requester menyetujui kebutuhan pada rapid sign-off menurut SOP. PM/FDE memfasilitasi dan mencatat sign-off bisnis/IT yang berlaku |
| Approval Intent | Presentasikan hasil satu increment, batas dan kriteria sukses dengan rujukan PRD@versi | Manusia yang ditunjuk dan berwenang atas outcome menyetujui Intent@revisi. Default scaffold yang diusulkan adalah User Requester atau Business Owner yang ditunjuk. PM memeriksa kesesuaian dengan PRD |
| Permintaan planning | Susun Plan native setelah ada permintaan eksplisit. Pesan yang sama dapat memuat approval Intent serta permintaan planning setelah Intent dipresentasikan | Pemegang wewenang planning yang ditetapkan proyek memberi permintaan. Catat approval Intent dan permintaan planning sebagai dua keputusan |
| Review Plan dan permintaan execute · G2 | Lead mempresentasikan Plan@revisi, repo, risiko, ambang dan checks. Lakukan review domain sesuai profil | AI Engineer Lead atau Squad Tech Lead mereview teknik. Pihak yang berwenang atas eksekusi memberi permintaan execute setelah presentasi. Catat keputusan dan revisi yang dimaksud |
| Build, evaluasi, rilis dan hasil · G3–G5 | Squad membangun dan menguji. Pemilik gate menilai hasil, kesiapan operasi, dan nilai | Business Owner dan Lead memutuskan scope rilis dari sisi masing-masing. Infra/release owner mengotorisasi operasi. Tinjau metrik pascarilis sesuai SOP |

Context Circuit meminta approval manusia atas Intent yang telah dibaca, permintaan planning, dan permintaan execute setelah presentasi Plan. Peran untuk ketiga wewenang itu ditetapkan proyek. Approval Plan tersendiri tidak tersedia pada alur native. Roster menunjukkan atribusi. Catat delegasi wewenang pada [Project Context](PROJECT_CONTEXT.md) dan tautannya pada [Approval Log](APPROVALS.md). [SOP-PM-001 · RACI](https://app.clickup.com/9018427820/docs/8crmjdc-112598/8crmjdc-2992238) · [SOP-PM-001 · Prosedur](https://app.clickup.com/9018427820/docs/8crmjdc-112598/8crmjdc-2992258)

## Alur kerja spec-driven

1. Sebelum penulisan PRD resmi, PM menggunakan [checklist preflight Registry PRD](../PRD.md#checklist-preflight-registry-prd) untuk memeriksa list, status awal, Business Capability dan Doc Owner. PM menyelesaikan review PRD di ClickUp sesuai SOP. Hubungkan BRD, scope, target outcome, requirement resmi dan kaitan CR bila ada. Handoff G1 untuk planning memerlukan PRD@versi, Doc/Registry dan persetujuan bisnis/IT yang berlaku untuk scope yang sama.
2. Di workspace yang sudah dikonfigurasi, presentasikan **Intent** untuk satu increment. Isi Goal, Non-goals, Constraints, Success criteria, Repository scope dan Open questions dengan rujukan yang tersedia. Simpan keputusan pada record lewat alur resmi Context Circuit. Permintaan membuat Intent belum memberi approval atas isi Intent.
3. Setelah manusia menyetujui Intent, **planning mulai atas permintaan eksplisit**, termasuk jika izin planning diberikan bersama persetujuan Intent yang sudah dipresentasikan. Catat approval Intent dan permintaan planning sebagai record berbeda, dengan sumber otorisasi yang bisa diperiksa. Ikat keduanya ke PRD dan revisi Intent. Baca kode, pilih repo, dan buat Plan native melalui workspace. Rekam ID dan referensi di body Plan. File tambahan yang diperlukan worker berada dalam folder Plan dengan tautan Details dan `required_files.shared` atau `required_files.by_repository`.
4. Tinjau desain, data, akses, risiko, ambang evaluasi dan pembagian file pada G2. Presentasikan Plan, lalu mulai kerja di worktree pada permintaan execute yang merujuk Plan@revisi dan scope repo itu. Perubahan material mengharuskan review ulang atas bukti terdampak. Context Circuit mencatat keputusan Intent dan permintaan eksekusi di alur masing-masing. `created_by` untuk atribusi. Assignment, review dan file scope berada di body Plan atau task terkait.
5. Di Build dan Evaluation, hubungkan MR, CI, test/UAT dan risiko dengan kandidat berversi. Simpan hasil run dan progres di dokumen bukti atau task. Plan native tetap sebagai rekaman proposal setelah eksekusi dimulai. G4 mengulas kandidat yang diuji, G5 mengulas kandidat yang akan dipromosikan, serta rollout dan rollback.
6. Gunakan alur release operator dan rekonsiliasi knowledge Context Circuit sesuai pekerjaan yang selesai. Outcome Review berisi hasil bisnis yang terukur dengan baseline yang disepakati.

Gunakan CLI melalui `sh .context-circuit/cli` dari root workspace bila launcher tersedia. Versi rujukan integrasi adalah template `v2.6.0-sicepat.1` dan pin CLI `2.6.0-sicepat.1`. Workspace yang mengadopsi paket memakai pin dan aturan native workspace sendiri. Nama heading dan frontmatter record mengikuti Context Circuit. Jika outcome atau kriteria sukses bertukar secara material, presentasikan lagi Intent. PM menilai dampak ke approved PRD dan jalur change request.

Pembuatan record tingkat CLI adalah pembukuan. Pada versi rujukan, perintah pembuatan Plan dapat menulis record walau Intent belum disetujui. Sebelum memanggil alur Plan, verifikasi persetujuan manusia dan permintaan planning pada Intent yang benar. Jangan menyimpulkan approval dari keberadaan Plan, hasil `check`, atau ID yang sudah dipesan.

## Pemakaian paket

Provisioning template adalah langkah terpisah yang dilakukan sekali pada repo yang dipilih. Salin file yang belum ada dan review penggabungan root docs untuk repo aktif. Setiap prompt di katalog mengedit satu file existing dan mempertahankan versi, keputusan, ID, histori dan schema yang masih berlaku. Pemakaian prompt dirancang untuk Markdown proyek, sementara pembuatan record native mengikuti alur Context Circuit.

- [Pemetaan SOP dan template PRD](../PRD.md)
- [Bukti dan keputusan untuk setiap transisi](GATE_EVIDENCE.md)
- [Implementation Plan dan pembagian area kerja](../design/IMPLEMENTATION_PLAN.md)
- [Katalog prompt per dokumen](../prompts/INDEX.md)
- [Aturan Intent dan Plan Context Circuit](https://gitlab.sicepat.tech/platform/context-circuit/-/blob/ca5887b63737f1bb90da984bb4872d68a06108a3/AGENTS.md#L244)
- [Preflight ClickUp SiCepat](https://gitlab.sicepat.tech/platform/agent-plugins/-/blob/dc534c3fc3620f0c69eb372e90edae23cec40c8c/plugins/sicepat-clickup/skills/prd/references/preflight.md)

# AI Risk Register

Rekam risiko berdasarkan kemungkinan, dampak, pihak terdampak, dan kemampuan mendeteksi atau membalik dampak. Definisikan skala dan batas penerimaan sebelum penilaian. Nilai residual sesudah mitigasi terverifikasi.

| Risiko | Skenario dan pihak terdampak | Risiko awal | Kontrol dan manusia yang berwenang | Owner / tenggat | Bukti (Test ID) | Risiko residual, tindakan dan status |
| --- | --- | --- | --- | --- | --- | --- |
| {{RISK-001}} | {{kejadian, pemicu, dampak, siapa yang terkena}} | {{probabilitas × dampak dan alasan}} | {{kontrol/kapan eskalasi}} | {{isi}} | {{TEST-ID}} | {{terbuka/ditangani/diterima, alasan}} |

Periksa relevansi privasi dan transfer data, hak akses, prompt injection pada konten tak tepercaya, kesalahan faktual, bias per segmen, auto-action, output berbahaya, kegagalan integrasi, outage vendor, drift, biaya, dan ketergantungan vendor. Hubungkan risiko yang wajib dikurangi ke acceptance criteria.

## Kontrol yang berlaku dan bukti

| CTRL/PROF-ID dan scope | Applicability dan alasan | Pemeriksaan wajib untuk scope ini | Owner, reviewer dan gate | Status, fingerprint dan TEST/RUN/APP |
| --- | --- | --- | --- | --- |
| {{CTRL-ID / PROF-ID}} | {{Berlaku/TBD, alasan. N/A untuk pemeriksaan profil yang ditinjau}} | {{kriteria, test, ambang dan akibat jika gagal}} | {{pemilik dan reviewer}} | {{Pending/Pass/Fail, rujukan}} |

Gunakan [kontrol minimum dan profil](CONTROL_PROFILES.md). Isi seluruh baseline, gabungkan profil yang dipicu, dan catat alasan untuk pemeriksaan khusus yang tidak berlaku. Tautkan G2 ke penilaian applicability. Tautkan G4 ke hasil kandidat yang sama. Kontrol wajib yang gagal atau belum terbukti menahan rilis melalui [Go/No-Go](../deploy/GO_NO_GO.md).

## Usulan check kondisional tidak berlaku

| Check / PROF dan scope | Alasan dan sumber@revisi | Rekomendasi agent dan batas observasi | Konfirmasi manusia: APP, peran, waktu/state | Mode, target/fingerprint, berlaku sampai dan pemicu review ulang |
| --- | --- | --- | --- | --- |
| {{check kondisional}} | {{referensi desain/config/code dan alasan}} | {{N/A diusulkan / TBD, risiko dan bukti yang bisa mengubahnya}} | {{Pending atau Approved dengan rujukan}} | {{synthetic/live dan scope}} |

Usulan agent tetap `Pending` sampai pemilik domain yang berwenang mengonfirmasi. Bukti yang tidak ada atau belum diverifikasi adalah TBD, bukan N/A. Kontrol minimum tidak dapat dijadikan N/A. [Aturan dan contoh](CONTROL_PROFILES.md#adopsi-sesuai-profil-dan-konfirmasi-applicability).

## Pengecualian

| Exception ID | RISK/Control ID | Dasar kebijakan dan alasan | Mitigasi, risiko residual | Owner, expiry, rencana penutupan | Persetujuan |
| --- | --- | --- | --- | --- | --- |
| {{EXC-001}} | {{isi}} | {{isi}} | {{isi}} | {{isi}} | {{APP atau tiket}} |

Gunakan batas pengecualian di [Workflow](WORKFLOW.md). Risiko atau pengecualian yang lewat tenggat kembali untuk ditinjau dan memblokir release terdampak sampai ditangani.

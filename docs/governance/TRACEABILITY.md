# Traceability Matrix

Gunakan ID dan revisi dari sumber yang berwenang. Kunci produk `PRD-ID@versi / REQ / US / AC` berasal dari PRD resmi. Simpan alias untuk `R-*` lama. `TC-*` merujuk case PRD dan `TEST-*`/ `RUN-*` merujuk test engineering serta hasil kandidat yang dapat ditelusuri. Satu intent bisa memiliki beberapa plan, dan satu kebutuhan bisa memiliki banyak test.

| EVD/P, B/OUT | PRD ID@versi dan REQ/US/AC | Intent ID → Plan ID | DEC/RISK, TASK dan tautan ClickUp/MR | TC/TEST/RUN dan verdict | APP/REL dan fingerprint |
| --- | --- | --- | --- | --- | --- |
| {{EVD, P, B, OUT}} | {{ID, revisi dan link Doc}} | {{ID dan tautan workspace}} | {{ID, review dan link}} | {{TEST dan evidence kandidat}} | {{approval dan link, commit/digest/model/prompt atau Pending}} |

| R-ID historis | REQ-ID resmi | Revisi dan alasan pemetaan |
| --- | --- | --- |
| {{R-001}} | {{REQ-001}} | {{PRD@versi dan rujukan}} |

Sebelum G4, periksa requirement in-scope terhadap test dan kandidat yang sama. Catat kriteria yang disetujui sebelum evaluasi, hasil aktual, N/A yang ditinjau, serta kasus tanpa coverage. Rujuk ID bukti, mode, scope dan masa berlaku dari [kontrak bukti gate](GATE_EVIDENCE.md). Ukur outcome pascarilis melalui [Outcome Review](../deploy/OUTCOME_REVIEW.md).

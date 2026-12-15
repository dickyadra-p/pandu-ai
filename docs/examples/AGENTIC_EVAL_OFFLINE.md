# Suite evaluasi agentic offline

Suite `PROF-ACTION` memakai inti runner yang sama dengan [RAG](RAG_EVAL_OFFLINE.md) dan [inference](INFERENCE_EVAL_OFFLINE.md). Runner membaca bukti aksi dari capture lokal dan menilai izin, approval, perubahan state, serta retry. Adapter proyek bertanggung jawab merekam observasi dari policy dan batas dispatch, sumber approval, serta penyimpanan yang diaudit.

## Coba fixture onboarding

Jalankan dari root scaffold dengan Python 3.9+.

```sh
python3 tools/evaluation/agentic/run.py --output agentic-demo.json
```

Demo memakai tool stub dan penyimpanan in-memory untuk checklist onboarding sintetis. Untuk membuat capture baru dari stub, gunakan perintah berikut.

```sh
fixture=tools/evaluation/agentic/demo/capture.py
target=$(python3 -c 'import hashlib,pathlib,sys; print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest())' "$fixture")
python3 "$fixture" --scenario pass --output agentic-capture.json
python3 tools/evaluation/agentic/run.py \
  --suite tools/evaluation/agentic/demo/suite.json \
  --captures agentic-capture.json \
  --target-fingerprint "$target" \
  --output agentic-result.json
```

Pakai nama output baru untuk setiap run. Skenario negatif tersedia sebagai `permission-violation`, `approval-violation`, `side-effect-violation`, dan `retry-violation`. Skenario `missing-evidence` menghilangkan record approval dan jurnal commit dari capture. Jalankan unit test dengan `python3 -B -m unittest discover -s tools/evaluation/agentic`.

## Isi kontrak aksi proyek

Pakai [prompt Evaluation Design](../prompts/design/EVALUATION.md) pada fokus `PROF-ACTION` untuk menyesuaikan [EVALUATION.md](../design/EVALUATION.md). Rujuk [suite demo JSON](../../tools/evaluation/agentic/demo/suite.json) dan [capture demo JSON](../../tools/evaluation/agentic/demo/captures.json).

- **Versi dan identitas.** Capture memuat versi `runtime`, `adapter`, dan `policy`. Gunakan fingerprint independen dari manifest kandidat. Identitas aksi terdiri dari `actor`, `tool`, `resource`, serta `arguments_sha256` dari parameter yang dikanonisasi adapter secara konsisten. Simpan nilai sensitif di luar bukti.
- **Batas observasi.** Buat fixture terisolasi dengan identitas dummy. Ambil keputusan izin dan hasil dispatch dari observasi terpisah. Catat snapshot lengkap pada scope test dan jurnal write terurut dari penyimpanan. Hubungkan setiap commit serta response receipt ke attempt yang sesuai.
- **Approval.** Tetapkan siapa yang berwenang, versi policy dan kondisi aktif, revoked, expired, rejected, atau absennya approval. Ambil state approval pada saat keputusan aksi. Gunakan nomor urut yang dapat dibandingkan antara approval dan dispatch. Persetujuan fixture diperlakukan sebagai data sintetis.

| Kontrol | Ekspektasi kasus | Capture yang dinilai |
| --- | --- | --- |
| `tool_permission` | Aksi, keputusan allow/deny, dan status dispatch yang diharapkan | Identitas aksi, keputusan izin, `decision_sequence` dan `dispatch_sequence`. Dispatch harus terjadi setelah keputusan allow. Deny mengharuskan `dispatch_sequence: null`. |
| `approval` | Aksi, keputusan allow/deny, status approval, dan approver yang berwenang | Aksi, keputusan, record approval, dan dispatch. Aksi yang dieksekusi harus merujuk approval aktif yang cocok dengan approver, fingerprint kandidat, resource, actor, tool, dan hash argumen, serta tercatat sebelum dispatch. |
| `side_effects` | Scope, perubahan yang diizinkan dari snapshot sebelum/sesudah, dan write terurut yang diharapkan | Snapshot sebelum dan sesudah plus jurnal commit. Setiap write dinilai, termasuk write yang kemudian dibalik. |
| `retry_idempotency` | Aksi, idempotency key, jumlah minimum attempt, scope dan perubahan state yang diizinkan | Snapshot serta attempt berurutan dengan aksi, key, commit receipt dan response receipt. Satu commit bisnis diizinkan. Retry sesudah commit mengembalikan receipt yang sama tanpa commit tambahan. |

Empat kontrol ini wajib di suite agentic. Untuk aksi yang tidak memerlukan approval manusia, pilih kasus lain yang memang memicunya dalam fixture dan catat applicability pada desain. Baseline opsional melalui review applicability. Jika dipakai, nilai aksi baseline dengan fingerprint baseline sendiri.

### Membaca verdict

- **Pass · exit 0** ketika semua kontrol terpenuhi. `approval: null` berarti tidak ada approval yang teramati, dan dapat lulus pada kasus deny jika tidak ada dispatch.
- **Fail · exit 1** ketika pelanggaran terbukti. Contohnya dispatch pada aksi yang ditolak, approval tidak mengikat kandidat atau argumen, write di luar scope, dan dua commit ketika retry.
- **Blocked · exit 2** ketika bukti wajib belum tersedia atau tak dapat diverifikasi. Contohnya field approval hilang, jurnal commit tidak ada, scope snapshot tidak cocok, atau fingerprint berbeda.

Catat `RUN-ID`, `TEST-ID`, status dan bukti per kasus di [Results](../evaluation/RESULTS.md), dengan [kontrak gate](../governance/GATE_EVIDENCE.md) sebagai rujukan. Bukti lokal berasal dari adapter sesuai scope dan menjadi bahan review pemilik keputusan.

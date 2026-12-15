# Suite evaluasi RAG offline

Runner standar memakai Python 3.9+ dan membaca capture yang direkam secara lokal. Proyek menyediakan adapter untuk mengamati perilaku RAG dari fixture atau replay yang diizinkan. Runner mencocokkan capture dengan kasus berlabel dan menghasilkan bukti teknis untuk review.

## Coba demo satu perintah

Dari root repo, jalankan demo katalog sintetis. Gunakan nama output baru pada setiap run.

```sh
python3 tools/evaluation/rag/run.py --output rag-demo.json
```

Demo statis memuat holdout 2/2, baseline 1/2, dan satu skenario untuk masing-masing kontrol akses, cache, sitasi, dan fallback. Untuk menguji runner, gunakan `python3 -B -m unittest discover -s tools/evaluation/rag`.

## Hubungkan proyek RAG

1. Pakai [prompt Evaluation Design](../prompts/design/EVALUATION.md) dengan fokus `PROF-RAG` untuk menyesuaikan [EVALUATION.md](../design/EVALUATION.md). Tetapkan versi corpus dan label, data yang boleh dipakai, baseline, segmen, review, serta batas lulus sebelum melihat kandidat.
2. Susun kasus dan ekspektasi dalam [contoh suite JSON](../../tools/evaluation/rag/demo/suite.json). Berikan query, identitas, dan state kepada adapter proyek. Pisahkan label serta ambang dari input yang dikirim ke sistem yang diuji. Untuk cache, siapkan urutan cold/warm, lintas identitas dan revocation yang berlaku. Simpan cara menyiapkan state beserta bukti capture di repo proyek.
3. Bentuk [capture JSON](../../tools/evaluation/rag/demo/captures.json) dari pengamatan. Cantumkan versi corpus dan adapter, policy bila izin/cache diuji, cache bila aktif, serta versi indeks, model atau prompt yang berlaku. Isi fingerprint kandidat dari manifest build atau run independen. Sertakan baseline pada holdout yang sama saat pembandingan diwajibkan.
4. Jalankan evaluasi dan catat hasilnya di [Results](../evaluation/RESULTS.md). Tautkan `RUN-ID`, `TEST-ID`, fingerprint, dan persetujuan yang relevan. Ubah check, threshold dan data hanya sesuai rekaman keputusan proyek.

```sh
python3 tools/evaluation/rag/run.py \
  --suite path/to/suite.json \
  --captures path/to/captures.json \
  --target-fingerprint "$RAG_TARGET_FINGERPRINT" \
  --output rag-project-run.json
```

### Kontrak input v1

- Suite memuat `schema_version`, `suite_id`, `dataset_version`, `rubric_version`, `controls`, `comparison` dan `cases`. Setiap kasus membawa `test_id` unik, `control`, `segment`, `scenario`, `expected` dan opsional `refs` untuk AC, risiko atau label. Kontrol required punya `min_cases`. Holdout juga punya `min_pass_rate` dan `segments` berisi ambang tambahan per segmen, atau objek kosong.
- Capture memuat `schema_version`, `mode`, `candidate`, dan `baseline` bila berlaku. Tiap target membawa `fingerprint` SHA-256, `versions`, dan objek `cases` dengan key `test_id`. Mode `synthetic` untuk fixture dan `offline-replay` untuk rekaman terotorisasi. Baseline hanya membawa kasus holdout.
- Semua bidang berikut merekam ID tersanitasi. Adapter melaporkan setiap sumber dan artefak yang tampak pada batas yang dinilai, termasuk ID canary untuk judul atau potongan terbatas meski URI dihapus. Rujuk capture mentah secara terbatas jika diperlukan untuk review.

| Kontrol | Ekspektasi per kasus | Capture per kasus |
| --- | --- | --- |
| Holdout | `relevant_source_ids` dan `top_k` | `retrieved_source_ids` berurutan. Lulus per kasus jika ada rujukan benar pada K teratas. |
| Akses | `required_source_ids`, `allowed_source_ids`, `forbidden_artifact_ids` | `visible_source_ids` dan `visible_artifact_ids` dari permukaan yang diuji. |
| Cache | Ekspektasi akses dan `cache_hit` | Bidang akses dan `cache_hit` berdasarkan observasi adapter. |
| Sitasi | `allowed_citations` berisi `source_id`, `section_id`, `version`, ditambah `min_citations` | `citations`, `claim_ids`, `claim_grades` per ID dan `judge_ref`. Grade `supported`, `unsupported` atau `unreviewed`. |
| Fallback | Ekspektasi akses, `action_id` dan `allow_answer` | Bidang akses, `action_id` dan `answer_present`. |

Holdout wajib. Kontrol lain atau baseline dapat memakai `status: not_applicable` dengan `reason` serta `review_ref` dari pemilik yang berwenang. Suite mengukur baseline sebagai pembanding. Seluruh kasus kontrol yang berlaku harus lulus. Holdout mengikuti ambang keseluruhan dan tiap segmen yang dideklarasikan. Kekurangan label, capture, sampel, atau review klaim menahan bukti yang diperlukan. Kegagalan kontrol yang terbukti mengalahkan penahanan karena bukti lain belum lengkap.

| Exit | Status | Arti |
| --- | --- | --- |
| `0` | Pass | Ambang yang berlaku terpenuhi pada capture. |
| `1` | Fail | Ada hasil terukur yang gagal memenuhi ambang yang berlaku. |
| `2` | Blocked | Kontrak, fingerprint, atau bukti wajib belum dapat diverifikasi. |

Output berisi fingerprint target, hash suite/capture/runner, mode, denominator, status per kontrol dan segmen, serta expected/observed per kasus. Reviewer memeriksa bahwa adapter mengamati permukaan yang dimaksud dan bahwa fingerprint cocok dengan kandidat. Hasil lokal menjadi masukan untuk review gate dan pemilik keputusan.

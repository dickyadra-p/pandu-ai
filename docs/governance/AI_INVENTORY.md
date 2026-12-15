# AI System Inventory

Isi per use case atau komponen yang bisa dirilis independen. Rujuk [ERD](../ERD.md), [Architecture](../ARCHITECTURE.md), dan [Evaluation](../design/EVALUATION.md).

| Item | Nilai dan bukti |
| --- | --- |
| AI ID, bisnis, pemilik, tier | {{AI-001, tujuan, peran, RISK-ID}} |
| Pengguna, pemakaian yang disetujui dan batas | {{isi}} |
| Model/provider, surface API, model ID/revision, region, config | {{catat per lingkungan, termasuk fallback}} |
| Biaya dan quota | {{batas request/token/cost serta alert}} |
| System prompt, policy, dataset evaluasi, dan evaluation runner | {{versi/hash dan referensi yang diizinkan}} |
| Data input/output dan penyimpanan | {{kategori, akses, retensi log/cache, masking, penghapusan}} |
| Pemrosesan provider | {{review kontrak, tujuan, lokasi, retensi/logging, pemakaian data, approval}} |
| Tool/agent/n8n | {{tool allowlist, read/write, identitas, human approval, timeout/retry, audit}} |
| Batasan yang diketahui dan pemilik fallback | {{isi}} |
| Release fingerprint dan tanggal review | {{commit/digest + config/schema/model/prompt/guardrail version, tanggal dan owner}} |
| Status | {{draft/pilot/active/disabled/retired}} |

Untuk perubahan versi model/prompt/dataset yang material, catat dampak, uji ulang, dan keputusan di [Decision Log](../build/DECISION.md).

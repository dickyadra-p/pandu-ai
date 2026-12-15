# Bukti gate dan keputusan

## Rekaman minimum

Gunakan satu rekaman per check atau keputusan pada transisi yang dinilai. Simpan hasil dan dokumen terperinci di sumber yang berwenang. Tautkan ID rekaman ke Approval Log, Traceability, Results dan Release Plan. Gunakan waktu ISO 8601 dengan zona.

| Field | Isi |
| --- | --- |
| `key`, `id` | Nama check atau keputusan pada matriks dan ID unik dari register bukti |
| `mode` | `synthetic` untuk fixture dan `live` untuk bukti yang telah diperiksa terhadap sumber resmi |
| `target` | `project`, `environment`, `scope`, dan `revision` persis seperti permintaan. Gunakan ID yang stabil dan terverifikasi |
| `status`, `state` | Check memakai `Pass`, `Fail`, `Pending`, `Blocked`, `Skipped`, `Not run`, atau `N/A`. Keputusan memakai `Approved`, `Requested`, atau hasil negatif yang tercatat. State `current`, `revoked`, atau `superseded` |
| `actor`, `reviewer`, `source_ref` | Identitas pelaksana atau pembuat keputusan, reviewer, dan rujukan immutable yang dapat diperiksa. Pemilik gate memverifikasi peran dan kewenangan di sumber resmi |
| `observed_at`, `expires_at` | Waktu check atau keputusan, dan batas berlaku sesuai kebijakan proyek. Untuk approval operasi, batas paling akhir mengikuti window yang disetujui |

Untuk publikasi PRD, `revision` mengikat workspace, list, PRD Kind dan revisi draft. Untuk planning dan execute, ikat PRD@versi serta Intent@revisi, dan tambahkan Plan@revisi pada execute. Untuk kandidat, gunakan fingerprint canonical dari commit final, digest artefak, revisi manifest, konfigurasi perilaku dan versi komponen material yang berlaku. Simpan formula dan representasi canonical yang dipakai proyek. Simpan identitas environment yang ditinjau dan scope yang diotorisasi di target.

Jika promosi lintas environment memakai bukti G4 staging, pertahankan record staging asli dan buat rujukan review `g4-current` yang mengikat target promosi, fingerprint yang sama, dan penilaian selisih konfigurasi. Perubahan konfigurasi yang material memerlukan bukti baru pada kandidat yang berubah. Simpan snapshot status terkini dari sumber resmi saat review, termasuk pencabutan dan revisi pengganti.

## Transisi dan bukti yang jatuh tempo

| Transisi | Check dan keputusan minimum |
| --- | --- |
| `publish-prd` · sebelum G1 | `registry-list`, `business-capability`, `doc-owner`. Otorisasi resmi penulisan `prd-write-authorization` |
| `plan` · G1 → G2 | `g1-prd` dengan versi PRD resmi dan sign-off bisnis/IT yang berlaku. `intent-approval`, lalu `planning-request` |
| `execute` · G2 → Build | `g1-prd`, `g2-plan-review` dengan Plan native yang dipresentasikan. `intent-approval`, `planning-request`, lalu `execute-request` |
| `stage` · G3 | `g2-ready`, `mr-checks` termasuk review rekan dan pemeriksaan wajib, `build-provenance`, `target-binding`. `staging-authorization` dari pemilik yang berwenang |
| `evaluate` · G4 | `target-binding`, `deployed-fingerprint`, `functional-smoke` setelah readiness, `evaluation-audit-uat`, `rollback-rehearsal`. Reviewer G4 mencatat keputusan terpisah |
| `promote` · G5 | `g4-current`, `required-controls`, `target-binding`, `recovery-ready`, `value-ready` sesuai scope. `business-release`, `technical-release`, `operator-authorization` |
| `rollback` · recovery | `incident-or-rehearsal`, `known-good`, `target-binding`, `state-recovery`. `rollback-authorization` mengikuti runbook atau izin insiden yang berlaku |

Agregat seperti `required-controls` merujuk hasil kontrol minimum dan profil yang berlaku. Masukkan `N/A` yang disetujui hanya pada rincian check kondisional dengan alasan, reviewer, dan bukti applicability. Aggregate baru lulus setelah seluruh check yang berlaku terpenuhi.

Untuk rollback, ikat permintaan pada revisi aktif yang akan dipulihkan dan baseline yang akan diterapkan. Pada komponen stateless, `state-recovery` dapat lulus dari review yang membuktikan tidak ada perubahan state yang memerlukan restore. Pada komponen stateful, rujuk hasil verifikasi kompatibilitas, restore, atau strategi pemulihan yang disetujui.

## Urutan evaluasi

1. **No-Go** jika ada kegagalan kontrol wajib yang masih berlaku dan terverifikasi pada target yang diminta, walau ada bukti lain yang belum lengkap.
2. **Hold** jika bukti wajib belum ada, ambigu, usang, dicabut, diganti, atau berbeda mode/target. `Not run`, `Skipped` dan `N/A` pada check minimum juga menahan langkah.
3. **Ready for review** jika bukti minimum lengkap. Pemilik gate tetap mencatat keputusan dengan rujukan asli. `Pass` adalah hasil check. `Approved` adalah keputusan manusia yang sesuai wewenang. Validator mengeluarkan rekomendasi, kemudian alur resmi memberi otorisasi.

## Review suite terpilih

Gunakan [dry run suite proyek](../examples/PROJECT_EVAL_OFFLINE.md) untuk menyatukan laporan suite dengan packet bukti gate pada fingerprint target gabungan. Review G4 tetap memeriksa bukti di luar suite sesuai matriks transisi. Gunakan rekomendasi dan blocker pada laporan lokal untuk melengkapi Results dan keputusan pemilik gate. Ikuti [checklist adopsi](PROJECT_ADOPTION_CHECKLIST.md) untuk menghubungkan bukti suite, review G4, dan keputusan G5 di repo proyek.

## Validator lokal

[Validator Python](../../tools/gate_check.py) membaca target yang dipasok terpisah dan bundle JSON dengan `schema_version: 1` serta array `records`. Lihat [target dan bukti contoh](../examples/ci/target.synthetic.json) dan [bundel contoh](../examples/ci/evidence.synthetic.json).

```sh
python3 tools/gate_check.py --mode synthetic --action promote \
  --target docs/examples/ci/target.synthetic.json \
  --evidence docs/examples/ci/evidence.synthetic.json --at 2026-12-10T09:00:00Z
```

Kode keluar `0` berarti siap direview, `2` berarti Hold atau input invalid, dan `3` berarti No-Go. Validator mengecek format, mode, cakupan, keunikan, masa berlaku dan urutan keputusan. Di jalur live, adapter proyek mengambil target dari konfigurasi rilis yang diproteksi dan memverifikasi asal bukti, identitas, wewenang serta status persetujuan terkini di sumber resmi. Hasil validator dipakai bersama pemeriksaan tersebut. Simpan payload mentah di penyimpanan yang sesuai klasifikasi.

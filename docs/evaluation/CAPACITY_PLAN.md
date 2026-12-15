# Capacity, Concurrency & Stress Test Plan

**Owner** {{Lead/Infra}} · **Rilis** {{isi}} · **Status** {{Draft/In Review}} · **Target** {{MET/R-ID dan sumber}}

## Ukuran beban yang disepakati

| Input | Nilai, unit dan referensi |
| --- | --- |
| Populasi, shift, event/spike, pertumbuhan dan horizon | {{sumber Snowflake/Metabase/telemetri, periode, proyeksi, owner}} |
| Pengguna aktif bersamaan | {{peak sesi aktif pada definisi idle yang disepakati, segmen/journey}} |
| Request dan job per journey | {{mix read/write, request per sesi, Think time jika closed model, token dan ukuran input}} |
| Peak sustained RPS, peak burst dan headroom | {{observed atau proyeksi, satuan/durasi dan alasan headroom}} |
| Rata-rata latency/sojourn time pada beban target | {{detik dan cakupan server/queue, dengan cara ukur}} |
| Kuota dan kapasitas dependensi | {{RPM/TPM model, concurrency DB/worker, HPA, Redis, Snowflake/S3/n8n, cost limit}} |

Bedakan pengguna aktif bersamaan, request in-flight, virtual user alat uji, dan job queue. Untuk estimasi interval relatif stabil, peak request/menit ÷ 60 memberi RPS rata-rata per menit tersebut. Perkirakan request in-flight ≈ RPS × waktu respons rata-rata dalam detik pada boundary yang sama. Pisahkan burst dan variasi pendek. Gunakan p95/p99 sebagai target SLO. Untuk k6, kalibrasikan VU dari durasi iterasi dan model open/closed serta amati dropped iterations. Tanpa telemetry, ajukan asumsi skenario rendah, dasar, tinggi dan minta persetujuan owner. [Dokumentasi arrival-rate k6](https://grafana.com/docs/k6/latest/using-k6/scenarios/concepts/arrival-rate-vu-allocation/)

Untuk estimasi kuota, kalikan RPS target dengan porsi request yang memakai model, rata-rata jumlah panggilan per request, dan 60 untuk mendapat RPM. Estimasikan input dan output TPM terhadap batas kuota provider, termasuk retry dan variasi payload. Jalankan pilot untuk mengkalibrasi asumsi yang belum terukur.

## Skenario dan hasil

| Test | Env dan isolasi | Beban, durasi dan ramp | Ambang lulus/abort | Observabilitas, owner dan bukti |
| --- | --- | --- | --- | --- |
| {{TEST-ID baseline/load}} | {{staging dan gap terhadap prod}} | {{traffic mix dan peak target}} | {{p95/p99, error, queue, throughput dan cost}} | {{isi}} |
| {{TEST-ID spike/soak/stress}} | {{staging yang representatif}} | {{burst, durasi, batas saturasi}} | {{error/drop, recovery, quota dan safety limit}} | {{isi}} |
| {{TEST-ID validasi prod}} | {{cluster/pool AWS production terisolasi atau canary terbatas jika disetujui}} | {{batas trafik/durasi/biaya}} | {{global abort thresholds dan recovery}} | {{APP-ID, waktu, dashboard, operator}} |

1. Jalankan load hingga peak target, spike/soak dan stress sampai batas terukur di staging yang representatif. Dokumentasikan gap model/quota, cluster, data dan integrasi terhadap produksi. Gunakan data sintetis atau disetujui dan tandai trafik uji.
2. Untuk kebutuhan uji pada infrastruktur production, siapkan pool/service AWS yang terisolasi dan catat batas sistem bersama. Koordinasikan dengan Business Owner dan Infra/SRE. Di layanan live, validasi canary dilakukan dengan batas yang disetujui, observasi on-call dan penghentian otomatis/manual. Uji sampai saturasi dilakukan pada target yang terisolasi dari trafik bisnis.
3. Sebelum validasi produksi, catat otorisasi yang menyebut target, window, trafik, data, batas, owner stop, pengecualian integration side effect, dan rollback. Bila bukti staging belum cukup untuk G4, jadwalkan validasi terisolasi dengan persetujuan operasi tersendiri. Untuk validasi pasca-G5, jadikan hasilnya syarat lanjut rollout. Catat skenario dan hasil aktual di [Results](RESULTS.md).

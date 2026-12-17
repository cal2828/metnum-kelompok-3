# Laporan pengujian akhir SPL nonhomogen | Kelompok 3

17 Desember 2026, Windows, branch `feat/perbaikan-output-dayat`, dasar Git `4ad6c9e`.

**40 dari 40 skenario CLI lulus setelah perbaikan.** Seluruh 17 tes otomatis juga lulus. Tidak ada proses yang mengalami crash dalam pengujian akhir. Beberapa tes otomatis menguji kembali fungsi yang sama dengan skenario CLI.

| Tahap | Jumlah | PASS | FAIL | Keberhasilan |
|---|---:|---:|---:|---:|
| Tes otomatis sebelum perbaikan | 14 | 14 | 0 | 100% |
| CLI sebelum perbaikan, dengan kriteria yang dikoreksi | 40 | 36 | 4 | 90% |
| CLI setelah perbaikan | 40 | 40 | 0 | 100% |
| Tes otomatis setelah perbaikan | 17 | 17 | 0 | 100% |
| **Total akhir kedua kelompok** | **57** | **57** | **0** | **100%** |

## Cara menjalankan

```powershell
Set-Location C:\Users\hiday\Downloads\METNUM\metnum-kelompok-3
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe -m unittest -v
```

Python 3.10.6 dan NumPy 2.0.2 di dalam virtual environment. Pemeriksaan dependensi dengan pip check lulus. Perintah unittest menjalankan 17 tes yang disimpan di test_cli.py. Untuk 40 skenario CLI, proses terpisah menjalankan main.py melalui interpreter yang sama dengan masukan standar dan batas waktu 10 detik per proses. Lampiran berisi urutan input agar pengujian bisa diulang.

## Temuan dan perbaikan

| ID | Gejala awal | Penyebab dan perbaikan | Regresi |
|---|---|---|---|
| QA-21 | Jacobi mencapai batas, GS melaporkan konvergen ke (3,0) tanpa menjelaskan ketidakunikan. | Diagonal tak nol tidak menjamin matriks nonsingular. Periksa rank A dan [A b] bila dominansi ketat tidak terpenuhi. | Rank 1 dan 1. Tak hingga solusi. |
| QA-22 | Kedua metode mencapai batas tanpa diagnosis. | Pemeriksaan rank yang sama membedakan persamaan yang bertentangan. | Rank 1 dan 2. Tidak ada solusi. |
| QA-35 | Jawaban z membuka input manual dan menggeser jawaban berikutnya hingga input habis. | Semua jawaban selain ya dianggap tidak. Ulangi pertanyaan sampai pilihan valid. | z ditolak, Y diterima. |
| QA-38 | Pivot ditolak meski matriks diagonal memiliki solusi unik. | Ambang absolut 1e-9 terlalu besar untuk skala ini. Pemanggil kini memakai nilai minimum dari 1e-9 dan epsilon mesin dikali koefisien absolut terbesar. | Kedua metode mendapat (1,2) dalam 2 iterasi. |

Pada percobaan pertama, 5 dari 39 skenario gagal, termasuk QA-39 karena kriteria tes terlalu ketat. Kriteria dikoreksi sebelum perubahan kode, lalu seluruh tes awal diulang bersama QA-40. Untuk QA-21 dan QA-22, proses awal diberi pilihan metode agar hasil lama dapat diamati. Setelah perbaikan, program langsung kembali ke menu.

## Acuan dan batas pengukuran

- J berarti Jacobi, GS berarti Gauss-Seidel. Urutan hasil ganda adalah J / GS. Angka it menunjukkan jumlah iterasi. Mode 1 menjalankan J, mode 2 menjalankan GS, mode 3 menjalankan keduanya.
- B menggunakan A=[[4,1],[1,3]] dan b=(6,7). Dn menggunakan diagonal 4, dua diagonal tetangga -1, elemen lain 0, dan b=Ax untuk x=(1,-2,3,-4,...). I2 adalah identitas 2x2. Default manual memakai x0 nol, toleransi 1e-4, batas 100 dan mode 3.
- E adalah maksimum selisih absolut antara solusi tercetak dan numpy.linalg.solve. R adalah maksimum residual absolut yang dilaporkan untuk SPL awal. Pengujian numerik memeriksa tiap baris Ax, b, residual absolut dan maksimum, termasuk setelah pivot. Perbandingan mengizinkan pembulatan tampilan. E diperiksa terhadap toleransi dengan tambahan 5e-12 kali norma maksimum acuan untuk pembulatan solusi.
- Kriteria berhenti memakai perubahan maksimum antariterasi. R dan E tidak harus di bawah toleransi tersebut. Pada QA-39, norma maksimum matriks iterasi kedua metode adalah q=0,9. Batas galat solusi dari kontraksi adalah q/(1-q) kali perubahan terakhir, sehingga batas tes E adalah 9 kali toleransi. Galat langkah tetap diperiksa terhadap toleransi asli. Tidak ada rumus solver yang diubah.
- Untuk sistem divergen, nilai terakhir tidak diperlakukan sebagai solusi. Pada QA-07 solusi eksak tetap diperiksa. Untuk kasus singular tidak digunakan acuan solusi tunggal. Rank dihitung secara numerik setelah penskalaan kolom. Matriks hampir singular bisa sensitif terhadap presisi.
- Lebar tabel riwayat diperiksa berdasarkan jumlah karakter pada keluaran tanpa warna dengan COLUMNS 48, 65, 80 atau 100. QA-40 juga mengukur tabel substitusi. Warna konsol Windows interaktif tidak diuji secara visual.

## Label preset

Nilai pada menu dibaca sebagai angka atau pecahan, dibandingkan dengan numpy.linalg.solve dan disubstitusikan ke persamaan asli.

| Preset | Label dan hasil acuan | Hasil |
|---|---|---|
| 1 | (1, 2, -1) | PASS |
| 2 | (1, 2, -1, 1) | PASS |
| 3 | (1, 2, 3) | PASS |
| 4 | (34/19, 35/19) | PASS |

## Hasil per skenario CLI

| ID | Skenario | Input | Hasil yang diharapkan | Hasil aktual akhir | Awal | Akhir |
|---|---|---|---|---|---|---|
| QA-01 | Startup dan keluar | 0 | Menu tampil dan keluar normal | Tampil SPL NONHOMOGEN, [0] Keluar, Program selesai | PASS | PASS |
| QA-02 | Dominan diagonal | Preset 1, mode 3 | Label cocok, J dan GS konvergen | Label cocok. 8 it, E=1.8e-05, R=0.000221 / 5 it, E=1.3e-06, R=1.26e-05 | PASS | PASS |
| QA-03 | Jacobi saja | Preset 1, mode 1 | Jacobi saja, konvergen | Label cocok. 8 it, E=1.8e-05, R=0.000221 | PASS | PASS |
| QA-04 | Gauss-Seidel saja | Preset 1, mode 2 | Gauss-Seidel saja, konvergen | Label cocok. 5 it, E=1.3e-06, R=1.26e-05 | PASS | PASS |
| QA-05 | Empat variabel | Preset 2, mode 3 | Label cocok, J dan GS konvergen | Label cocok. 13 it, E=1.9e-05, R=0.000255 / 6 it, E=8.4e-06, R=7.7e-05 | PASS | PASS |
| QA-06 | Pivot diagonal nol | Preset 3, mode 3 | Label cocok, pivot lalu kedua metode konvergen | Label cocok. 9 it, E=3.1e-05, R=0.000167 / 7 it, E=3.7e-07, R=1.79e-06 | PASS | PASS |
| QA-07 | Non-dominan divergen | Preset 4, mode 3 | Label cocok, keduanya divergen | Label 34/19, 35/19 cocok. Divergen J/GS 19/6 | PASS | PASS |
| QA-08 | Manual 2x2 | D2, 80 kolom | Keduanya konvergen, semua kolom rapi | 9 it, E=7.6e-06, R=3.43e-05 / 6 it, E=4.8e-07, R=1.79e-06 | PASS | PASS |
| QA-09 | Manual 3x3 | D3, 80 kolom | Keduanya konvergen, semua kolom rapi | 11 it, E=3.1e-05, R=0.000153 / 7 it, E=4.8e-06, R=1.67e-05 | PASS | PASS |
| QA-10 | Manual 4x4 | D4, 100 kolom | Keduanya konvergen, semua kolom rapi | 13 it, E=2.5e-05, R=0.000133 / 8 it, E=6.4e-06, R=2.15e-05 | PASS | PASS |
| QA-11 | Manual 5x5 | D5, 65 kolom | Keduanya konvergen, semua kolom rapi | 14 it, E=3.3e-05, R=0.000179 / 9 it, E=4.7e-06, R=1.53e-05 | PASS | PASS |
| QA-12 | Manual 10x10 | D10, 65 kolom | Keduanya konvergen, semua kolom rapi | 17 it, E=2.6e-05, R=0.000155 / 10 it, E=1.7e-05, R=3.81e-05 | PASS | PASS |
| QA-13 | Toleransi | B, tol=0.01 | E dalam toleransi | 6 it, E=0.0012, R=0.00405 / 4 it, E=0.00029, R=0.00106 | PASS | PASS |
| QA-14 | Toleransi | B, tol=1e-06 | E dalam toleransi | 13 it, E=1.7e-07, R=7.81e-07 / 8 it, E=1.4e-08, R=5.12e-08 | PASS | PASS |
| QA-15 | Toleransi | B, tol=1e-10 | E dalam toleransi | 21 it, E=1e-11, R=3.77e-11 / 11 it, E=1e-11, R=2.96e-11 | PASS | PASS |
| QA-16 | Tebakan awal eksak | B, x0=(1,2) | Keduanya 1 iterasi | 1 it, E=0, R=0 / 1 it, E=0, R=0 | PASS | PASS |
| QA-17 | Tebakan awal negatif | B, x0=(-5,4) | Konvergen ke (1,2) | 10 it, E=2.4e-05, R=8.84e-05 / 6 it, E=2e-06, R=7.37e-06 | PASS | PASS |
| QA-18 | Batas maksimum | B, k=1 | Dua status tidak konvergen | Tampil Tidak konvergen &#124; Jumlah iterasi = 1, Tidak konvergen  Tidak konvergen, Kedua metode belum | PASS | PASS |
| QA-19 | Hanya satu berhasil | B, k=7 | Hanya GS konvergen | Tampil Hanya Gauss-Seidel, Tidak konvergen &#124; | PASS | PASS |
| QA-20 | Non-dominan konvergen | C=[[1,2],[1,4]], b=(5,9) | Peringatan, kedua metode konvergen | 33 it, E=6.1e-05, R=7.63e-05 / 17 it, E=6.1e-05, R=3.05e-05 | PASS | PASS |
| QA-21 | Singular konsisten | S=[[1,2],[2,4]], b=(3,6), k=5 | tak hingga, tanpa iterasi | SPL memiliki tak hingga banyak solusi. | FAIL | PASS |
| QA-22 | Singular inkonsisten | S=[[1,2],[2,4]], b=(3,7), k=5 | tidak konsisten, tanpa iterasi | SPL tidak konsisten. Tidak ada solusi. | FAIL | PASS |
| QA-23 | Pivot gagal | [[0,1],[0,3]], b=(2,4) | Hentikan tanpa pembagian nol | Tampil Pivot gagal, Iterasi dibatalkan | PASS | PASS |
| QA-24 | Huruf pada ukuran | B, sisipkan ['abc'] sebelum input terkait | Tolak, minta ulang, B konvergen | Ditolak, input ulang diterima. 10 it, E=8e-06, R=2.81e-05 / 6 it, E=2e-06, R=7.37e-06 | PASS | PASS |
| QA-25 | Ukuran negatif | B, sisipkan [-3] sebelum input terkait | Tolak, minta ulang, B konvergen | Ditolak, input ulang diterima. 10 it, E=8e-06, R=2.81e-05 / 6 it, E=2e-06, R=7.37e-06 | PASS | PASS |
| QA-26 | Huruf pada koefisien | B, sisipkan ['abc'] sebelum input terkait | Tolak, minta ulang, B konvergen | Ditolak, input ulang diterima. 10 it, E=8e-06, R=2.81e-05 / 6 it, E=2e-06, R=7.37e-06 | PASS | PASS |
| QA-27 | NaN | B, sisipkan ['NaN'] sebelum input terkait | Tolak, minta ulang, B konvergen | Ditolak, input ulang diterima. 10 it, E=8e-06, R=2.81e-05 / 6 it, E=2e-06, R=7.37e-06 | PASS | PASS |
| QA-28 | Infinity | B, sisipkan ['infinity'] sebelum input terkait | Tolak, minta ulang, B konvergen | Ditolak, input ulang diterima. 10 it, E=8e-06, R=2.81e-05 / 6 it, E=2e-06, R=7.37e-06 | PASS | PASS |
| QA-29 | Toleransi negatif | B, sisipkan [-1] sebelum input terkait | Tolak, minta ulang, B konvergen | Ditolak, input ulang diterima. 10 it, E=8e-06, R=2.81e-05 / 6 it, E=2e-06, R=7.37e-06 | PASS | PASS |
| QA-30 | Batas negatif | B, sisipkan [-2] sebelum input terkait | Tolak, minta ulang, B konvergen | Ditolak, input ulang diterima. 10 it, E=8e-06, R=2.81e-05 / 6 it, E=2e-06, R=7.37e-06 | PASS | PASS |
| QA-31 | Menu utama salah | B, sisipkan [9] sebelum input terkait | Tolak, minta ulang, B konvergen | Ditolak, input ulang diterima. 10 it, E=8e-06, R=2.81e-05 / 6 it, E=2e-06, R=7.37e-06 | PASS | PASS |
| QA-32 | Metode salah | B, sisipkan ['z'] sebelum input terkait | Tolak, minta ulang, B konvergen | Ditolak, input ulang diterima. 10 it, E=8e-06, R=2.81e-05 / 6 it, E=2e-06, R=7.37e-06 | PASS | PASS |
| QA-33 | Homogen | B, sisipkan [4, 1, 0, 1, 3, 0] sebelum input terkait | Tolak, minta ulang, B konvergen | Ditolak, input ulang diterima. 10 it, E=8e-06, R=2.81e-05 / 6 it, E=2e-06, R=7.37e-06 | PASS | PASS |
| QA-34 | Preset salah | 2, 9, 1, 3 | Pesan validasi lalu perbandingan | Tampil Masukkan angka 1 sampai 4, Perbandingan metode | PASS | PASS |
| QA-35 | Pilihan Y/n salah | B, masukkan z lalu Y | Tolak z lalu terima Y | Ditolak, input ulang diterima. 10 it, E=8e-06, R=2.81e-05 / 6 it, E=2e-06, R=7.37e-06 | FAIL | PASS |
| QA-36 | Notasi ilmiah | I2, b=[-2e-12, 3e-13], tol=1e-15 | Tanda dan eksponen benar, kolom sejajar | 2 it, E=0, R=0 / 2 it, E=0, R=0 | PASS | PASS |
| QA-37 | Notasi ilmiah | I2, b=[-900000000.0, 2000000000.0], tol=1e-15 | Tanda dan eksponen benar, kolom sejajar | 2 it, E=0, R=0 / 2 it, E=0, R=0 | PASS | PASS |
| QA-38 | Diagonal kecil tak nol | A=1e-12 I2, b=(1e-12,2e-12) | Keduanya memperoleh (1,2) | 2 it, E=0, R=0 / 2 it, E=0, R=0 | FAIL | PASS |
| QA-39 | Riwayat panjang | [[1,0.9],[0.9,1]], b=(1.9,1.9), k=300 | Ringkas tengah, solusi akurat | 95 it, E=4.5e-05, R=8.55e-05 / 38 it, E=0.00037, R=7.03e-05 | PASS | PASS |
| QA-40 | Substitusi pada angka ekstrem | I2, b=(-2e-12,9e8), lebar 48 | Tabel substitusi muat 48 kolom | 2 it, E=0, R=0 / 2 it, E=0, R=0 | PASS | PASS |

## Tes otomatis tersimpan

| ID | Skenario | Input | Hasil yang diharapkan | Hasil aktual | Status |
|---|---|---|---|---|---|
| UT-01 | test_batas_iterasi | B, k=1 | Keduanya belum konvergen | Dua status gagal mencapai toleransi, tanpa solusi akhir | PASS |
| UT-02 | test_diagonal_kecil | 1e-12 I2, b=(1e-12,2e-12) | Dua solusi dengan x2=2 | Dua keluaran solusi, x2=2 | PASS |
| UT-03 | test_diagonal_nol | Preset 3 | Pivot, solusi cocok NumPy | Pivot tampil dan solusi sesuai | PASS |
| UT-04 | test_dinamis_4x4 | Preset 2 | Tampil x4, sesuai NumPy | x4 tampil dan solusi sesuai | PASS |
| UT-05 | test_dominan_3x3 | Preset 1 | Selisih 3 iterasi | Selisih 3, solusi sesuai NumPy | PASS |
| UT-06 | test_gauss_seidel | Preset 1, mode 2 | 5 iterasi tanpa perbandingan | 5 iterasi, tanpa perbandingan | PASS |
| UT-07 | test_gauss_seidel_gagal | GS langsung, A=[[0,1],[1,2]], b=(2,5) | Status gagal | Gagal ditampilkan | PASS |
| UT-08 | test_jacobi | Preset 1, mode 1 | 8 iterasi tanpa perbandingan | 8 iterasi, tanpa perbandingan | PASS |
| UT-09 | test_konfirmasi_tebakan | B, z lalu Y | Tolak z, gunakan nol | Pesan validasi, tanpa prompt x1, dua solusi | PASS |
| UT-10 | test_manual_2x2 | B | Dua solusi cocok NumPy | Dua solusi dan residual sesuai | PASS |
| UT-11 | test_nilai_tidak_valid_dan_seri | I2, b=(1,2), nan dan inf, lalu 0,0001 | Tolak dua input, iterasi seri | Dua peringatan, hasil seri | PASS |
| UT-12 | test_non_dominan_divergen | Preset 4 | Dua status divergen | Keduanya divergen, tanpa solusi hampiran | PASS |
| UT-13 | test_pivot_gagal | A=[[0,1],[0,3]], b=(2,4) | Pesan pivot gagal | Pivot gagal ditampilkan | PASS |
| UT-14 | test_relatif_nol | I2, b=(0,2), x0=(1,1) | Galat relatif awal tak hingga | Keduanya menghasilkan inf | PASS |
| UT-15 | test_satu_konvergen | B, k=7 | Hanya GS konvergen | Kesimpulan hanya GS | PASS |
| UT-16 | test_singular | S dari QA-21/22, kedua b | Diagnosis berbeda tanpa iterasi | Dua diagnosis benar tanpa iterasi | PASS |
| UT-17 | test_tabel_12_variabel | I12, b=(1,...,12), lebar 65 | Kolom dibagi, x12 tampil | Beberapa blok, x12 ada, lebar maksimal 65 | PASS |

## Cuplikan stdout aktual

### QA-02

```text
Perbandingan metode
--------------------------------------------------------------------
Ukuran                  Jacobi  Gauss-Seidel
-----------------  -----------  ------------
Status               Konvergen     Konvergen
Iterasi                      8             5
Galat mutlak       8.49935e-05   2.38922e-05
Galat relatif (%)     0.008499      0.002389
Maks |Ax - b|         0.000221   1.26261e-05
x1                    1.000013      1.000001
x2                    1.999989      2.000000
x3                   -0.999982     -1.000000

Kesimpulan: Gauss-Seidel memerlukan 3 iterasi lebih sedikit.
```

### QA-21

```text
Matriks singular secara numerik
--------------------------------------------------------------------
Rank A = 1   |   Rank [A b] = 1
SPL memiliki tak hingga banyak solusi.
Tidak ada solusi unik. Iterasi dibatalkan.
```

### QA-22

```text
Matriks singular secara numerik
--------------------------------------------------------------------
Rank A = 1   |   Rank [A b] = 2
SPL tidak konsisten. Tidak ada solusi.
Tidak ada solusi unik. Iterasi dibatalkan.
```

## Berkas dan Git

- output_formatter.py menampilkan rank dan diagnosis untuk sistem singular.
- main.py mengatur ambang pivot dan memeriksa rank sebelum menjalankan iterasi.
- input_handler.py memvalidasi pilihan tebakan awal.
- test_cli.py menambah tiga tes regresi. TEST_REPORT.md menyimpan hasil ini.
- jacobi.py, gauss_seidel.py dan matrix_utils.py tidak diubah. Berkas .gitignore dan pengeluaran lima cache dari indeks sudah ada sebelum QA.

Status dan statistik kumulatif sejak HEAD, termasuk perubahan sebelum QA. git diff --stat tidak mencakup berkas baru atau perubahan yang sudah di-stage.

```text
$ git status -sb
## feat/perbaikan-output-dayat
D  __pycache__/gauss_seidel.cpython-314.pyc
D  __pycache__/input_handler.cpython-314.pyc
D  __pycache__/jacobi.cpython-314.pyc
D  __pycache__/matrix_utils.cpython-314.pyc
D  __pycache__/output_formatter.cpython-314.pyc
 M input_handler.py
 M main.py
 M output_formatter.py
?? .gitignore
?? TEST_REPORT.md
?? test_cli.py

$ git diff --stat
 input_handler.py    |  12 +-
 main.py             |  87 +++++++------
 output_formatter.py | 347 ++++++++++++++++++++++++++++++++++------------------
 3 files changed, 288 insertions(+), 158 deletions(-)
```

## Lampiran input CLI

Setiap elemen adalah satu baris masukan. String kosong berarti menekan Enter. Angka terakhir 0 keluar dari menu. Lebar mengacu pada COLUMNS.

- QA-01 (80) `[0]`
- QA-02 (80) `[2, 1, 3, 0]`
- QA-03 (80) `[2, 1, 1, 0]`
- QA-04 (80) `[2, 1, 2, 0]`
- QA-05 (80) `[2, 2, 3, 0]`
- QA-06 (80) `[2, 3, 3, 0]`
- QA-07 (80) `[2, 4, 3, 0]`
- QA-08 (80) `[1, 2, 4.0, -1.0, 6.0, -1.0, 4.0, -9.0, "", "", "", 3, 0]`
- QA-09 (80) `[1, 3, 4.0, -1.0, 0.0, 6.0, -1.0, 4.0, -1.0, -12.0, 0.0, -1.0, 4.0, 14.0, "", "", "", 3, 0]`
- QA-10 (100) `[1, 4, 4.0, -1.0, 0.0, 0.0, 6.0, -1.0, 4.0, -1.0, 0.0, -12.0, 0.0, -1.0, 4.0, -1.0, 18.0, 0.0, 0.0, -1.0, 4.0, -19.0, "", "", "", 3, 0]`
- QA-11 (65) `[1, 5, 4.0, -1.0, 0.0, 0.0, 0.0, 6.0, -1.0, 4.0, -1.0, 0.0, 0.0, -12.0, 0.0, -1.0, 4.0, -1.0, 0.0, 18.0, 0.0, 0.0, -1.0, 4.0, -1.0, -24.0, 0.0, 0.0, 0.0, -1.0, 4.0, 24.0, "", "", "", 3, 0]`
- QA-12 (65) `[1, 10, 4.0, -1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 6.0, -1.0, 4.0, -1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -12.0, 0.0, -1.0, 4.0, -1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 18.0, 0.0, 0.0, -1.0, 4.0, -1.0, 0.0, 0.0, 0.0, 0.0, 0.0, -24.0, 0.0, 0.0, 0.0, -1.0, 4.0, -1.0, 0.0, 0.0, 0.0, 0.0, 30.0, 0.0, 0.0, 0.0, 0.0, -1.0, 4.0, -1.0, 0.0, 0.0, 0.0, -36.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.0, 4.0, -1.0, 0.0, 0.0, 42.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.0, 4.0, -1.0, 0.0, -48.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.0, 4.0, -1.0, 54.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.0, 4.0, -49.0, "", "", "", 3, 0]`
- QA-13 (80) `[1, 2, 4, 1, 6, 1, 3, 7, "", 0.01, "", 3, 0]`
- QA-14 (80) `[1, 2, 4, 1, 6, 1, 3, 7, "", 1e-06, "", 3, 0]`
- QA-15 (80) `[1, 2, 4, 1, 6, 1, 3, 7, "", 1e-10, "", 3, 0]`
- QA-16 (80) `[1, 2, 4, 1, 6, 1, 3, 7, "n", 1, 2, "", "", 3, 0]`
- QA-17 (80) `[1, 2, 4, 1, 6, 1, 3, 7, "n", -5, 4, "", "", 3, 0]`
- QA-18 (80) `[1, 2, 4, 1, 6, 1, 3, 7, "", "", 1, 3, 0]`
- QA-19 (80) `[1, 2, 4, 1, 6, 1, 3, 7, "", "", 7, 3, 0]`
- QA-20 (80) `[1, 2, 1, 2, 5, 1, 4, 9, "", "", "", 3, 0]`
- QA-21 (80) `[1, 2, 1, 2, 3, 2, 4, 6, "", "", 5, 0]`
- QA-22 (80) `[1, 2, 1, 2, 3, 2, 4, 7, "", "", 5, 0]`
- QA-23 (80) `[1, 2, 0, 1, 2, 0, 3, 4, "", "", "", 0]`
- QA-24 (80) `[1, "abc", 2, 4, 1, 6, 1, 3, 7, "", "", "", 3, 0]`
- QA-25 (80) `[1, -3, 2, 4, 1, 6, 1, 3, 7, "", "", "", 3, 0]`
- QA-26 (80) `[1, 2, "abc", 4, 1, 6, 1, 3, 7, "", "", "", 3, 0]`
- QA-27 (80) `[1, 2, "NaN", 4, 1, 6, 1, 3, 7, "", "", "", 3, 0]`
- QA-28 (80) `[1, 2, "infinity", 4, 1, 6, 1, 3, 7, "", "", "", 3, 0]`
- QA-29 (80) `[1, 2, 4, 1, 6, 1, 3, 7, "", -1, "", "", 3, 0]`
- QA-30 (80) `[1, 2, 4, 1, 6, 1, 3, 7, "", "", -2, "", 3, 0]`
- QA-31 (80) `[9, 1, 2, 4, 1, 6, 1, 3, 7, "", "", "", 3, 0]`
- QA-32 (80) `[1, 2, 4, 1, 6, 1, 3, 7, "", "", "", "z", 3, 0]`
- QA-33 (80) `[1, 2, 4, 1, 0, 1, 3, 0, 4, 1, 6, 1, 3, 7, "", "", "", 3, 0]`
- QA-34 (80) `[2, 9, 1, 3, 0]`
- QA-35 (80) `[1, 2, 4, 1, 6, 1, 3, 7, "z", "Y", "", "", 3, 0]`
- QA-36 (80) `[1, 2, 1.0, 0.0, -2e-12, 0.0, 1.0, 3e-13, "", 1e-15, "", 3, 0]`
- QA-37 (80) `[1, 2, 1.0, 0.0, -900000000.0, 0.0, 1.0, 2000000000.0, "", 1e-15, "", 3, 0]`
- QA-38 (80) `[1, 2, 1e-12, 0.0, 1e-12, 0.0, 1e-12, 2e-12, "", "", "", 3, 0]`
- QA-39 (80) `[1, 2, 1, 0.9, 1.9, 0.9, 1, 1.9, "", "", 300, 3, 0]`
- QA-40 (48) `[1, 2, 1.0, 0.0, -2e-12, 0.0, 1.0, 900000000.0, "", "", "", 3, 0]`

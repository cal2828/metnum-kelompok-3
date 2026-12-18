"""Uji alur CLI dan verifikasi numerik tanpa dependensi pengujian tambahan."""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import numpy as np

import main
from output_formatter import _substitusi, _hasil_tampilan, tampilkan_hasil_metode


class UjiSPL(unittest.TestCase):
    def cli(self, *jawaban):
        out = io.StringIO()
        with patch("builtins.input", side_effect=[*jawaban, "0"]), redirect_stdout(out):
            main.main()
        teks = out.getvalue()
        self.assertNotIn("\033", teks)
        self.assertIn("Program selesai", teks)
        return teks

    def cek_solusi(self, A, b, eksak, tol=1e-4, batas=100):
        acuan = np.linalg.solve(A, b)
        np.testing.assert_allclose(acuan, eksak, atol=1e-12)
        M, c, _, _ = main.pivot_otomatis(A, b)
        for metode in (main.selesaikan_jacobi, main.gauss_seidel):
            h = metode(M, c, [0.] * len(b), tol, batas)
            h = _hasil_tampilan(h)
            self.assertTrue(h["konvergen"])
            self.assertLessEqual(h["galat_akhir"], tol)
            x = h["solusi"]
            np.testing.assert_allclose(x, acuan, atol=tol, rtol=0)
            residual = np.abs(np.dot(A, x) - b)
            np.testing.assert_allclose([r for _, _, r in _substitusi(A, b, x)],
                                       residual, atol=1e-12)
            self.assertLessEqual(max(residual), np.linalg.norm(A, np.inf) * tol)

    def preset(self, nomor, eksak):
        with patch("builtins.input", return_value=nomor), redirect_stdout(io.StringIO()):
            _, A, b, _, t, k = main.pilih_preset_demo()
        self.cek_solusi(A, b, eksak, t, k)
        teks = self.cli("2", nomor, "")
        self.assertEqual(teks.count("Substitusi balik"), 2)
        self.assertIn("Perbandingan metode", teks)
        return teks

    def test_manual_2x2(self):
        teks = self.cli("1", "2", "4", "1", "6", "1", "3", "7", "", "", "", "3")
        self.assertEqual(teks.count("Solusi hampiran"), 2)
        self.cek_solusi([[4, 1], [1, 3]], [6, 7], [1, 2])

    def test_dominan_3x3(self):
        self.assertIn("3 iterasi lebih sedikit", self.preset("1", [1, 2, -1]))

    def test_dinamis_4x4(self):
        self.assertIn("x4 =", self.preset("2", [1, 2, -1, 1]))

    def test_diagonal_nol(self):
        self.assertIn("SETELAH AUTO-PIVOTING", self.preset("3", [1, 2, 3]))

    def test_singular(self):
        for rhs, pesan in [("6", "tak hingga"), ("7", "tidak konsisten")]:
            with self.subTest(rhs=rhs):
                teks = self.cli("1", "2", "1", "2", "3", "2", "4", rhs, "", "", "")
                self.assertIn(pesan, teks)
                self.assertNotIn("Jumlah iterasi", teks)

    def test_diagonal_kecil(self):
        teks = self.cli("1", "2", "1e-12", "0", "1e-12", "0", "1e-12", "2e-12",
                        "", "", "", "3")
        self.assertEqual(teks.count("Solusi hampiran"), 2)
        self.assertEqual(teks.count("x2 = 2\n"), 2)

    def test_konfirmasi_tebakan(self):
        teks = self.cli("1", "2", "4", "1", "6", "1", "3", "7", "z", "Y", "", "", "3")
        self.assertIn("Pilih Y atau n", teks)
        self.assertNotIn("Tebakan awal x1", teks)
        self.assertEqual(teks.count("Solusi hampiran"), 2)

    def test_pivot_gagal(self):
        self.assertIn("Pivot gagal", self.cli("1", "2", "0", "1", "2", "0", "3", "4",
                                              "", "", ""))

    def test_non_dominan_divergen(self):
        teks = self.cli("2", "4", "3")
        self.assertEqual(teks.count("Divergen |"), 2)
        self.assertNotIn("Solusi hampiran", teks)
        np.testing.assert_allclose(np.linalg.solve([[1, 5], [4, 1]], [11, 9]),
                                   [34/19, 35/19])

    def test_jacobi(self):
        teks = self.cli("2", "1", "1")
        self.assertIn("Jumlah iterasi = 8", teks)
        self.assertNotIn("Perbandingan metode", teks)

    def test_gauss_seidel(self):
        teks = self.cli("2", "1", "2")
        self.assertIn("Jumlah iterasi = 5", teks)
        self.assertNotIn("Perbandingan metode", teks)

    def test_batas_iterasi(self):
        teks = self.cli("1", "2", "4", "1", "6", "1", "3", "7", "", "", "1", "3")
        self.assertEqual(teks.count("Tidak konvergen |"), 2)
        self.assertNotIn("Solusi hampiran", teks)

    def test_satu_konvergen(self):
        teks = self.cli("1", "2", "4", "1", "6", "1", "3", "7", "", "", "7", "3")
        self.assertIn("Hanya Gauss-Seidel", teks)

    def test_nilai_tidak_valid_dan_seri(self):
        teks = self.cli("1", "2", "nan", "1", "0", "1", "0", "1", "2", "", "inf",
                        "0,0001", "", "3")
        self.assertEqual(teks.count("angka berhingga"), 2)
        self.assertIn("jumlah iterasi yang sama", teks)

    def test_gauss_seidel_gagal(self):
        A, b = [[0, 1], [1, 2]], [2, 5]
        out = io.StringIO()
        with redirect_stdout(out):
            tampilkan_hasil_metode(main.gauss_seidel(A, b), A, b)
        self.assertIn("Gagal", out.getvalue())

    def test_relatif_nol(self):
        for metode in (main.selesaikan_jacobi, main.gauss_seidel):
            h = metode([[1, 0], [0, 1]], [0, 2], [1, 1])
            self.assertTrue(np.isinf(h["riwayat"][0]["galat_relatif"]))

    @patch("output_formatter._lebar", return_value=65)
    def test_tabel_12_variabel(self, _):
        data = [str(int(i == j)) if j < 12 else str(i+1)
                for i in range(12) for j in range(13)]
        teks = self.cli("1", "12", *data, "", "", "", "1")
        tabel = teks.split("terdefinisi)")[-1].split("Galat mutlak akhir")[0]
        self.assertIn("x12", tabel)
        self.assertGreater(tabel.count("Iter"), 1)
        self.assertLessEqual(max(map(len, tabel.splitlines())), 65)


if __name__ == "__main__":
    unittest.main()

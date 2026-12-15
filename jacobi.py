"""
Modul: jacobi.py
Peran: Anggota 4 - Developer Metode Jacobi
"""

import math


def selesaikan_jacobi(A, b, x0, tol=1e-4, max_iter=100):
    """Menyelesaikan SPL A * x = b menggunakan metode Iterasi Jacobi."""
    n = len(A)
    x_lama = [float(val) for val in x0]
    riwayat = []

    for k in range(1, max_iter + 1):
        x_baru = [0.0] * n

        for i in range(n):
            sigma = 0.0
            for j in range(n):
                if j != i:
                    sigma += A[i][j] * x_lama[j]
            x_baru[i] = (b[i] - sigma) / A[i][i]

        if any(math.isnan(val) or math.isinf(val) or abs(val) > 1e12 for val in x_baru):
            return {
                "metode": "Iterasi Jacobi",
                "solusi": x_baru,
                "konvergen": False,
                "status": "Divergen (nilai membesar tak hingga)",
                "jumlah_iterasi": k,
                "galat_akhir": float("inf"),
                "riwayat": riwayat,
            }

        galat_mutlak = max(abs(x_baru[i] - x_lama[i]) for i in range(n))
        galat_relatif_list = []
        for i in range(n):
            if abs(x_baru[i]) > 1e-15:
                galat_relatif_list.append(abs((x_baru[i] - x_lama[i]) / x_baru[i]) * 100.0)
        galat_relatif = max(galat_relatif_list) if galat_relatif_list else 0.0

        riwayat.append({
            "iterasi": k,
            "x": list(x_baru),
            "galat_mutlak": galat_mutlak,
            "galat_relatif": galat_relatif,
        })

        if galat_mutlak <= tol:
            return {
                "metode": "Iterasi Jacobi",
                "solusi": x_baru,
                "konvergen": True,
                "status": "Konvergen",
                "jumlah_iterasi": k,
                "galat_akhir": galat_mutlak,
                "riwayat": riwayat,
            }

        x_lama = x_baru

    return {
        "metode": "Iterasi Jacobi",
        "solusi": x_lama,
        "konvergen": False,
        "status": f"Maksimum iterasi ({max_iter}) tercapai sebelum konvergen",
        "jumlah_iterasi": max_iter,
        "galat_akhir": riwayat[-1]["galat_mutlak"] if riwayat else float("inf"),
        "riwayat": riwayat,
    }
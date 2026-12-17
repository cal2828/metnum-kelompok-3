STATUS_TANPA_PIVOT = "tidak_perlu_pivot"
STATUS_PIVOT_BERHASIL = "pivot_berhasil"
STATUS_GAGAL_SINGULAR = "gagal_singular"


def _validasi_matriks_persegi(A):
    if not A:
        raise ValueError("Matriks A tidak boleh kosong.")

    n = len(A)
    for i in range(n):
        baris = A[i]
        if len(baris) != n:
            raise ValueError(
                f"Matriks A harus persegi; baris {i} punya {len(baris)} kolom, seharusnya {n}."
            )
    return n


def _validasi_vektor_b(b, n):
    if len(b) != n:
        raise ValueError(
            f"Panjang vektor b ({len(b)}) harus sama dengan ukuran matriks ({n})."
        )


def _salin_matriks(A):
    salinan = []
    for baris in A:
        salinan.append(list(baris))
    return salinan


def _salin_vektor(b):
    salinan = []
    for nilai in b:
        salinan.append(nilai)
    return salinan


def deteksi_diagonal_nol(A, tol=1e-9):
    n = _validasi_matriks_persegi(A)

    baris_nol = []
    for i in range(n):
        if abs(A[i][i]) <= tol:
            baris_nol.append(i)

    return baris_nol


def cek_dominan_diagonal(A):
    n = _validasi_matriks_persegi(A)

    for i in range(n):
        diagonal = abs(A[i][i])

        jumlah_lain = 0
        for j in range(n):
            if j != i:
                jumlah_lain = jumlah_lain + abs(A[i][j])

        if diagonal <= jumlah_lain:
            return False

    return True


def evaluasi_dominansi_diagonal(A):
    n = _validasi_matriks_persegi(A)

    semua_lebih_besar_sama = True
    ada_yang_ketat = False

    for i in range(n):
        diagonal = abs(A[i][i])
        jumlah_lain = sum(abs(A[i][j]) for j in range(n) if j != i)

        if diagonal < jumlah_lain:
            semua_lebih_besar_sama = False
            break
        elif diagonal > jumlah_lain:
            ada_yang_ketat = True

    if not semua_lebih_besar_sama:
        return "tidak"
    if ada_yang_ketat:
        return "strict"
    return "weak"


def tukar_baris(A, b, i, j):
    n = _validasi_matriks_persegi(A)
    _validasi_vektor_b(b, n)

    if i < 0 or i >= n or j < 0 or j >= n:
        raise IndexError("Indeks baris di luar jangkauan.")

    A_baru = _salin_matriks(A)
    b_baru = _salin_vektor(b)

    A_baru[i], A_baru[j] = A_baru[j], A_baru[i]
    b_baru[i], b_baru[j] = b_baru[j], b_baru[i]

    return A_baru, b_baru


def _pilih_kandidat_pivot(A, i, tol):
    n = len(A)

    kandidat_aman = -1
    nilai_aman = tol

    kandidat_biasa = -1
    nilai_biasa = tol

    for k in range(n):
        if k == i:
            continue

        nilai = abs(A[k][i])
        if nilai <= tol:
            continue

        if abs(A[i][k]) > tol:
            if nilai > nilai_aman:
                nilai_aman = nilai
                kandidat_aman = k
        else:
            if nilai > nilai_biasa:
                nilai_biasa = nilai
                kandidat_biasa = k

    if kandidat_aman != -1:
        return kandidat_aman

    return kandidat_biasa


def pivot_otomatis(A, b, tol=1e-9):
    n = _validasi_matriks_persegi(A)
    _validasi_vektor_b(b, n)

    A_baru = _salin_matriks(A)
    b_baru = _salin_vektor(b)

    urutan = list(range(n))
    riwayat = [tuple(urutan)]
    jumlah_swap = 0

    while True:
        baris_nol = deteksi_diagonal_nol(A_baru, tol)

        if len(baris_nol) == 0:
            break

        i = baris_nol[0]
        k = _pilih_kandidat_pivot(A_baru, i, tol)

        if k == -1:
            is_dominan = cek_dominan_diagonal(A_baru)
            return A_baru, b_baru, STATUS_GAGAL_SINGULAR, is_dominan

        A_baru, b_baru = tukar_baris(A_baru, b_baru, i, k)

        sementara = urutan[i]
        urutan[i] = urutan[k]
        urutan[k] = sementara

        jumlah_swap = jumlah_swap + 1

        keadaan = tuple(urutan)
        if keadaan in riwayat:
            is_dominan = cek_dominan_diagonal(A_baru)
            return A_baru, b_baru, STATUS_GAGAL_SINGULAR, is_dominan

        riwayat.append(keadaan)

    if jumlah_swap > 0:
        status = STATUS_PIVOT_BERHASIL
    else:
        status = STATUS_TANPA_PIVOT

    is_dominan = cek_dominan_diagonal(A_baru)
    return A_baru, b_baru, status, is_dominan

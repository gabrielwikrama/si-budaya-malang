"""Pengujian integrasi antar-modul ReservasiService dan KuotaRepository."""
import sqlite3
import pytest
from src.kuota_repo import KuotaRepository
from src.reservasi_service import ReservasiService


def test_integrasi_pemesanan_sukses_mengurangi_database():
    conn = sqlite3.connect(":memory:")
    repo = KuotaRepository(conn)
    repo.inisialisasi_tabel()
    repo.tambah_event("EVT-TOPENG-01", kuota_awal=20)

    service = ReservasiService(repository=repo)
    hasil = service.buat_reservasi("EVT-TOPENG-01", 4)

    assert hasil["status"] == "TERKONFIRMASI"
    assert hasil["sisa_kuota"] == 16
    assert repo.cek_sisa_kuota("EVT-TOPENG-01") == 16


def test_integrasi_gagal_jika_kuota_tidak_mencukupi():
    conn = sqlite3.connect(":memory:")
    repo = KuotaRepository(conn)
    repo.inisialisasi_tabel()
    repo.tambah_event("EVT-TARI-02", kuota_awal=2)

    service = ReservasiService(repository=repo)
    with pytest.raises(ValueError, match="kuota habis"):
        service.buat_reservasi("EVT-TARI-02", 5)

    # Pastikan saldo database tetap aman (tidak berubah)
    assert repo.cek_sisa_kuota("EVT-TARI-02") == 2


def test_integrasi_validasi_input_dan_event_asing():
    conn = sqlite3.connect(":memory:")
    repo = KuotaRepository(conn)
    repo.inisialisasi_tabel()

    service = ReservasiService(repository=repo)
    with pytest.raises(ValueError):
        service.buat_reservasi("", 1)
    with pytest.raises(ValueError):
        service.buat_reservasi("EVT-TARI-02", 0)
    with pytest.raises(ValueError):
        service.buat_reservasi("EVT-TARI-02", True)
    with pytest.raises(ValueError):
        service.buat_reservasi("EVT-TIDAK-ADA", 1)

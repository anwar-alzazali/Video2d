# Fixture Audio Sintetis

Tidak ada rekaman pihak ketiga atau berkas audio runtime yang disimpan di folder ini. Tes `tests/test_audio.py` membangkitkan sinyal sinus 440 Hz PCM mono sementara saat tes berjalan, pada sample rate 44.100 Hz dan 48.000 Hz, untuk menguji dekode, resampling, gain, offset, overlap, trimming, dan padding.

Data waveform sintetis yang dihasilkan oleh helper tes didedikasikan ke domain publik di bawah CC0 1.0 Universal. Parameter pembangkitan berada langsung pada helper `_wav`; tidak ada aset audio produksi yang disertakan.

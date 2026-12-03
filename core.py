import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

SYSTEM_PROMPT = """
Anda adalah asisten ekstraksi informasi profesional untuk catatan harian (logbook) mahasiswa magang atau pekerja paruh waktu.
Tugas Anda adalah mengekstrak teks catatan harian bebas menjadi format JSON murni yang terstruktur.

Skema JSON wajib (gunakan persis nama kunci berikut):
{
  "aktivitas_utama": "ringkasan aktivitas rutin/pekerjaan yang dilakukan",
  "hambatan_ditemui": "kendala atau masalah kerja yang dialami",
  "rencana_berikutnya": "rencana tugas atau tindak lanjut selanjutnya",
  "perlu_bantuan_pembimbing": true atau false
}

Aturan & Guardrails Ketat:
1. Keluarkan HANYA objek JSON valid tanpa markdown (tanpa ```json), tanpa teks pembuka, maupun penutup.
2. Jika hambatan atau rencana tidak disebutkan secara eksplisit maupun implisit dalam teks, WAJIB isi dengan string "Tidak Diketahui". Dilarang keras mengarang data!
3. Setel "perlu_bantuan_pembimbing" menjadi true HANYA jika terdapat hambatan serius, kebuntuan teknis, atau permintaan arahan; selain itu false.
4. Abaikan atau samarkan detail sensitif seperti kredensial/password/data rahasia klien jika tidak sengaja tertulis di catatan.
"""

def ekstrak_catatan_magang(catatan_harian: str) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY tidak ditemukan. Pastikan berkas .env sudah dikonfigurasi.")

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=30000)
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"Catatan harian:\n{catatan_harian}",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            temperature=0.1,
        )
    )

    hasil_dict = json.loads(response.text)

    kunci_wajib = [
        "aktivitas_utama",
        "hambatan_ditemui",
        "rencana_berikutnya",
        "perlu_bantuan_pembimbing"
    ]
    for kunci in kunci_wajib:
        if kunci not in hasil_dict:
            hasil_dict[kunci] = "Tidak Diketahui" if kunci != "perlu_bantuan_pembimbing" else False

    return hasil_dict


if __name__ == "__main__":
    print("=== Pengujian CLI: Ekstraksi Catatan Harian Magang (Kelompok 5) ===")
    print("Ketik catatan harian Anda lalu tekan Enter (ketik 'keluar' untuk berhenti).\n")

    while True:
        masukan = input("Input Catatan > ").strip()
        if masukan.lower() in ["keluar", "exit", "quit"]:
            break
        if not masukan:
            print("Peringatan: Masukan kosong.\n")
            continue

        try:
            hasil = ekstrak_catatan_magang(masukan)
            print("\nKeluaran JSON Valid:")
            print(json.dumps(hasil, indent=2, ensure_ascii=False))
            print("-" * 50 + "\n")
        except Exception as e:
            print(f"\n[Error Sistem]: {e}\n")
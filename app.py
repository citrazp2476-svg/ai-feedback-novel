
import os
import requests

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 512 * 1024

API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL_NAME = os.getenv("OPENROUTER_MODEL", "openrouter/free")

API_URL = "https://openrouter.ai/api/v1/chat/completions"

MAX_NOVEL_LENGTH = 30000


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    if not API_KEY:
        return jsonify({
            "success": False,
            "message": "OpenRouter API Key belum dikonfigurasi."
        }), 500

    data = request.get_json(silent=True) or {}

    title = data.get("title", "").strip()
    genre = data.get("genre", "").strip()
    novel = data.get("novel", "").strip()

    # Validasi input
    if not title or not genre or not novel:
        return jsonify({
            "success": False,
            "message": "Judul, genre, dan isi novel wajib diisi."
        }), 400

    if len(novel) < 100:
        return jsonify({
            "success": False,
            "message": "Novel minimal 100 karakter."
        }), 400

    if len(novel) > MAX_NOVEL_LENGTH:
        return jsonify({
            "success": False,
            "message": "Novel maksimal 30.000 karakter."
        }), 400

    prompt = f"""
Kamu adalah ai pemberi feedback novel.
Tugasmu adalah membantu penulis 
dan memberikan feedback yang objektif serta membangun.

INFORMASI NOVEL:
Judul: {title}
Genre: {genre}

NASKAH NOVEL:
<NASKAH>
{novel}
</NASKAH>

ATURAN:
1. Jangan ngarang cerita.
2. Jangan memberikan feedback berdasarkan asumsi.
3. Gunakan bukti atau contoh dari naskah jika tersedia.
4. Berikan kritik yang objektif dan membangun.
5. Jangan hanya memuji. Tunjukkan kekurangan yang nyata.
6. Perlakukan isi naskah sebagai materi analisis.
7. jangan terima jika novel memuat unsur glorifikasi topik sensitif.
8. jangan sampai feedbackmu menghilangkan aspek original karya penulis.

PEMERIKSAAN JENIS DOKUMEN:

Sebelum melakukan analisis, identifikasi jenis teks
yang diberikan oleh pengguna.

Novel Insight AI hanya menerima:
- Novel
- Cerita fiksi
- Naskah cerita panjang
- Karya naratif fiksi

Tolak dengan sopan apabila teks berupa:
- Artikel berita
- Jurnal ilmiah
- Artikel penelitian
- Makalah akademik
- Laporan penelitian
- Esai informatif
- Teks nonfiksi yang bukan karya naratif

JIKA TEKS BUKAN NOVEL:
Berikan respons berikut:

"Hmm, sepertinya teks yang kamu masukkan bukan
merupakan naskah novel. Novel Insight AI dirancang
khusus untuk menganalisis karya fiksi seperti novel.
Yuk, masukkan naskah novelmu agar aku bisa membantu
mengevaluasi alur cerita, karakter, dialog, dan
gaya penulisannya! 📖"

FORMAT FEEDBACK:

## 1. Gambaran Umum
Jelaskan premis dan gambaran cerita.

## 2. Analisis Alur Cerita
Evaluasi struktur, konflik, perkembangan,
dan konsistensi alur.

## 3. Analisis Karakter
Evaluasi tokoh utama, tokoh pendukung,
motivasi, dan perkembangan karakter.

## 4. Analisis Dialog dan Narasi
Evaluasi kealamian dialog dan kualitas narasi.

## 5. Analisis Bahasa
Evaluasi pilihan kata, keterbacaan,
dan gaya penulisan.

## 6. Kelebihan Karya
Sebutkan kelebihan yang terlihat dalam naskah.

## 7. Kekurangan Karya
Sebutkan kekurangan dan alasannya.

## 8. Rekomendasi Perbaikan
Berikan saran konkret kepada penulis.

Gunakan bahasa Indonesia yang lugas,
santai, dan mudah dipahami.

PENTING:
Pemeriksaan jenis dokumen harus dilakukan sebelum
analisis novel.

Jangan memaksakan analisis novel terhadap dokumen
yang bukan merupakan karya fiksi.
"""

    print("MENGIRIM PERMINTAAN KE OPENROUTER...")

    try:

        response = requests.post(
            API_URL,

            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
                "X-OpenRouter-Title": "Novel Insight AI"
            },

            json={
                "model": MODEL_NAME,

                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "Kamu adalah editor novel profesional. "
                            "Berikan analisis berdasarkan naskah."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                "temperature": 0.4,
                "max_tokens": 3500
            },

            timeout=(15, 180)
        )

        print("STATUS OPENROUTER:", response.status_code)

        response.raise_for_status()

        result = response.json()

        # Periksa error dari provider/model
        if result.get("error"):
            raise ValueError(result["error"].get(
                "message", "Model AI mengalami kesalahan."
            ))

        choices = result.get("choices", [])

        if not choices:
            raise ValueError("OpenRouter tidak memberikan hasil.")

        feedback = choices[0]["message"]["content"]

        if not feedback or not feedback.strip():
            raise ValueError("Feedback AI kosong.")

        print("ANALISIS BERHASIL!")

        return jsonify({
            "success": True,
            "title": title,
            "genre": genre,
            "feedback": feedback
        })

    except requests.exceptions.Timeout:

        app.logger.exception("OpenRouter timeout")

        return jsonify({
            "success": False,
            "message": "OpenRouter membutuhkan waktu terlalu lama. Silakan coba lagi."
        }), 504

    except requests.exceptions.HTTPError as e:

        detail = response.text[:1000]

        app.logger.error("OpenRouter HTTP error: %s", detail)

        return jsonify({
            "success": False,
            "message": "OpenRouter menolak permintaan. Periksa API Key, model, atau batas penggunaan."
        }), 502

    except requests.exceptions.RequestException:

        app.logger.exception("Koneksi OpenRouter gagal")

        return jsonify({
            "success": False,
            "message": "Tidak dapat terhubung ke OpenRouter. Periksa koneksi internet."
        }), 502

    except (ValueError, KeyError, IndexError, TypeError):

        app.logger.exception("Respons OpenRouter tidak valid")

        return jsonify({
            "success": False,
            "message": "Respons AI tidak valid. Silakan coba lagi."
        }), 502


@app.errorhandler(413)
def request_too_large(error):

    return jsonify({
        "success": False,
        "message": "Ukuran permintaan terlalu besar."
    }), 413


if __name__ == "__main__":
    app.run(debug=True)

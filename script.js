
const novelForm = document.getElementById("novelForm");

const novelInput = document.getElementById("novel");
const charCount = document.getElementById("charCount");

const inputSection = document.getElementById("inputSection");
const loadingSection = document.getElementById("loadingSection");
const resultSection = document.getElementById("resultSection");

const analyzeBtn = document.getElementById("analyzeBtn");
const errorMessage = document.getElementById("errorMessage");

const feedbackContent = document.getElementById("feedbackContent");


// Menghitung jumlah karakter

novelForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const title = document.getElementById("title").value.trim();
    const genre = document.getElementById("genre").value;
    const novel = novelInput.value.trim();

    errorMessage.classList.add("hidden");

    if (!novel) {
    aiSpeak(
        "Hai, penulis! Sepertinya kamu belum memasukkan naskah novelmu. Yuk, masukkan ceritamu terlebih dahulu. Aku siap membacanya dan memberikan masukan terbaik untukmu! 📖"
    );
    return;
    }

    if (!title) {
        aiSpeak(
            "Wah, aku belum tahu judul ceritamu. Boleh isi judul novelmu terlebih dahulu? ✨"
        );
        return;
    }

    if (!genre) {
        aiSpeak(
            "Sebelum mulai membaca, pilih genre novelmu terlebih dahulu, ya! Agar aku bisa memberikan analisis yang lebih sesuai. 😊"
        );
        return;
    }

    if (novel.length < 100) {
        aiSpeak(
            "Sepertinya naskahmu masih terlalu pendek. Tambahkan sedikit lagi ceritanya agar aku bisa memberikan analisis yang lebih baik! 📚"
        );
        return;
    }

    if (novel.length > 30000) {
        aiSpeak(
            "Wah, naskahmu cukup panjang! Untuk sementara, batasi naskah maksimal 30.000 karakter, ya."
        );
        return;
    }

    inputSection.classList.add("hidden");
    resultSection.classList.add("hidden");
    loadingSection.classList.remove("hidden");

    analyzeBtn.disabled = true;

    const controller = new AbortController();

    const timeout = setTimeout(() => {
        controller.abort();
    }, 90000);

    try {

        const response = await fetch("/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                title,
                genre,
                novel
            }),
            signal: controller.signal
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Analisis gagal.");
        }

        document.getElementById("resultTitle").textContent = data.title;
        document.getElementById("resultGenre").textContent = data.genre;

        feedbackContent.textContent = data.feedback;

        loadingSection.classList.add("hidden");
        resultSection.classList.remove("hidden");

        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });

    } catch (error) {

        loadingSection.classList.add("hidden");
        inputSection.classList.remove("hidden");

        if (error.name === "AbortError") {
            showError("Waktu analisis habis. Coba gunakan naskah yang lebih pendek.");
        } else {
            showError(error.message || "Terjadi kesalahan saat analisis.");
        }

    } finally {

        clearTimeout(timeout);
        analyzeBtn.disabled = false;

    }

});



// Menampilkan pesan error
function showError(message) {

    errorMessage.textContent = message;
    errorMessage.classList.remove("hidden");

    errorMessage.scrollIntoView({
        behavior: "smooth",
        block: "center"
    });

}


// Menyalin feedback
document.getElementById("copyBtn").addEventListener("click", async function () {

    try {
        await navigator.clipboard.writeText(
            feedbackContent.textContent
        );

        this.textContent = "Berhasil disalin!";

        setTimeout(() => {
            this.textContent = "Salin Feedback";
        }, 2000);

    } catch (error) {
        showError("Gagal menyalin feedback.");
    }

});


// Analisis novel baru
document.getElementById("newAnalysisBtn").addEventListener("click", function () {

    novelForm.reset();

    charCount.textContent = "0 karakter";

    resultSection.classList.add("hidden");
    errorMessage.classList.add("hidden");
    inputSection.classList.remove("hidden");

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });

});


// function aiSpeak(message) {
//     const aiMessage = document.getElementById("aiMessage");
//     const aiMessageText = document.getElementById("aiMessageText");

//     aiMessageText.textContent = message;
//     aiMessage.classList.remove("hidden");

//     aiMessage.scrollIntoView({
//         behavior: "smooth",
//         block: "nearest"
//     });
// }

function aiSpeak(message) {
    const aiMessage = document.getElementById("aiMessage");
    const aiMessageText = document.getElementById("aiMessageText");

    aiMessageText.textContent = message;

    aiMessage.classList.remove("hidden");

    aiMessage.scrollIntoView({
        behavior: "smooth",
        block: "nearest"
    });
}


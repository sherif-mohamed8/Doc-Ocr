const fileInput = document.getElementById("fileInput");
const uploadBtn = document.getElementById("uploadBtn");

const loading = document.getElementById("loading");

const result = document.getElementById("result");

const downloads = document.getElementById("downloads");
const pdfLink = document.getElementById("pdfLink");
const txtLink = document.getElementById("txtLink");

uploadBtn.addEventListener("click", async () => {

    if (fileInput.files.length === 0) {
        alert("Please choose a file.");
        return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    loading.classList.remove("hidden");
    downloads.classList.add("hidden");
    result.value = "";

    try {

        const response = await fetch("/ocr", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        loading.classList.add("hidden");

        if (!response.ok) {
            alert(data.detail || "OCR Failed");
            return;
        }

        result.value = data.text;

        pdfLink.href = data.downloads.pdf;
        txtLink.href = data.downloads.txt;

        downloads.classList.remove("hidden");

    } catch (error) {

        loading.classList.add("hidden");

        alert("Server Error");

        console.error(error);

    }

});
from pdf_service import pdf_to_images

images = pdf_to_images(
    "uploads/Sherif_Mohamed_CV.pdf",
    "uploads/pages"
)

print(images)
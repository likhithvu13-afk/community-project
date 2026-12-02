import fitz

doc = fitz.open(r"C:\Users\deepi\OneDrive\Documents\sy.pdf")
print("pages", doc.page_count)
for i, page in enumerate(doc):
    print(f"\n--- PAGE {i + 1} ---")
    print(page.get_text())
    pix = page.get_pixmap(dpi=110)
    pix.save(fr"C:\Users\deepi\OneDrive\Desktop\community project\presentation_assets\sy_page_{i + 1}.png")

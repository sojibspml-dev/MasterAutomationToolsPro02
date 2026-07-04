import fitz
import os

# ===========================
# SETTINGS
# ===========================
INPUT_FOLDER = r"C:\Users\jamile.sioson\Desktop\input"
OUTPUT_FOLDER = r"C:\Users\jamile.sioson\Desktop\output"

# পুরনো এবং নতুন Date
REPLACE = {
    "02-Jul-2026": "04-Jul-2026",
    "04-Jul-2026": "05-Jul-2026",
}

FONT_SIZE = 11
FONT_NAME = "helv"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

for file in os.listdir(INPUT_FOLDER):

    if not file.lower().endswith(".pdf"):
        continue

    pdf_path = os.path.join(INPUT_FOLDER, file)

    doc = fitz.open(pdf_path)

    for page in doc:

        for old_date, new_date in REPLACE.items():

            rects = page.search_for(old_date)

            for rect in rects:

                # শুধু পুরনো Date-এর জায়গা সাদা করা
                page.draw_rect(
                    rect,
                    color=(1, 1, 1),
                    fill=(1, 1, 1),
                    overlay=True,
                )

                # একই জায়গায় নতুন Date লেখা
                page.insert_text(
                    (rect.x0, rect.y1 - 2),
                    new_date,
                    fontsize=FONT_SIZE,
                    fontname=FONT_NAME,
                    color=(0, 0, 0),
                    overlay=True,
                )

    output = os.path.join(OUTPUT_FOLDER, file)

    doc.save(output, garbage=4, deflate=True)
    doc.close()

    print(f"✔ Done : {file}")

print("\nসব PDF সম্পন্ন হয়েছে।")
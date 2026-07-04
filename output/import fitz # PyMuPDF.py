import fitz
import re
import os

# ==========================
# FOLDERS
# ==========================
input_folder = r"C:\Users\jamile.sioson\Desktop\input"
output_folder = r"C:\Users\jamile.sioson\Desktop\output"

os.makedirs(output_folder, exist_ok=True)

# ==========================
# NEW DATES
# ==========================
NEW_SUBMISSION_DATE = "04-Jul-2026"
NEW_INSPECTION_DATE = "05-Jul-2026"

DATE_PATTERN = r"\d{2}-[A-Za-z]{3}-\d{4}"

# ==========================
# PROCESS ALL PDF FILES
# ==========================
for filename in os.listdir(input_folder):

    if not filename.lower().endswith(".pdf"):
        continue

    pdf_path = os.path.join(input_folder, filename)
    output_path = os.path.join(output_folder, filename)

    print(f"Processing: {filename}")

    doc = fitz.open(pdf_path)

    for page in doc:

        blocks = page.get_text("dict")["blocks"]

        for block in blocks:

            if "lines" not in block:
                continue

            for line in block["lines"]:

                text = ""

                for span in line["spans"]:
                    text += span["text"]

                # --------------------------
                # Submission Date
                # --------------------------
                if "Submission Date:" in text:

                    m = re.search(DATE_PATTERN, text)

                    if m:

                        old_date = m.group()

                        for rect in page.search_for(old_date):

                            page.draw_rect(
                                rect,
                                fill=(1,1,1),
                                color=(1,1,1)
                            )

                            page.insert_text(
                                (rect.x0, rect.y1-2),
                                NEW_SUBMISSION_DATE,
                                fontsize=10,
                                fontname="helv"
                            )

                            break

                # --------------------------
                # Inspection Date
                # --------------------------
                if "Inspection Date:" in text:

                    m = re.search(DATE_PATTERN, text)

                    if m:

                        old_date = m.group()

                        for rect in page.search_for(old_date):

                            page.draw_rect(
                                rect,
                                fill=(1,1,1),
                                color=(1,1,1)
                            )

                            page.insert_text(
                                (rect.x0, rect.y1-2),
                                NEW_INSPECTION_DATE,
                                fontsize=10,
                                fontname="helv"
                            )

                            break

    doc.save(output_path)
    doc.close()

    print(f"✔ Saved: {output_path}")

print("\n===== ALL PDF COMPLETED =====")
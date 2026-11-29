from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import fitz

OUTPUT_DIR = Path(__file__).parent
OUTPUT_DIR.mkdir(exist_ok=True)

# -----------------------------
# 1. Create sample invoice PDF
# -----------------------------

invoice_text = """
KAVERI DISTRIBUTORS
Amsterdam, Netherlands

INVOICE

Invoice Number: INV-2026-001
Invoice Date: 15 January 2026
Due Date: 14 February 2026

Supplier: Kaveri Distributors
Purchase Order: PO-2026-101
Currency: EUR

--------------------------------------------------
Description       Quantity    Unit Price    Total
--------------------------------------------------
Product A             100       12.00    1200.00
Product B              50       20.00    1000.00
--------------------------------------------------

Subtotal:                              2200.00
Tax:                                      0.00
Grand Total:                           2200.00

Thank you for your business.
"""

pdf_path = OUTPUT_DIR / "sample_invoice.pdf"

doc = fitz.open()
page = doc.new_page()

page.insert_textbox(
    fitz.Rect(50, 50, 550, 750),
    invoice_text,
    fontsize=11,
    fontname="helv",
    lineheight=1.5,
)

doc.save(pdf_path)
doc.close()


# --------------------------------
# 2. Create sample purchase order
# --------------------------------

workbook = Workbook()
sheet = workbook.active
sheet.title = "Purchase Order"

sheet.append(["PURCHASE ORDER"])
sheet.append(["PO Number", "PO-2026-101"])
sheet.append(["Supplier", "Kaveri Distributors"])
sheet.append(["Order Date", "10 January 2026"])
sheet.append(["Currency", "EUR"])
sheet.append([])
sheet.append([
    "Description",
    "Quantity",
    "Unit Price",
    "Line Total"
])

sheet.append(["Product A", 100, 12.00, 1200.00])
sheet.append(["Product B", 50, 20.00, 1000.00])

sheet.append([])
sheet.append(["Total", None, None, 2200.00])

# Basic formatting
for cell in sheet[1]:
    cell.font = Font(bold=True, size=16)

for cell in sheet[7]:
    cell.font = Font(bold=True)
    cell.fill = PatternFill(
        start_color="D9EAF7",
        end_color="D9EAF7",
        fill_type="solid",
    )

for column in sheet.columns:
    max_length = max(
        len(str(cell.value or ""))
        for cell in column
    )
    sheet.column_dimensions[column[0].column_letter].width = (
        max_length + 4
    )

xlsx_path = OUTPUT_DIR / "sample_purchase_order.xlsx"
workbook.save(xlsx_path)

print("Sample documents created successfully:")
print(pdf_path)
print(xlsx_path)

# --------------------------------
# 3. Create second sample invoice
# --------------------------------

invoice_text_2 = """
NORTHSTAR INDUSTRIAL SUPPLIES B.V.
Amsterdam, Netherlands

INVOICE

Invoice Number: NS-2026-0042
Invoice Date: 18 November 2026
Due Date: 18 December 2026

Supplier: Northstar Industrial Supplies B.V.
Purchase Order: PO-2026-204
Currency: EUR

--------------------------------------------------
Description                    Quantity Unit Price Total
--------------------------------------------------
Industrial safety gloves           40     12.50   500.00
Protective safety helmets           20     18.00   360.00
High-visibility jackets             15     32.00   480.00
--------------------------------------------------

Subtotal:                              1340.00
Tax (21%):                              281.40
Grand Total:                           1621.40

Payment Terms: 30 days

This is a fictional sample invoice for software testing.
"""

pdf_path_2 = OUTPUT_DIR / "sample_invoice_002.pdf"

doc = fitz.open()
page = doc.new_page()

page.insert_textbox(
    fitz.Rect(50, 50, 550, 750),
    invoice_text_2,
    fontsize=11,
    fontname="helv",
    lineheight=1.5,
)

doc.save(pdf_path_2)
doc.close()


# --------------------------------
# 4. Create second sample purchase order
# --------------------------------

workbook_2 = Workbook()
sheet_2 = workbook_2.active
sheet_2.title = "Purchase Order"

sheet_2.append(["PURCHASE ORDER"])
sheet_2.append(["PO Number", "PO-2026-204"])
sheet_2.append(["Supplier", "Northstar Industrial Supplies B.V."])
sheet_2.append(["Order Date", "15 November 2026"])
sheet_2.append(["Currency", "EUR"])
sheet_2.append([])
sheet_2.append([
    "Description",
    "Quantity",
    "Unit Price",
    "Line Total"
])

sheet_2.append(["Industrial safety gloves", 40, 12.50, 500.00])
sheet_2.append(["Protective safety helmets", 20, 18.00, 360.00])
sheet_2.append(["High-visibility jackets", 15, 32.00, 480.00])

sheet_2.append([])
sheet_2.append(["Total", None, None, 1340.00])

# Basic formatting
for cell in sheet_2[1]:
    cell.font = Font(bold=True, size=16)

for cell in sheet_2[7]:
    cell.font = Font(bold=True)
    cell.fill = PatternFill(
        start_color="D9EAF7",
        end_color="D9EAF7",
        fill_type="solid",
    )

for column in sheet_2.columns:
    max_length = max(
        len(str(cell.value or ""))
        for cell in column
    )
    sheet_2.column_dimensions[column[0].column_letter].width = (
        max_length + 4
    )

xlsx_path_2 = OUTPUT_DIR / "sample_purchase_order_002.xlsx"
workbook_2.save(xlsx_path_2)

print(pdf_path_2)
print(xlsx_path_2)

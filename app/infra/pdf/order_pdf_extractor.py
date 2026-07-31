import pdfplumber
import re

from fastapi import UploadFile


class OrderPdfExtractor:

    HEADER_KEYWORDS = [
        "Plant",
        "Production Version",
        "Order",
        "Order Quantity",
        "Order Type",
        "Production Order",
        "Net laydown Quantity",
        "Item No",
        "Material Group",
        "Description Quantity",
        "Printed On",
        "Production Order",
        "MRP Controller",
        "Production Scheduler",
        "Batch Number",
        "Page",
        "Start date",
        "Time"
    ]

    @staticmethod
    def extract(file):
        materials = []
        buffer = ""
        capture = False

        with pdfplumber.open(file.file) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if not text:
                    continue

                lines = text.split("\n")

                for line in lines:
                    clean_line = line.strip()

                    # skip empty lines
                    if not clean_line:
                        continue

                    # ignore repeated headers
                    if any(key in clean_line for key in OrderPdfExtractor.HEADER_KEYWORDS):
                        continue

                    # start capture after materials section
                    if "Component Materials" in clean_line:
                        capture = True
                        continue

                    if not capture:
                        continue

                    # stop at document section
                    if "Document Links" in clean_line:
                        capture = False
                        break

                    # detect new material (item number)
                    if re.match(r"^\d{4}\s", clean_line):

                        if buffer:
                            parsed = OrderPdfExtractor._parse_material(buffer)
                            if parsed:
                                materials.append(parsed)

                        buffer = clean_line
                    else:
                        buffer += " " + clean_line

                # process last buffered material on page
                if buffer:
                    parsed = OrderPdfExtractor._parse_material(buffer)
                    if parsed:
                        materials.append(parsed)
                    buffer = ""

        return materials

    @staticmethod
    def _parse_material(text):

        if " KG " not in text:
            return None

        try:
            before_kg, after_kg = text.split(" KG ", 1)

            quantity_match = re.search(r"([\d,.]+)\s*$", before_kg)
            if not quantity_match:
                return None

            quantity = float(quantity_match.group(1).replace(",", ""))

            before_kg = before_kg[:quantity_match.start()].strip()
            parts = before_kg.split()

            # precisa ter item + material + descrição
            if len(parts) < 4:
                return None

            item_number = parts[0]
            material_code = parts[1]

            # item SAP → sempre 4 dígitos
            if not re.fullmatch(r"\d{4}", item_number):
                return None

            # material SAP → números + letra opcional
            if not re.fullmatch(r"\d{6,}[A-Z]?", material_code):
                return None

            description = " ".join(parts[2:])

            storage_location = after_kg.split()[0]

            # storage location típico (P101, B101…)
            if not re.fullmatch(r"[A-Z]\d{3}", storage_location):
                return None

            return {
                "item_number": item_number,
                "material_code": material_code,
                "description": description,
                "quantity": quantity,
                "unit": "KG",
                "storage_location": storage_location
            }

        except Exception:
            return None


    @staticmethod
    def extract_name(archive):
        with pdfplumber.open(archive.file) as pdf:
            for page in pdf.pages:
                text = page.extract_text()

                if not text:
                    continue

                match = re.search(
                    r'Production\s*Order[\s\S]*?(\d+)',
                    text,
                    re.IGNORECASE
                )

                if match:
                    return match.group(1)

        return None

    @staticmethod
    async def process_tobacco_order(archive: UploadFile, item_type):
        info = {
            "order": OrderPdfExtractor.extract_name(archive),
            "type": item_type,
            "items": OrderPdfExtractor.extract(archive)

        }
        return info
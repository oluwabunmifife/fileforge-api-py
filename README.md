# FileForge API (FastAPI)

Simple API for converting and compressing files:
- PDF to DOCX
- DOCX to PDF (requires LibreOffice `soffice`)
- Image conversion: PNG/JPG/WEBP/HEIC
- Image compression with quality control
- PDF compression
- DOCX compression

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload
```

## Lambda compatibility

This project is Lambda-compatible with a caveat: DOCX to PDF needs LibreOffice, which is not present in the default Lambda runtime. To make it work on Lambda you must either:

- Use a Lambda container image that installs LibreOffice, or
- Provide LibreOffice via a Lambda Layer and set `SOFFICE_PATH` to the binary.

If LibreOffice is missing, the DOCX to PDF endpoint returns a 500 with a message telling you to install `soffice`.

Compression endpoints work natively on Lambda without additional dependencies.

Handler for AWS Lambda (Mangum):

- `app.lambda_handler.handler`

Notes:

- Lambda only allows writes to `/tmp` (this API uses `tempfile`, which targets `/tmp`).
- HEIC conversions rely on `pillow-heif`. In Lambda, ensure a compatible wheel or container is used.
- PDF compression requires `pypdf`, which is pure Python and works natively in Lambda.

## Endpoints

### Conversion

- `POST /convert/pdf-to-docx`
- `POST /convert/docx-to-pdf`
- `POST /convert/image?target_format=png|jpg|jpeg|webp|heic`

### Compression

- `POST /compress/image?target_format=png|jpg|jpeg|webp|heic&quality=1-100` (default quality=80)
- `POST /compress/pdf`
- `POST /compress/docx`

### Examples

```bash
# Convert PDF to DOCX
curl 'http://127.0.0.1:8000/convert/pdf-to-docx' \
  -F 'file=@sample.pdf' \
  -o sample.docx

# Convert DOCX to PDF
curl 'http://127.0.0.1:8000/convert/docx-to-pdf' \
  -F 'file=@output.docx' \
  -o sample.pdf

# Convert image
curl 'http://127.0.0.1:8000/convert/image?target_format=png' \
  -F 'file=@image.heic' \
  -o image.png

# Compress image (50% quality)
curl 'http://127.0.0.1:8000/compress/image?target_format=jpg&quality=50' \
  -F 'file=@image.png' \
  -o image_compressed.jpg

# Compress PDF
curl 'http://127.0.0.1:8000/compress/pdf' \
  -F 'file=@sample.pdf' \
  -o document_compressed.pdf

# Compress DOCX
curl 'http://127.0.0.1:8000/compress/docx' \
  -F 'file=@document.docx' \
  -o document_compressed.docx
```

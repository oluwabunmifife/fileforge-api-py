# FileForge API (FastAPI)

Simple API for converting files:
- PDF to DOCX
- DOCX to PDF (requires LibreOffice `soffice`)
- Images between PNG/JPG/WEBP/HEIC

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

Handler for AWS Lambda (Mangum):

- `app.lambda_handler.handler`

Notes:

- Lambda only allows writes to `/tmp` (this API uses `tempfile`, which targets `/tmp`).
- HEIC conversions rely on `pillow-heif`. In Lambda, ensure a compatible wheel or container is used.

## Endpoints

- `POST /convert/pdf-to-docx`
- `POST /convert/docx-to-pdf`
- `POST /convert/image?target_format=png|jpg|jpeg|webp|heic`

### Example

```bash
curl -F "file=@sample.pdf" http://127.0.0.1:8000/convert/pdf-to-docx -o sample.docx
curl -F "file=@sample.docx" http://127.0.0.1:8000/convert/docx-to-pdf -o sample.pdf
curl -F "file=@image.heic" "http://127.0.0.1:8000/convert/image?target_format=png" -o image.png
```

# PDF Processing with LlamaParse

This project uses LlamaParse to extract text, images, and tables from PDF files.

## Setup

### Quick Setup (Recommended)
```bash
./setup.sh
```

### Manual Setup
1. **Create virtual environment with Python 3.12:**
   ```bash
   python3.12 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your API key:**
   - Get your key from https://cloud.llamaindex.ai/
   - Copy `.env.example` to `.env`
   - Add your API key to `.env`:
     ```
     LLAMA_CLOUD_API_KEY=llx-your-api-key-here
     ```

### Requirements
- **Python 3.8-3.12** (Python 3.14+ is not compatible)
- LlamaParse API key
- Internet connection

2. **Set up your API key:**
   - Get your API key from: https://cloud.llamaindex.ai/
   - Copy `.env.example` to `.env`
   - Add your API key to `.env`:
     ```
     LLAMA_CLOUD_API_KEY=llx-your-api-key-here
     ```

## Usage

### 1. Test API Connectivity
```bash
python test_api.py
```
This validates your API key and shows the response structure.

### 2. Process PDFs
#### Quick Start (Process all PDFs in pdfs/ directory)
```bash
source venv/bin/activate
python test_pdfs.py
```

#### Process a single PDF
```bash
python parse_pdf.py path/to/your/file.pdf
```

#### Process all PDFs in a directory
```bash
python parse_pdf.py /path/to/pdf/directory
```

#### Use specific preset
```bash
# High quality extraction
python parse_pdf.py your.pdf --preset high_quality

# Invoice optimization
python parse_pdf.py your.pdf --preset invoice

# Fast extraction
python parse_pdf.py your.pdf --preset fast
```

#### Specify output directory
```bash
python parse_pdf.py your.pdf --output ./my_output
```

#### Use API key directly
```bash
python parse_pdf.py your.pdf --api-key llx-your-api-key
```

## Output Structure

After processing, the output directory will contain:

```
output/
├── filename_parsed.json          # Full parsed data (JSON)
├── filename_parsed.md            # Markdown text
├── filename_images/              # Extracted images
│   ├── page_1_image_1.png
│   └── page_2_image_1.png
└── filename_tables/               # Extracted tables (CSV)
    ├── page_1_table_1.csv
    └── page_2_table_1.csv
```

## Presets

- **default**: Balanced parsing with good accuracy
- **fast**: Fast text extraction (lower accuracy for complex layouts)
- **high_quality**: Maximum fidelity with images, tables, and visual structure
- **invoice**: Optimized for invoices and financial documents

## Privacy

LlamaParse:
- Does NOT use your data for model training
- Caches files for 48 hours (to avoid double-charging), then permanently deletes
- Set `do_not_cache=True` in `llamaparse_extractor.py` for sensitive documents

## Troubleshooting

### Common Issues

1. **Python Version Error**
   ```
   RuntimeError: no validator found for <class 'pydantic.v1.fields.UndefinedType'>
   ```
   **Solution**: Use Python 3.12, not 3.14+
   ```bash
   python3.12 -m venv venv
   ```

2. **API Key Not Found**
   ```
   ValueError: LlamaParse API key is required
   ```
   **Solution**: Add your API key to `.env` file

3. **No PDF Files Found**
   ```
   No PDF files found!
   ```
   **Solution**: Add PDF files to the `pdfs/` directory

4. **Import Errors**
   ```
   ImportError: No module named 'llama_cloud_services'
   ```
   **Solution**: Activate virtual environment and install dependencies
   ```bash
   source venv/bin/activate
   pip install -r requirements.txt
   ```

### Debug Mode
Enable debug logging to see detailed information:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Test API Response
Run `python test_api.py` to inspect the actual API response structure and verify connectivity.

## API Key Management

You can provide the API key in three ways:
1. Set `LLAMA_CLOUD_API_KEY` environment variable
2. Add to `.env` file
3. Pass via `--api-key` command-line argument

## Requirements

- Python 3.8+
- LlamaParse API key
- Internet connection (LlamaParse is a cloud service)

## Example Output

The extracted markdown file will contain:
- All text content
- Preserved formatting (headings, lists, tables)
- Image references
- Table representations

The JSON file will include:
- Complete document structure
- Page-by-page breakdown
- Image metadata
- Table data
- Parsing statistics

Images are saved as individual files in their original format.
Tables are saved as CSV files for easy import into Excel or analysis tools.

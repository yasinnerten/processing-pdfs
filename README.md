# PDF Processing with LlamaParse

AI-powered PDF extraction using LlamaParse to extract text, tables, and images from PDF files.

## Architecture

```
├── pdfs/              # PDF source files
├── test/              # Testing scripts and utilities
├── output/            # Processing results (separate folder per PDF)
├── venv/              # Python virtual environment (Python 3.12)
├── .env               # API configuration
├── requirements.txt   # Python dependencies
├── setup.sh           # Environment setup script
├── simple_extract.py  # Main extraction script (recommended)
├── test_pdfs.py       # Alternative extraction script
└── parse_pdf.py       # Advanced CLI tool
```

### Manual Setup
1. **Ensure Python 3.12:**
   - This project requires Python 3.12 (Python 3.14+ is not compatible)
   - Install Python 3.12 if needed: `brew install python@3.12`

2. **Create virtual environment:**
   ```bash
   python3.12 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install --upgrade pip
   pip install "pydantic[v1]<2.0"  # Critical: Install first
   pip install -r requirements.txt
   ```

4. **Set up your API key:**
   - Get your key from https://cloud.llamaindex.ai/
   - Copy `.env.example` to `.env`
   - Add your API key to `.env`:
     ```
     LLAMA_CLOUD_API_KEY=llx-your-api-key-here
     ```

### Requirements
- **Python 3.12 only** (Python 3.14+ is not compatible)
- LlamaParse API key (free tier available at cloud.llamaindex.ai)
- Internet connection
- Virtual environment (always use `source venv/bin/activate`)

## Usage

### Test API Connection
```bash
source venv/bin/activate
python test/test_api.py
```

### Process PDFs
```bash
# Process all PDFs in pdfs/ directory
source venv/bin/activate
python simple_extract.py

# Process specific PDF
source venv/bin/activate
python parse_pdf.py pdfs/your_file.pdf
```

### Run All Tests
```bash
source venv/bin/activate
python test/run_tests.py
python test/run_tests.py
```

### Advanced Usage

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
   **Solution**: Use Python 3.12 only - run `./setup.sh` or:
   ```bash
   python3.12 -m venv venv
   source venv/bin/activate
   pip install "pydantic[v1]<2.0"  # Install this FIRST
   pip install -r requirements.txt
   ```

2. **Setup Script Fails**
   ```
   Python 3.12 is required but not found
   ```
   **Solution**: Install Python 3.12:
   ```bash
   brew install python@3.12
   # or download from python.org
   ```

3. **API Key Not Found**
   ```
   ValueError: LlamaParse API key is required
   ```
   **Solution**: Add your API key to `.env` file (get from https://cloud.llamaindex.ai/)

4. **No PDF Files Found**
   ```
   No PDF files found!
   ```
   **Solution**: Add PDF files to the `pdfs/` directory

5. **Import Errors**
   ```
   ImportError: No module named 'llama_cloud_services'
   ```
   **Solution**: Ensure you're in the virtual environment:
   ```bash
   source venv/bin/activate
   pip install -r requirements.txt
   ```

6. **Pydantic Compatibility**
   ```
   Core Pydantic V1 functionality isn't compatible with Python 3.14
   ```
   **Solution**: Use Python 3.12 - the setup script handles this automatically

### Debug Mode
```bash
# Enable detailed logging
source venv/bin/activate
python simple_extract.py  # Logs show processing details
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

The extracted markdown file contains:
- All text content with preserved formatting
- Tables rendered as markdown tables
- Proper document structure

The JSON file includes:
- Complete document structure
- Text content
- Processing metadata
- Success/failure status

## Generated Files Structure

```
output/
├── [filename]_parsed.json    # ✅ JSON data with document structure
├── [filename]_parsed.md      # ✅ Markdown text with tables
├── [filename]_images/        # Extracted images (if any)
├── test_result.json          # API response structure (from test_api.py)
├── sample_text.txt           # Text sample (from test_api.py)
└── [filename]_info.txt       # Basic PDF metadata (from simple tests)
```

## Scripts Available

| Script | Purpose | Reliability | Features |
|--------|---------|-------------|----------|
| `simple_extract.py` | **RECOMMENDED** - Direct PDF processing | ✅ High | Text, tables, images |
| `test_pdfs.py` | Full-featured extraction | ⚠️ May have import issues | Advanced features |
| `test_api.py` | API connectivity test | ✅ High | Response validation |

## Troubleshooting

### Import Errors with `test_pdfs.py`
If you get `AttributeError: type object 'Dispatcher' has no attribute 'model_rebuild'`:
- **Solution**: Use `python simple_extract.py` instead - it avoids the problematic imports
- This is a known compatibility issue with LlamaIndex instrumentation and Pydantic versions
output/
├── 2024-050525-174228_parsed.json  # Full parsed data (JSON)
├── 2024-050525-174228_parsed.md    # Markdown text with tables
├── test_result.json                # API test response structure
├── sample_text.txt                 # Text sample from API test
└── 2024-050525-174228_info.txt     # Basic PDF info (from simple test)
```

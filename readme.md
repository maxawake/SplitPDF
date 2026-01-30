# SplitPDF

A Python utility to split large-format PDF pages into multiple A4-sized pages with overlap. Designed primarily for processing reMarkable tablet exports that exceed A4 dimensions, making them suitable for printing on standard paper.

## Features

- Automatically splits oversized PDF pages into A4 format
- Maintains aspect ratio and scales content appropriately
- 10% overlap between consecutive pages for easier assembly
- Multi-threaded processing for fast conversion
- Optimized output with compression
- Validates output page sizes

## Requirements

- Python 3.6+
- PyMuPDF (fitz)
- tqdm
- poppler-utils (for `pdfseparate` and `pdfinfo`)

## Installation

1. Install system dependencies:

```bash
# Ubuntu/Debian
sudo apt-get install poppler-utils

# macOS
brew install poppler

# Fedora/RHEL
sudo dnf install poppler-utils
```

2. Install Python dependencies:

```bash
pip install PyMuPDF tqdm
```

## Usage

### Basic Usage

```bash
python split.py input.pdf output.pdf
```

### Examples

Split a reMarkable export into A4 pages:
```bash
python split.py remarkable_export.pdf printable_output.pdf
```

Process a multi-page document:
```bash
python split.py document.pdf document_a4.pdf
```

## How It Works

1. **Page Separation**: The input PDF is split into individual pages using `pdfseparate`
2. **Vertical Slicing**: Each page is divided into overlapping vertical slices that fit A4 height
3. **Scaling**: Content is scaled to fit exactly within A4 width (595.28 x 841.89 points)
4. **High-Resolution Rendering**: Pages are rendered at 3x zoom for quality preservation
5. **Parallel Processing**: Multiple pages are processed simultaneously using CPU cores
6. **Merging & Compression**: All pages are merged and compressed into the final PDF

### Technical Details

- **A4 Dimensions**: 595.28 x 841.89 points (210 x 297 mm)
- **Overlap**: 10% between consecutive slices for easier manual assembly
- **Render Quality**: 3x zoom factor for sharp output
- **Processing**: Utilizes all available CPU cores for parallel processing

## Configuration

You can modify these constants in [split.py](split.py) to customize behavior:

- `OVERLAP_RATIO`: Overlap between slices (default: 0.10 = 10%)
- `RENDER_ZOOM`: Rendering quality multiplier (default: 3.0)
- `A4_WIDTH` / `A4_HEIGHT`: Target page dimensions

## Output

The tool provides progress information during processing:

```
Separate pages into single PDFS...
Split PDF into A4
100%|████████████████████| 5/5 [00:02<00:00,  2.45it/s]
Combining PDFs efficiently...
Merging: 100%|████████████| 15/15 [00:01<00:00, 10.23it/s]
Compressing and saving...
Page output_poster.pdf is A4 size ✅  (height: 841.8898)
Saved: output.pdf
```

## Use Cases

- Print reMarkable tablet exports on standard A4 paper
- Split large-format documents for conventional printers
- Convert oversized notes and annotations to printable format
- Process architectural plans or technical drawings

## License

See [LICENSE](LICENSE) file for details.

## Tips

- Use the 10% overlap to align and tape pages together during assembly
- Ensure printer settings use "Actual Size" or "100%" scaling to maintain correct dimensions
- Processing is memory-efficient but requires temporary storage of approximately 2-3x the input file size

## Troubleshooting

**pdfinfo: command not found**  
Install poppler-utils as described in the Installation section.

**Output pages are not exactly A4**  
The tool validates output and displays warnings if dimensions deviate by more than 1 point.

**Low quality output**  
Increase the `RENDER_ZOOM` value in split.py. Higher values produce better quality but result in larger file sizes.

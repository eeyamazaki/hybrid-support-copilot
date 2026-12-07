from pathlib import Path
import pandas as pd
import requests
from pypdf import PdfReader

try:
    import truststore

    truststore.inject_into_ssl()
except ImportError:
    pass

from src.common.config import settings

DATASET_URL = (
    "https://huggingface.co/datasets/Tobi-Bueck/customer-support-tickets/"
    "resolve/main/dataset-tickets-multi-lang-4-20k.csv"
)
MANUAL_PDF_URL = "https://www.downloads.netgear.com/files/GDC/R7000/R7000_UM.pdf"


def download_file(url: str, destination: Path, timeout: int = 120) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and destination.stat().st_size > 0:
        print(f"[SKIP] Arquivo já existe: {destination} ({destination.stat().st_size:,} bytes)")
        return destination

    print(f"[DOWNLOAD] {url} -> {destination}")
    with requests.get(url, stream=True, timeout=timeout) as response:
        response.raise_for_status()
        with open(destination, "wb") as f:
            for chunk in response.iter_content(chunk_size=65536):
                if chunk:
                    f.write(chunk)
    print(f"[OK] Salvo em {destination} ({destination.stat().st_size:,} bytes)")
    return destination


def inspect_dataset(csv_path: Path) -> None:
    df = pd.read_csv(csv_path)
    print("\n=== Resumo do Dataset ===")
    print(f"Shape: {df.shape}")
    print(f"Colunas: {list(df.columns)}")
    if "language" in df.columns:
        print("\nDistribuição de idiomas:")
        print(df["language"].value_counts(dropna=False))
    if "queue" in df.columns:
        print("\nDistribuição de filas (en):")
        print(df[df["language"] == "en"]["queue"].value_counts(dropna=False))


def inspect_manual_pdf(pdf_path: Path) -> None:
    reader = PdfReader(str(pdf_path))
    num_pages = len(reader.pages)
    sample_text = "".join((page.extract_text() or "").strip() for page in reader.pages[:5])
    print("\n=== Resumo do Manual PDF ===")
    print(f"Arquivo: {pdf_path.name} | Páginas: {num_pages} | Caracteres (5 primeiras págs): {len(sample_text)}")
    if len(sample_text) < 200:
        raise RuntimeError("Extração de texto do PDF retornou poucos caracteres.")


def main() -> None:
    raw_dir = settings.raw_data_dir
    csv_path = download_file(DATASET_URL, raw_dir / "customer_support_tickets.csv")
    pdf_path = download_file(MANUAL_PDF_URL, raw_dir / "netgear_r7000_manual.pdf")
    inspect_dataset(csv_path)
    inspect_manual_pdf(pdf_path)


if __name__ == "__main__":
    main()

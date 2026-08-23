"""Gera o relatorio final em PDF, com o nome de arquivo exigido pela entrega.

Uso:
    python gerar_pdf.py "Francisco Bruno Lopes Grangeiro"
    python gerar_pdf.py "Francisco Bruno Lopes Grangeiro" --arquivo "francisco_bruno_lopes_grangeiro"

Faz duas coisas:
  1. roda `gerar_relatorio.py` para produzir `relatorio.html` a partir dos JSONs
     exportados pelos notebooks (garante que todo numero do texto veio do codigo);
  2. imprime esse HTML em PDF via Chrome/Edge headless, salvando com o nome
     `nome_sobrenome_deep-learning-and-vision_deep-neural-networks.pdf`.

O nome COMPLETO vai para a capa. O nome do ARQUIVO segue o template da entrega, que tem
apenas dois campos: por padrao usa o primeiro e o ultimo elemento do nome. Para usar outro
slug (o nome completo, por exemplo), passe `--arquivo`.
"""
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

REL_DIR = Path(__file__).resolve().parent
SUFIXO = "deep-learning-and-vision_deep-neural-networks"

NAVEGADORES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def tokens(texto: str) -> list:
    """Quebra o nome em partes sem acento e em minusculo."""
    sem_acento = "".join(c for c in unicodedata.normalize("NFKD", texto)
                         if not unicodedata.combining(c))
    return [p.lower() for p in re.split(r"[^A-Za-z0-9]+", sem_acento) if p]


def slug(texto: str, completo: bool = False) -> str:
    """'Francisco Bruno Lopes Grangeiro' -> 'francisco_grangeiro' (ou tudo, se completo)."""
    partes = tokens(texto)
    if not partes:
        raise SystemExit("Nome vazio.")
    if completo or len(partes) <= 2:
        return "_".join(partes)
    return f"{partes[0]}_{partes[-1]}"        # template da entrega: nome_sobrenome


def achar_navegador() -> str:
    for caminho in NAVEGADORES:
        if Path(caminho).exists():
            return caminho
    raise SystemExit("Chrome ou Edge nao encontrado. Instale um dos dois ou gere o PDF "
                     "abrindo relatorio.html no navegador e usando Imprimir > Salvar como PDF.")


def main() -> None:
    args = sys.argv[1:]
    arquivo = None
    if "--arquivo" in args:
        i = args.index("--arquivo")
        arquivo = args[i + 1] if i + 1 < len(args) else None
        args = args[:i]
    if not args:
        raise SystemExit('Uso: python gerar_pdf.py "Francisco Bruno Lopes Grangeiro" '
                         '[--arquivo <slug>]')
    nome = " ".join(args)
    nome_arquivo = "_".join(tokens(arquivo)) if arquivo else slug(nome)

    print(f"[1/2] Gerando HTML — capa: {nome}")
    subprocess.run([sys.executable, str(REL_DIR / "gerar_relatorio.py"), nome],
                   cwd=REL_DIR, check=True)

    html = REL_DIR / "relatorio.html"
    pdf = REL_DIR / f"{nome_arquivo}_{SUFIXO}.pdf"
    print(f"[2/2] Imprimindo em PDF: {pdf.name}")
    subprocess.run([achar_navegador(), "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", html.as_uri()],
                   check=True, capture_output=True)

    if not pdf.exists():
        raise SystemExit("O navegador nao gerou o PDF.")
    dados = pdf.read_bytes()
    paginas = len(re.findall(rb"/Type\s*/Page[^s]", dados))
    print(f"\nPDF pronto: {pdf}")
    print(f"  {paginas} paginas | {len(dados) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()

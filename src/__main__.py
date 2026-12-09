"""Interface de linha de comando para transpilar arquivos .por."""

import argparse
from pathlib import Path
import sys

try:
    from .pipeline import CompilationError, transpile
except ImportError:
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from src.pipeline import CompilationError, transpile


def main(argv=None):
    parser = argparse.ArgumentParser(description="Transpila Portugol para Python.")
    parser.add_argument("entrada", type=Path, help="arquivo-fonte Portugol")
    parser.add_argument("-o", "--saida", type=Path, help="destino .py (padrão: ao lado da entrada)")
    args = parser.parse_args(argv)
    entrada = args.entrada
    saida = args.saida or entrada.with_suffix(".py")

    try:
        if entrada.resolve() == saida.resolve() or (
            saida.exists() and entrada.exists() and entrada.samefile(saida)
        ):
            raise OSError("entrada e saída apontam para o mesmo arquivo")
        code = transpile(entrada.read_text(encoding="utf-8-sig"))
        saida.write_text(code, encoding="utf-8")
    except CompilationError as error:
        print(error, file=sys.stderr)
        return 1
    except (OSError, UnicodeError) as error:
        print(f"Erro de arquivo: {error}", file=sys.stderr)
        return 1

    print(f"Python gerado em {saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

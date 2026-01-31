import asyncio
import sys


def _select_files():
    try:
        import tkinter as tk
        from tkinter import filedialog
    except Exception as exc:
        raise RuntimeError(
            "Tkinter is required for the file picker. "
            "Run with a file path: python app.py \"dosya.pdf\""
        ) from exc

    root = tk.Tk()
    root.withdraw()
    root.wm_attributes("-topmost", 1)
    files = filedialog.askopenfilenames(
        title="Select PDF files",
        filetypes=[("PDF files", "*.pdf")],
    )
    root.destroy()
    return list(files)


def main() -> int:
    # If args are provided, fall back to CLI parsing.
    if len(sys.argv) > 1:
        from pdf2zh_next.main import main as cli_main

        return asyncio.run(cli_main())

    files = _select_files()
    if not files:
        print("No file selected.")
        return 1

    from rich.logging import RichHandler
    import logging

    from pdf2zh_next.config import ConfigManager
    from pdf2zh_next.high_level import do_translate_file_async

    logging.basicConfig(level=logging.INFO, handlers=[RichHandler()])
    settings = ConfigManager().initialize_config()
    settings.basic.input_files = set(files)
    return asyncio.run(do_translate_file_async(settings, ignore_error=True))


if __name__ == "__main__":
    raise SystemExit(main())

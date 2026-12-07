from pathlib import Path
import time
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

NOTES_DIR = Path(__file__).parent / "notes"


def is_txt_file(path_str: str) -> bool:
    """Return True only for .txt files."""
    return Path(path_str).suffix.lower() == ".txt"


def read_note_text(path: Path) -> str:
    """Wait briefly for Notepad to finish saving, then read the file as UTF-8."""
    time.sleep(0.2)
    try:
        # utf-8-sig strips the optional BOM marker that Windows Notepad sometimes adds.
        return path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return "<file was deleted before it could be read>"
    except PermissionError:
        return "<file is temporarily locked by another program>"
    except UnicodeDecodeError:
        return "<could not decode file as UTF-8 text>"


class NoteHandler(FileSystemEventHandler):
    """Reacts to .txt file changes inside the notes folder."""

    def __init__(self) -> None:
        super().__init__()
        self._recent_events: dict[tuple[str, str], float] = {}

    def _is_duplicate(self, kind: str, path_str: str, window_sec: float = 0.3) -> bool:
        """Windows often fires two rapid events for a single Ctrl+S; skip duplicates."""
        now = time.monotonic()
        key = (kind, path_str)
        last = self._recent_events.get(key, 0.0)
        self._recent_events[key] = now
        return (now - last) < window_sec

    def on_created(self, event) -> None:
        if event.is_directory or not is_txt_file(event.src_path):
            return
        if self._is_duplicate("created", event.src_path):
            return

        path = Path(event.src_path)
        text = read_note_text(path)
        print(f"\n[CREATED] {path.name}")
        print(f"Content: {text!r}")

    def on_modified(self, event) -> None:
        if event.is_directory or not is_txt_file(event.src_path):
            return
        if self._is_duplicate("modified", event.src_path):
            return

        path = Path(event.src_path)
        text = read_note_text(path)
        print(f"\n[MODIFIED] {path.name}")
        print(f"Content: {text!r}")

    def on_moved(self, event) -> None:
        if event.is_directory:
            return
        src_is_txt = is_txt_file(event.src_path)
        dest_is_txt = is_txt_file(event.dest_path)
        if not src_is_txt and not dest_is_txt:
            return

        src_name = Path(event.src_path).name
        dest_name = Path(event.dest_path).name
        print(f"\n[RENAMED] {src_name} -> {dest_name}")

    def on_deleted(self, event) -> None:
        if event.is_directory or not is_txt_file(event.src_path):
            return

        path = Path(event.src_path)
        print(f"\n[DELETED] {path.name}")


def main() -> None:
    NOTES_DIR.mkdir(exist_ok=True)

    existing = sorted(NOTES_DIR.glob("*.txt"))
    print(f"Watching folder: {NOTES_DIR}")
    print(f"Existing .txt notes ({len(existing)}): {[p.name for p in existing]}")
    print("Edit, create, rename, or delete .txt files in that folder. Press Ctrl+C to stop.\n")

    observer = Observer()
    observer.schedule(NoteHandler(), str(NOTES_DIR), recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping watcher...")
        observer.stop()
    observer.join()


if __name__ == "__main__":
    main()

"""JSON Lines dosyalarını okuma ve yazma; projede veri dosyalarına yalnızca buradan erişilir."""

import json
from pathlib import Path


def read_jsonl(path: str | Path) -> list[dict]:
    """Her satırı bir JSON nesnesi olan dosyayı okur ve sözlük listesi döndürür."""
    with Path(path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path: str | Path, rows: list[dict]) -> None:
    """Sözlükleri satır satır JSON olarak yazar; klasör yoksa açar."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    # newline="\n": Windows'ta da satır sonu \n olur, böylece dosya her bilgisayarda bayt bayt aynı.
    with out.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            # ensure_ascii=False: "önce" dosyaya önce diye değil, olduğu gibi yazılır.
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

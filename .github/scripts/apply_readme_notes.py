#!/usr/bin/env python3
"""SDK 배포 업데이트 안내를 데모 README 의 'SDK Updates' 구간에 버전별로 넣는다.

사용: apply_readme_notes.py <README> <VERSION> <NOTES_FILE>
- NOTES_FILE: SDK PR 본문 <!-- demo-readme:start --> ~ <!-- demo-readme:end --> 구간 (markdown).
- 구간이 없으면 '## Historical Notes' · '## License' 중 먼저 나오는 제목 앞 (없으면 끝) 에 만든다.
- 같은 버전 항목이 있으면 바꾸고, 없으면 맨 위 (최신순) 에 넣는다. 결과가 같으면 파일을 건드리지 않는다.
- 종료 코드: 0 = 바뀜, 3 = 변경 없음 (안내 비었거나 이미 같음).
"""
import re
import sys

START, END = "<!-- SDK_UPDATES_START -->", "<!-- SDK_UPDATES_END -->"


def main():
    readme, version, notes_file = sys.argv[1:4]
    notes = open(notes_file, encoding="utf-8").read().replace("\r", "").strip()
    if not notes:
        print("안내 없음 — 건너뜀")
        return 3
    text = open(readme, encoding="utf-8").read()
    vs, ve = f"<!-- SDK_UPDATE {version} START -->", f"<!-- SDK_UPDATE {version} END -->"
    # 안내 첫 줄이 제목이 아니면 버전 제목을 붙인다
    body = notes if re.match(r"^#{2,4} ", notes) else f"### {version}\n\n{notes}"
    entry = f"{vs}\n{body}\n{ve}"

    if START not in text:
        block = f"{START}\n## SDK Updates\n\n{END}\n\n"
        m = re.search(r"^## (Historical Notes|License)\b", text, re.M)
        text = text[:m.start()] + block + text[m.start():] if m else text.rstrip("\n") + "\n\n" + block

    s, e = text.index(START), text.index(END)
    inner = text[s + len(START):e]
    if vs in inner and ve in inner:
        inner = re.sub(re.escape(vs) + r".*?" + re.escape(ve), lambda _: entry, inner, flags=re.S)
    else:
        head = "## SDK Updates\n"
        i = inner.find(head)
        pos = i + len(head) if i >= 0 else 0
        inner = inner[:pos] + "\n" + entry + "\n" + inner[pos:]
    inner = re.sub(r"\n{3,}", "\n\n", inner)
    new = text[:s + len(START)] + inner + text[e:]
    if new == open(readme, encoding="utf-8").read():
        print("이미 반영됨 — 변경 없음")
        return 3
    open(readme, "w", encoding="utf-8").write(new)
    print(f"README 에 {version} 업데이트 안내 반영")
    return 0


if __name__ == "__main__":
    sys.exit(main())

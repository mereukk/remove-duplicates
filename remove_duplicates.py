import re
import sys
import os
import glob


def remove_duplicate_messages(html_content):
    """같은 data-messageid가 연속으로 나오면 두 번째를 제거"""
    # <div class="message 기준으로 분할 (delimiter 유지)
    parts = re.split(r'(?=<div class="message )', html_content)

    result = []
    prev_messageid = None

    for part in parts:
        match = re.search(r'data-messageid="([^"]+)"', part)
        if match:
            current_id = match.group(1)
            if current_id == prev_messageid:
                continue  # 중복 제거
            prev_messageid = current_id
        else:
            prev_messageid = None

        result.append(part)

    return ''.join(result)


def process_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    original_len = len(content)
    cleaned = remove_duplicate_messages(content)

    # 원본 옆에 _deduped 파일 생성
    name, ext = os.path.splitext(filepath)
    output_path = f"{name}_deduped{ext}"

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(cleaned)

    # 제거된 메시지 수 계산
    orig_count = len(re.findall(r'data-messageid="', content))
    new_count = len(re.findall(r'data-messageid="', cleaned))
    removed = orig_count - new_count

    print(f"  {os.path.basename(filepath)}")
    print(f"    제거된 중복 메시지: {removed}개")
    print(f"    저장: {os.path.basename(output_path)}")
    return removed


def main():
    if len(sys.argv) < 2:
        # 인자 없으면 현재 폴더의 .html, .txt 전부 처리
        files = glob.glob("*.html") + glob.glob("*.txt")
        if not files:
            print("처리할 .html 또는 .txt 파일이 없습니다.")
            return
    else:
        files = sys.argv[1:]

    total_removed = 0
    print("중복 메시지 제거 시작\n")
    for f in files:
        if not os.path.isfile(f):
            print(f"  [건너뜀] {f} - 파일 없음")
            continue
        total_removed += process_file(f)

    print(f"\n완료! 총 {total_removed}개 중복 제거")


if __name__ == "__main__":
    main()

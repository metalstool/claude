import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from . import cards, content, store


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")  # 한국어 Windows 콘솔(cp949) 대비
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")

    parser = argparse.ArgumentParser(prog="insta_auto", description="요리 이론 콘텐츠 만들기")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("ideas", help="주제 추천")
    p.add_argument("-n", type=int, default=10, help="추천 개수")
    p = sub.add_parser("make", help="주제로 카드와 캡션 만들기")
    p.add_argument("topic")
    p = sub.add_parser("render", help="post.json을 고친 뒤 카드와 캡션 다시 만들기")
    p.add_argument("folder", type=Path)
    sub.add_parser("list", help="만든 게시물 목록")
    args = parser.parse_args(argv)
    handle = os.environ.get("INSTA_HANDLE", "")

    try:
        if args.command == "ideas":
            for topic in content.suggest_topics(args.n, store.topics()):
                print("-", topic)
        elif args.command == "make":
            print("만드는 중이에요...")
            post = content.generate_post(args.topic)
            folder = store.create(args.topic, post)
            print("저장 위치:", folder)
            print(f"카드 {len(cards.render(post, folder, handle))}장을 만들었어요.")
            if post.fact_checks:
                print("\n게시 전에 확인하세요:")
                for item in post.fact_checks:
                    print("-", item)
        elif args.command == "render":
            _, post = store.load(args.folder)
            paths = cards.render(post, args.folder, handle)
            store.write_caption(args.folder, post)
            print(f"카드 {len(paths)}장과 캡션을 다시 만들었어요.")
        elif args.command == "list":
            for folder in store.folders():
                print(folder.name)
    except (content.GenerationError, cards.CardError) as e:
        print("오류:", e, file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError) as e:
        print(f"오류: 게시물 파일을 읽거나 쓰지 못했어요. {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Check the pilot rule in workshop.md using two anonymous group totals."""

import argparse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("--sentence", "--workflow"):
        parser.add_argument(option, required=True, type=int, nargs=4,
                            metavar=("STARTED", "ON_TIME", "PASSED", "ERROR_CARDS"))
    parser.add_argument("--zh", action="store_true", help="用中文显示结果")
    args = parser.parse_args()

    def label(english, chinese):
        return chinese if args.zh else english

    for started, returned, passed, errors in (args.sentence, args.workflow):
        if started < 1 or min(passed, errors) < 0 or not passed + errors <= returned <= started:
            parser.error(label(
                "Each group needs at least one pair. Check counts and score each card only once.",
                "每种开场至少需要一对参与者。请核对各项数字，每张卡只计一次。",
            ))

    pairs, _, short_pass, short_errors = args.sentence
    other, _, full_pass, full_errors = args.workflow
    print(label("Passed by the deadline", "按时通过"),
          f"A {short_pass}/{pairs} · B {full_pass}/{other}")
    if short_errors or full_errors:
        print(label("Stop and review the serious errors.", "暂停，先复盘严重错误。"))
    elif pairs != other or pairs < 5:
        print(label("Stop. Use equal groups of at least five pairs.", "暂停，两组对数须相同且各至少五对。"))
    elif 5 * short_pass < 4 * pairs or 5 * (short_pass - full_pass) < pairs:
        print(label("Stop. A missed the pilot threshold.", "暂停，A 未达到试行门槛。"))
    else:
        print(label("Continue testing A with a fresh group.", "换一批参与者，继续试用 A。"))


if __name__ == "__main__":
    main()

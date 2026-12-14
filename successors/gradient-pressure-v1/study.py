"""Exclusive first capture and exact immutable replay."""
import argparse
import json
import kernel
import record


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    args = cli.parse_args()
    protocol = record.checked(args.freeze_sha256)
    path = record.HERE / 'results/study.json'
    if args.mode == 'replay' and record.sha(path) != args.study_sha256:
        raise ValueError('external study identity differs')
    result = kernel.compute(protocol, args.freeze_sha256)
    if args.mode == 'capture':
        record.exclusive(path, result)
    elif path.read_bytes() != record.encoded(result):
        raise ValueError('exact pressure replay differs')
    print(json.dumps({'status': 'PASS', 'study_sha256': record.sha(path), 'counts': result['counts']}))


if __name__ == '__main__':
    main()

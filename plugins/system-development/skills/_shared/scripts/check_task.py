#!/usr/bin/env python3
"""Validate an impact assessment against the current Git worktree."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys


AREAS = {"spec": "仕様書・受入条件", "db": "DB・永続データ", "ui": "UI",
         "test": "テスト", "review": "独立レビュー"}
DECISIONS = {"needed": "必要", "not_needed": "不要", "investigate": "要調査"}
STATES = {"proposed": "提案", "ready": "未着手", "in_progress": "進行中",
          "blocked": "保留", "done": "完了", "cancelled": "取り消し"}
COMPLETED_DISPLAY_LIMIT = 3


def git(*args):
    result = subprocess.run(["git", *args], capture_output=True)
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace").strip() or "Git command failed")
    return result.stdout


def relative_path(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected a repository-relative file path")
    path = Path(value)
    if path.is_absolute() or ".." in path.parts or ".git" in path.parts or not path.parts:
        raise ValueError(f"unsafe repository path: {value!r}")
    return path


def plain_file(value):
    path = relative_path(value)
    if any(part.is_symlink() for part in (path, *path.parents)) or not path.is_file():
        raise ValueError(f"expected a regular repository file: {value!r}")
    return path


def file_digest(path):
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.digest()


def snapshot(base, task):
    tracked = git("diff", "--no-ext-diff", "--name-only", "--no-renames", "-z", base, "--")
    untracked = git("ls-files", "--others", "--exclude-standard", "-z")
    names = set((tracked + untracked).split(b"\x00")) - {b"", os.fsencode(task)}
    hasher = hashlib.sha256()
    hasher.update(base.encode("ascii"))
    db_paths = []
    for name in sorted(names):
        path = relative_path(os.fsdecode(name))
        if "migrations" in (part.lower() for part in path.parts[:-1]) or path.name.lower() in {"schema.sql", "schema.prisma"}:
            db_paths.append(str(path))
        hasher.update(name + b"\x00")
        if any(parent.is_symlink() for parent in path.parents):
            # A tracked descendant of a directory replaced by a symlink was deleted.
            hasher.update(b"D")
            continue
        try:
            mode = path.lstat().st_mode
        except (FileNotFoundError, NotADirectoryError):
            hasher.update(b"D")
            continue
        if stat.S_ISLNK(mode):
            hasher.update(b"L" + hashlib.sha256(os.fsencode(os.readlink(path))).digest())
        elif stat.S_ISREG(mode):
            hasher.update(b"X" if mode & stat.S_IXUSR else b"F")
            hasher.update(file_digest(path))
        elif stat.S_ISDIR(mode) and not (path / ".git").exists():
            # A tracked file replaced by a directory. Its files have separate entries.
            hasher.update(b"D")
        else:
            raise ValueError(f"unsupported change (submodule or special file): {path}")
    return hasher.hexdigest(), db_paths


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def check_request_id(record, label):
    if "request_id" not in record:
        return None
    value = record["request_id"]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: request_id must be a nonempty string")
    return value


def check_tasks(tasks, request_id, finishing):
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("add a nonempty tasks array (title, owner, status, acceptance) to the plan")
    current_tasks = []
    for index, item in enumerate(tasks, 1):
        if not isinstance(item, dict):
            raise ValueError(f"task {index}: expected a task object")
        item_request_id = check_request_id(item, f"task {index}")
        if item_request_id is not None and request_id is None:
            raise ValueError(f"task {index}: request_id requires a top-level request_id")
        for field in ("title", "owner", "acceptance", "status"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                raise ValueError(f"task {index}: missing {field}")
        state = item["status"]
        if state not in STATES:
            raise ValueError(f"task {index}: unknown status {state}")
        if state == "cancelled" and not (isinstance(item.get("reason"), str) and item["reason"].strip()):
            raise ValueError(f"task {index}: cancellation reason required")
        if finishing and state not in ("done", "cancelled"):
            raise ValueError(f"task {index}: {state} remains open")
        # Validate all history before limiting the report to the current request.
        if item_request_id == request_id:
            current_tasks.append(item)
            if finishing and request_id is not None and state == "done":
                result = item.get("result")
                if not isinstance(result, str) or not result.strip():
                    raise ValueError(f"task {index}: result required for completed task")
    if not current_tasks:
        raise ValueError("no tasks match the top-level request_id")
    return current_tasks


def one_line(value):
    return " ".join(value.split())


def show_plan(record, tasks):
    print("**タスクリスト**\n")
    omitted_indices = set()
    if "request_id" not in record:
        completed_indices = [index for index, item in enumerate(tasks) if item["status"] == "done"]
        omitted_indices = set(completed_indices[:-COMPLETED_DISPLAY_LIMIT])
    for index, item in enumerate(tasks):
        if index in omitted_indices:
            continue
        state = item["status"]
        mark = "x" if state == "done" else " "
        print(f"- [{mark}] {one_line(item['title'])}（{STATES[state]}・担当 {one_line(item['owner'])}）"
              f" 完了条件：{one_line(item['acceptance'])}")
        if state == "cancelled":
            print(f"  取り消し理由：{one_line(item['reason'])}")
    if omitted_indices:
        print(f"\n完了 {len(omitted_indices)} 件を省略。全件はタスク正本を参照。")
    areas = record["areas"]
    visible_areas = [
        key for key in [*AREAS, *sorted(areas.keys() - AREAS.keys())]
        if areas[key]["decision"] != "not_needed"
    ]
    if visible_areas:
        print("\n**影響領域**\n")
    for key in visible_areas:
        item = areas[key]
        print(f"- {one_line(AREAS.get(key, key))}：{DECISIONS[item['decision']]}（{one_line(item['reason'])}）")


def show_results(tasks):
    print("**実施結果**\n")
    for item in tasks:
        state = item["status"]
        detail = item["result"] if state == "done" else item["reason"]
        print(f"- {one_line(item['title'])}（{STATES[state]}） {one_line(detail)}")


def validate(task, finishing):
    record = json.loads(task.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    if not isinstance(record, dict) or not isinstance(record.get("areas"), dict):
        raise ValueError("task must contain an areas object")
    request_id = check_request_id(record, "task record")
    current_tasks = check_tasks(record.get("tasks"), request_id, finishing)
    areas = record["areas"]
    missing = AREAS.keys() - areas.keys()
    if missing:
        raise ValueError("missing impact areas: " + ", ".join(sorted(missing)))
    for name, item in areas.items():
        if not isinstance(item, dict):
            raise ValueError(f"{name}: expected an assessment object")
        decision = item.get("decision")
        if decision not in ("needed", "not_needed", "investigate"):
            raise ValueError(f"{name}: invalid decision")
        if not isinstance(item.get("reason"), str) or not item["reason"].strip():
            raise ValueError(f"{name}: missing reason")
        if finishing and decision == "investigate":
            raise ValueError(f"{name}: investigate remains open")
        evidence = item.get("evidence", [])
        if not isinstance(evidence, list):
            raise ValueError(f"{name}: evidence must be a list")
        if finishing and decision == "needed" and not evidence:
            raise ValueError(f"{name}: evidence required")
        for value in evidence:
            path = plain_file(value) if finishing else relative_path(value)
            if path == task:
                raise ValueError(f"{name}: task record cannot serve as its own evidence")
    return record, current_tasks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("plan", "digest", "finish"))
    parser.add_argument("--task", required=True, help="repository-relative task JSON path")
    parser.add_argument("--base", required=True, help="base commit or revision")
    args = parser.parse_args()
    if git("rev-parse", "--show-prefix").strip() or git("rev-parse", "--is-inside-work-tree").strip() != b"true":
        raise ValueError("run from the root of a Git working tree")
    base = git("rev-parse", "--verify", "--end-of-options", args.base + "^{commit}").decode().strip()
    task = plain_file(args.task)
    if args.command != "digest":
        record, current_tasks = validate(task, args.command == "finish")
    if args.command == "plan":
        show_plan(record, current_tasks)
        return
    digest, db_paths = snapshot(base, task)
    if args.command == "digest":
        print(digest)
        return
    if db_paths and record["areas"]["db"]["decision"] != "needed":
        raise ValueError("db must be needed for changed DB paths: " + ", ".join(db_paths))
    if record.get("diff_sha256") != digest:
        raise ValueError("missing or stale diff_sha256; review current changes before recording the digest")
    if "request_id" in record:
        show_results(current_tasks)
    else:
        show_plan(record, current_tasks)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(f"check_task: {error}", file=sys.stderr)
        sys.exit(1)

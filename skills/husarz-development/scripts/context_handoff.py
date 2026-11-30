"""Reserve a fresh chat for a saved Husarz checkpoint and record its owner."""

import argparse
import os
from pathlib import Path
import tempfile
from uuid import UUID


def bind_destination(reservation, destination):
    # The new chat can start before create_thread returns to the old chat.
    # Publish a complete receipt exactly once, from either side.
    receipt = reservation / "destination"
    with tempfile.NamedTemporaryFile(dir=reservation, delete=False) as temp:
        temp.write(destination.encode("ascii"))
    try:
        try:
            os.link(temp.name, receipt)
        except FileExistsError:
            if receipt.read_text(encoding="ascii") != destination:
                raise ValueError("Another chat owns this checkpoint.")
    finally:
        Path(temp.name).unlink()


def ownership(directory, current):
    # Each source can have one successor. Follow the chain to its current owner.
    if not directory.exists():
        return "ACTIVE"
    transfers = {}
    for entry in directory.iterdir():
        if entry.is_dir():
            try:
                transfers[entry.name] = (entry / "destination").read_text(encoding="ascii")
            except FileNotFoundError:
                transfers[entry.name] = None
    if not transfers:
        return "ACTIVE"

    roots = transfers.keys() - set(transfers.values())
    if len(roots) != 1:
        raise ValueError("Conflicting transfers; reconcile the task's chat history.")
    owner = roots.pop()
    visited = set()
    while owner in transfers:
        if owner in visited:
            raise ValueError("Cycle in transfer history.")
        visited.add(owner)
        destination = transfers[owner]
        if destination is None:
            break
        owner = destination
    if len(visited) != len(transfers):
        raise ValueError("Incomplete transfer chain; check the saved receipts.")
    if owner in transfers:
        return "PENDING " + owner
    return "ACTIVE" if owner == current else "SENT " + owner


def handoff(action, task, current, peer=None):
    journal = task / "progress.md"
    current = str(UUID(current))
    source = str(UUID(peer)) if action in ("resume", "takeover") else current
    directory = task / ".context-handoffs"
    reservation = directory / source
    if not journal.is_file():
        raise ValueError("Missing progress.md in the task directory.")
    if action == "status":
        return ownership(directory, current)

    if action == "prepare":
        directory.mkdir(exist_ok=True)
        status = ownership(directory, current)
        if status != "ACTIVE":
            return status
        if f"## Context checkpoint {source}" not in journal.read_text(encoding="utf-8").splitlines():
            raise ValueError("Save the current chat's context checkpoint in progress.md first.")
        try:
            reservation.mkdir()
        except FileExistsError:
            return ownership(directory, current)
        return "CREATE " + source

    if action == "takeover":
        if (directory / current).exists():
            raise ValueError("Start manual recovery in a fresh chat.")
        if source == current or ownership(directory, current) != "SENT " + source:
            raise ValueError("Manual takeover requires the previous destination's ID.")
        reservation.mkdir()
        bind_destination(reservation, current)
        return "RESUME " + current

    if not reservation.is_dir():
        raise ValueError("No prepared checkpoint for this source chat.")
    if action == "release":
        # Only used after the client definitively rejected creation.
        reservation.rmdir()
        return "RELEASED"

    destination = current if action == "resume" else str(UUID(peer))
    if destination == source:
        raise ValueError("Resume requires a fresh chat.")
    already_forwarded = (directory / destination).exists()
    existing_receipt = (reservation / "destination").exists()
    if already_forwarded and (action == "resume" or not existing_receipt):
        raise ValueError("This chat has already handed off its work.")
    bind_destination(reservation, destination)
    return "RESUME " + destination if action == "resume" else "SENT " + destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for name in ("status", "prepare", "sent", "resume", "release", "takeover"):
        command = commands.add_parser(name)
        command.add_argument("task", type=Path)
        if name in ("sent", "resume", "takeover"):
            command.add_argument("peer", help="Destination ID for sent, source ID for resume or takeover.")
    args = parser.parse_args()
    try:
        current = os.environ["CODEX_THREAD_ID"]
        print(handoff(args.action, args.task, current, getattr(args, "peer", None)))
    except (OSError, KeyError, ValueError) as error:
        parser.exit(1, f"Handoff failed: {error}\n")


if __name__ == "__main__":
    main()

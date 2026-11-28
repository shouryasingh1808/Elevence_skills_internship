"""Task 5 compare: checks the facts found in a file against what the customer wrote."""

from Task_5.extract import FIELDS


def compare_facts(file_facts, message_facts):
    matches, conflicts, unverified = [], [], []
    for field in FIELDS:
        in_file = set(file_facts[field])
        in_message = set(message_facts[field])
        if in_file and in_message:
            if in_file & in_message:
                matches.append(field)
            else:
                conflicts.append({"field": field, "message": sorted(in_message), "file": sorted(in_file)})
        elif in_message:
            unverified.append(field)

    status = "conflict" if conflicts else ("match" if matches else "unverified")
    return {"status": status, "matches": matches, "conflicts": conflicts, "unverified": unverified}
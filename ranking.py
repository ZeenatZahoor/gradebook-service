def top_student(marks: dict[str, float]) -> str:
    """Return the name of the student with the highest percentage.

    A highest percentage of 0 still counts. With a tie, the first student wins.
    """
    if not marks:
        raise ValueError("empty class: there is no top student")
    best = ""
    highest = float("-inf")
    for name, percentage in marks.items():
        if percentage > highest:
            best = name
            highest = percentage
    return best


def class_average(marks: dict[str, float]) -> float:
    """Return the average percentage of the class."""
    if not marks:
        raise ValueError("empty class: there is no average")
    total = 0.0
    for percentage in marks.values():
        total += percentage
    return total / len(marks)


def honour_list(name: str, names: list[str] | None = None) -> list[str]:
    """Add a name to the list and return it.

    Without a list, a new one is started on every call. A list that is
    passed in is changed in place.
    """
    if names is None:
        names = []
    names.append(name)
    return names

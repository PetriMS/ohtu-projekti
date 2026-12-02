from typing import cast, final


@final
class Category:
    id: int
    category_name: str

    def __init__(self, entry: dict[str, str | int]):
        self.id = cast(int, entry["id"])
        self.category_name = cast(str, entry["category_name"])

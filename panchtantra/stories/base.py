"""Story format shared by the shorts and the long YouTube tellings."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Story:
    id: str
    title: str
    hook: str
    moral: str
    chars: dict
    scenes: list                 # [(prompt, narration), ...]
    kind: str = "short"          # short | long
    intro: str = ""              # long-form: spoken opening before scene 1

    def prompt(self, i: int) -> str:
        p = self.scenes[i][0]
        try:
            return p.format(**self.chars)
        except (KeyError, IndexError) as e:
            raise ValueError(f"{self.id} scene {i + 1}: unknown character {e}") from None

    def narration(self) -> list[str]:
        return [n for _, n in self.scenes]

    def words(self) -> int:
        return len(" ".join([self.hook, self.intro, self.moral] + self.narration()).split())


def S(id, title, hook, moral, chars, scenes, kind="short", intro=""):
    return Story(id=id, title=title, hook=hook, moral=moral, chars=chars, scenes=scenes, kind=kind, intro=intro)

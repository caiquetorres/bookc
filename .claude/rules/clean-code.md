# Clean code

The most important rule in this project. When choosing between short code and clear
code, choose clear.

## Functions

- Split work into many small functions, each with a single responsibility.
- If a block needs a comment to say what it does, extract it into a function with that
  name.
- A function that coordinates steps calls other functions; it does not mix coordination
  with the details of each step.
- Prefer early returns over nested conditionals.

## Names

- A name says what the thing is or does, without having to read the implementation.
- Functions start with a verb; variables are nouns; booleans read like a question
  (`is_`, `has_`, `should_`).
- No abbreviations, and no generic names such as `data`, `tmp`, `aux` or `process`.
- Give numbers and strings with special meaning a name, using constants.

```python
# Bad
def proc(d):
    return [x for x in d if x.n > 0 and not x.dr]


# Good
def select_publishable_chapters(chapters):
    return [chapter for chapter in chapters if is_publishable(chapter)]


def is_publishable(chapter):
    return chapter.word_count > 0 and not chapter.is_draft
```

## Comments

- Comment the why, when it is not obvious. Names take care of the what.

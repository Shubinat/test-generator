from string import Formatter


def read_markdown(path):
    try:
        content = path.read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeError) as error:
        raise ValueError(f"Не удалось прочитать {path}: {error}") from error
    if not content:
        raise ValueError(f"Файл пуст: {path}")
    return content


def build_prompt(input_path, prompt_path, count):
    description = read_markdown(input_path)
    template = read_markdown(prompt_path)
    try:
        fields = set()
        for _, name, spec, conversion in Formatter().parse(template):
            if name is None:
                continue
            if name not in {"input", "count"} or spec or conversion is not None:
                raise ValueError("Разрешены только подстановки {input} и {count}.")
            fields.add(name)
        if fields != {"input", "count"}:
            raise ValueError("Нужны обе подстановки: {input} и {count}.")
        return template.format(input=description, count=count)
    except ValueError as error:
        raise ValueError(f"Некорректный шаблон {prompt_path}: {error}") from error

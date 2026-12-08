import argparse
from pathlib import Path
from tempfile import NamedTemporaryFile

from scenario_generator.markdown import render_markdown
from scenario_generator.ollama import generate_scenarios
from scenario_generator.prompt import build_prompt

PROJECT_DIR = Path(__file__).resolve().parent


def write_output(path, markdown):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, suffix=".tmp", delete=False
    ) as temporary:
        temporary_path = Path(temporary.name)
        try:
            temporary.write(markdown)
            temporary.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(
        description="Сгенерировать тестовые сценарии по описанию через Ollama."
    )
    parser.add_argument("count", type=int, help="Количество сценариев (от 2)")
    parser.add_argument("--model", default="qwen2.5:1.5b", help="Модель Ollama")
    parser.add_argument("--input", type=Path, default=PROJECT_DIR / "input.md")
    parser.add_argument("--prompt", type=Path, default=PROJECT_DIR / "prompt.md")
    parser.add_argument("--output", type=Path, default=PROJECT_DIR / "output.md")
    args = parser.parse_args()
    if args.count < 2:
        parser.error("Нужно минимум 2 сценария, чтобы включить оба типа.")
    model = args.model.strip()
    if not model:
        parser.error("Название модели не может быть пустым.")

    try:
        if args.output.suffix.lower() != ".md":
            raise ValueError("Выходной файл должен иметь расширение .md.")
        if args.output.resolve() in {args.input.resolve(), args.prompt.resolve()}:
            raise ValueError("Выходной файл должен отличаться от описания и шаблона.")
        if args.output.is_dir():
            raise ValueError("В качестве выходного файла указана папка.")
        prompt = build_prompt(args.input, args.prompt, args.count)
        scenarios = generate_scenarios(model, prompt, args.count)
        write_output(args.output, render_markdown(scenarios))
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"Ошибка: {error}\n")

    print(f"Сохранено сценариев: {len(scenarios)}. Файл: {args.output}")


if __name__ == "__main__":
    main()

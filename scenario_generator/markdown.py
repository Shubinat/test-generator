TYPE_LABELS = {"positive": "позитивный", "negative": "негативный"}


def render_markdown(scenarios):
    lines = ["# Сценарии тестирования"]
    for number, scenario in enumerate(scenarios, start=1):
        title = scenario["title"].strip()
        label = TYPE_LABELS[scenario["type"]]
        lines.extend(["", f"## {number}. {title}", "", f"**Тип** — {label}", "", "**Шаги**", ""])
        for step_number, step in enumerate(scenario["steps"], start=1):
            lines.append(f"{step_number}. {step.strip()}")
        lines.extend(["", f"**Ожидаемый результат** — {scenario['expected'].strip()}"])
    return "\n".join(lines) + "\n"

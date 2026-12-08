import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

TYPES = ("positive", "negative")
TEXT_FIELDS = ("title", "expected")
SCENARIO_FIELDS = {
    "type": {"type": "string", "enum": list(TYPES)},
    **{field: {"type": "string"} for field in TEXT_FIELDS},
    "steps": {"type": "array", "items": {"type": "string"}, "minItems": 1},
}


def generate_scenarios(model, prompt, count):
    schema = {
        "type": "array",
        "minItems": count,
        "maxItems": count,
        "items": {
            "type": "object",
            "properties": SCENARIO_FIELDS,
            "required": list(SCENARIO_FIELDS),
            "additionalProperties": False,
        },
    }
    request = Request(
        "http://127.0.0.1:11434/api/generate",
        data=json.dumps({
            "model": model,
            "prompt": prompt,
            "stream": False,
            "format": schema,
            "options": {"temperature": 0.2},
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urlopen(request, timeout=300) as response:
            result = json.load(response)
    except (json.JSONDecodeError, UnicodeError) as error:
        raise ValueError("Ollama вернула некорректный JSON.") from error
    except HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise ValueError(f"Ollama вернула HTTP {error.code}: {details}") from error
    except (URLError, TimeoutError) as error:
        raise ValueError(f"Ошибка связи с Ollama на 127.0.0.1:11434: {error}") from error

    try:
        if not isinstance(result, dict) or result.get("done") is not True:
            raise ValueError("Ollama не завершила генерацию.")
        scenarios = json.loads(result["response"])
    except (KeyError, TypeError, json.JSONDecodeError) as error:
        raise ValueError("Ollama вернула ответ в неожиданном формате.") from error
    if not isinstance(scenarios, list) or len(scenarios) != count:
        raise ValueError(f"Модель должна вернуть ровно {count} сценариев.")

    for scenario in scenarios:
        if not isinstance(scenario, dict) or scenario.get("type") not in TYPES:
            raise ValueError("Некорректный тип сценария.")
        if scenario.keys() != SCENARIO_FIELDS.keys():
            raise ValueError("Набор полей сценария не соответствует схеме.")
        steps = scenario["steps"]
        if not isinstance(steps, list) or not steps:
            raise ValueError("В сценарии отсутствуют шаги.")
        for value in [*(scenario.get(field) for field in TEXT_FIELDS), *steps]:
            if not isinstance(value, str) or not value.strip() or len(value.splitlines()) != 1:
                raise ValueError("В сценарии есть пустое или некорректное поле.")

    if {scenario["type"] for scenario in scenarios} != set(TYPES):
        raise ValueError("Модель должна вернуть позитивные и негативные сценарии.")
    titles = {" ".join(scenario["title"].casefold().split()) for scenario in scenarios}
    if len(titles) != count:
        raise ValueError("Модель вернула сценарии с одинаковыми заголовками.")
    step_sets = {
        tuple(" ".join(step.casefold().split()) for step in scenario["steps"])
        for scenario in scenarios
    }
    if len(step_sets) != count:
        raise ValueError("Модель вернула сценарии с одинаковыми шагами.")
    return scenarios

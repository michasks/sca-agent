# Makefile

.PHONY: run dev test shell system-dependencies setup

# Определяем ОС (Linux / macOS)
UNAME_S := $(shell uname -s)

## Запуск приложения с переменными окружения
run:
	@uv run --env-file=.env fastapi dev
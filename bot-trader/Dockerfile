FROM python:3.12-slim
WORKDIR /app

COPY pyproject.toml ./
RUN mkdir -p src/bot_trader && touch src/bot_trader/__init__.py \
    && pip install --no-cache-dir -e ".[alpaca]"

COPY src ./src

RUN useradd --no-create-home app && mkdir data && chown app data
USER app

ENTRYPOINT ["bot-trader"]
CMD ["backtest"]

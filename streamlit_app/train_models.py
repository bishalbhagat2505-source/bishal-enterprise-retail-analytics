"""Train all four pipelines from the configured MySQL database."""

import tomllib
from pathlib import Path

from data_access import load_mysql_data
from modeling import train_and_save_models


def main() -> None:
    secrets_path = Path(__file__).parent / ".streamlit" / "secrets.toml"
    if not secrets_path.exists():
        raise FileNotFoundError(
            "Copy .streamlit/secrets.toml.example to secrets.toml and add MySQL credentials first."
        )
    with secrets_path.open("rb") as file:
        settings = tomllib.load(file)
    mysql_settings = settings.get("mysql", {})
    if not mysql_settings.get("password"):
        raise ValueError("Add the MySQL password to .streamlit/secrets.toml before training.")
    data = load_mysql_data(mysql_settings)
    trained = train_and_save_models(data, "mysql")
    print("Saved pipelines:", ", ".join(trained))


if __name__ == "__main__":
    main()

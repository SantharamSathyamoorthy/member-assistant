from openai import OpenAI

from member_assistant.config import settings


def main() -> None:
    # TODO 1: print settings.openai_api_key and see what appears
    print(settings.openai_api_key)

    client = OpenAI(api_key=settings.openai_api_key.get_secret_value())
    models = client.models.list()

    # TODO 2: print how many models are in models.data
    print(f"Number of models: {len(models.data)}")


if __name__ == "__main__":
    main()

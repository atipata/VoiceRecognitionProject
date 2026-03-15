import argostranslate.package
import argostranslate.translate

class ArgosTranslator:
    def __init__(self, from_code="ja", to_code="en"):
        self.from_code = from_code
        self.to_code = to_code
        self.translation = None

        self._load_languages()

    # ----------------------------
    # Load installed language pair
    # ----------------------------
    def _load_languages(self):
        installed_languages = argostranslate.translate.get_installed_languages()

        from_lang = next(
            (lang for lang in installed_languages if lang.code == self.from_code),
            None
        )
        to_lang = next(
            (lang for lang in installed_languages if lang.code == self.to_code),
            None
        )

        if not from_lang or not to_lang:
            raise Exception(
                f"Language pair {self.from_code} → {self.to_code} not installed."
            )

        self.translation = from_lang.get_translation(to_lang)

    # ----------------------------
    # Translate text
    # ----------------------------
    def translate(self, text):
        if not text or text.strip() == "":
            return ""

        return self.translation.translate(text)

    # ----------------------------
    # Optional: install model from file
    # ----------------------------
    @staticmethod
    def install_model(path):
        argostranslate.package.install_from_path(path)

if __name__ == "__main__":
    # ArgosTranslator.install_model("model/argos/translate-ja_en.zip")
    translator = ArgosTranslator("ja", "en")

    text = "こんにちは、元気ですか？"
    result = translator.translate(text)

    print(result)
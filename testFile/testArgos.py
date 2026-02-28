import argostranslate.package
import argostranslate.translate

# one time only!
#argostranslate.package.install_from_path(r"model\argos\translate-ja_en-1_1.argosmodel")

installed_languages = argostranslate.translate.get_installed_languages()

ja = next(lang for lang in installed_languages if lang.code == "ja")
en = next(lang for lang in installed_languages if lang.code == "en")

translation = ja.get_translation(en)

text = "こんにちは、元気ですか？"
translated = translation.translate(text)

print(translated)
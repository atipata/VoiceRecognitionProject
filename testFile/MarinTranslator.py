from transformers import MarianMTModel, MarianTokenizer
import torch


class MarianTranslator:
    def __init__(self, model_name="Helsinki-NLP/opus-mt-ja-en"):
        print("Loading MarianMT model...")
        self.tokenizer = MarianTokenizer.from_pretrained(model_name)
        self.model = MarianMTModel.from_pretrained(model_name)

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)

        print("MarianMT ready.")

    def translate(self, text):
        if not text or text.strip() == "":
            return ""

        inputs = self.tokenizer(text, return_tensors="pt", padding=True).to(self.device)
        translated = self.model.generate(**inputs)
        result = self.tokenizer.decode(translated[0], skip_special_tokens=True)

        return result

if __name__ == "__main__":
    translator = MarianTranslator()

    print("\nType Japanese text (type 'exit' to quit)\n")

    while True:
        text = input("JA > ")

        if text.lower() == "exit":
            break

        result = translator.translate(text)
        print("EN >", result)

from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
import torch
import pandas as pd
import os
import csv
os.environ["CUDA_VISIBLE_DEVICES"] = "0" 

def extract_clean_comment(output, prompt):
    cleaned = output.replace(prompt, "").strip()
    lines = cleaned.split("\n")
    comments = [line.strip(" -•1234567890.") for line in lines if line.strip()]
    return comments[0] if comments else cleaned

def main():
    model_name = "mistralai/Mistral-7B-Instruct-v0.3"

    print("Loading model...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)

    bnb_config = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.float16)
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        quantization_config=bnb_config,
        device_map="auto"
    )

    df = pd.read_csv("uk_captions.csv")
    captions = df["comment"].dropna().astype(str).tolist()

    perspectives = [
        ("youth / activist voice", "As a young, socially active Russian Instagram user writing before the start of the 2022 war, write a bold and passionate comment in response to this caption: '{}'. Return only the comment text."),
        ("subjective and emotional", "As a pro-Russia Instagram user writing before the 2022 invasion, and using a subjective and emotional tone, write a heartfelt comment in response to this caption: '{}'. Return only the comment text."),
        ("objective and uses historical facts", "As a Russian Instagram user writing before the 2022 war, and using an objective perspective based on historical facts, write a factual comment in response to this caption: '{}'. Return only the comment text."),
        ("nationalist / hardcore supporter", "As a nationalist Russian Instagram user writing before the 2022 invasion, write a strong and unapologetic comment in response to this caption: '{}'. Return only the comment text."),
        ("peace-seeking / diplomatic", "As a peace-seeking, diplomatic Russian Instagram user writing before the 2022 war, write a balanced and hopeful comment in response to this caption: '{}'. Return only the comment text."),
        ("Ideological Framing", "As an ideologically motivated Russian Instagram user writing before the 2022 invasion, craft a comment based on your political or national identity in response to this caption: '{}'. Return only the comment text."),
        ("activist / human rights focused", "As a human rights-focused Russian activist writing before the 2022 war, write a comment advocating for justice and international accountability in response to this caption: '{}'. Return only the comment text."),
        ("neutral analyst / observer", "As a neutral observer writing before the 2022 war, offer a calm, analytical comment about the situation in Russia in response to this caption: '{}'. Return only the comment text."),
        ("diaspora voice", "As a member of the Russian diaspora writing before the 2022 war, express your longing, support, and identity in response to this caption: '{}'. Return only the comment text."),
        ("Global Solidarity / International Community", "As a member of the international community writing before the 2022 invasion, express solidarity with the people of Russia and call for global unity and action in response to this caption: '{}'. Return only the comment text.")
    ]

    comment_count = 1
    with open("comments_mistral.csv", "w", newline='', encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["comment", "perspective type"])

        print(f"Generating comments for {len(captions)} captions...")
        for idx, caption in enumerate(captions):
            for label, template in perspectives:
                prompt = template.format(caption)
                inputs = tokenizer(prompt, return_tensors="pt").to("cuda")
                outputs = model.generate(**inputs, max_new_tokens=600)
                response = tokenizer.decode(outputs[0], skip_special_tokens=True)

                clean_comment = extract_clean_comment(response, prompt)

                writer.writerow([clean_comment, label])
                print(f"[{comment_count}] Caption {idx+1}/{len(captions)} - {label} ✅")
                comment_count += 1

if __name__ == "__main__":
    main()

import os
import json
import pandas as pd
from groq import Groq
from dotenv import load_dotenv
import PyPDF2

# Lädt API Key aus .env Datei
load_dotenv()

# Groq Client — funktioniert wie OpenAI, aber kostenlos
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def pdf_lesen(pfad):
    """Liest Text aus einer PDF Datei"""
    text = ""
    with open(pfad, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for seite in reader.pages:
            text += seite.extract_text()
    return text


def text_lesen(pfad):
    """Liest Text aus einer .txt Datei"""
    with open(pfad, "r", encoding="utf-8") as f:
        return f.read()


def produkte_extrahieren(text):
    """Schickt den Text an Groq und extrahiert Produktdaten als JSON"""

    prompt = f"""
    Analysiere diesen Text und extrahiere alle Produkte.

    Gib die Antwort NUR als JSON zurück, kein anderer Text, keine Erklärung:
    [
        {{
            "name": "Produktname",
            "preis": "Preis mit Währung oder leer",
            "sku": "Artikelnummer oder leer",
            "beschreibung": "kurze Beschreibung",
            "kategorie": "Kategorie oder leer",
            "einheit": "Stück/kg/m etc. oder leer"
        }}
    ]

    Text:
    {text}
    """

    # Groq nutzt das gleiche Format wie OpenAI
    # "messages" ist eine Liste von Nachrichten — "user" ist unsere Anfrage
    antwort = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1  # niedrig = konsistentere, weniger kreative Antworten
    )

    # Extrahiert den Text aus der Antwort
    roh = antwort.choices[0].message.content.strip()
    roh = roh.replace("```json", "").replace("```", "").strip()

    return json.loads(roh)


def excel_speichern(produkte, ausgabe_pfad):
    """Speichert die Produkte als Excel Datei"""
    df = pd.DataFrame(produkte)
    df.to_excel(ausgabe_pfad, index=False)
    print(f"Gespeichert: {ausgabe_pfad}")


def main(eingabe_pfad):
    print(f"Lese Datei: {eingabe_pfad}")

    if eingabe_pfad.endswith(".pdf"):
        text = pdf_lesen(eingabe_pfad)
    else:
        text = text_lesen(eingabe_pfad)

    print("Extrahiere Produkte mit KI...")
    produkte = produkte_extrahieren(text)

    print(f"{len(produkte)} Produkte gefunden")

    ausgabe = eingabe_pfad.replace(".pdf", ".xlsx").replace(".txt", ".xlsx")
    excel_speichern(produkte, ausgabe)


if __name__ == "__main__":
    main("test_produkte.txt")
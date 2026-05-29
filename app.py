import os
import json
import pandas as pd
from groq import Groq
from dotenv import load_dotenv
import PyPDF2
import streamlit as st
import io

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Titel und Beschreibung der App
st.title("📦 Produktdaten Extraktor")
st.write(
    "Lade eine Produktliste hoch — das Tool extrahiert automatisch alle Daten und gibt dir eine Excel-Datei zurück.")


def pdf_lesen(datei):
    text = ""
    reader = PyPDF2.PdfReader(datei)
    for seite in reader.pages:
        text += seite.extract_text()
    return text


def text_lesen(datei):
    return datei.read().decode("utf-8")


def produkte_extrahieren(text):
    prompt = f"""
    Analysiere diesen Text und extrahiere alle Produkte.
    Gib die Antwort NUR als JSON zurück, kein anderer Text:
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
    antwort = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1
    )
    roh = antwort.choices[0].message.content.strip()
    roh = roh.replace("```json", "").replace("```", "").strip()
    return json.loads(roh)


def excel_erstellen(produkte):
    # Erstellt die Excel-Datei im Arbeitsspeicher — kein Speichern auf der Festplatte nötig
    df = pd.DataFrame(produkte)
    buffer = io.BytesIO()
    df.to_excel(buffer, index=False)
    buffer.seek(0)
    return buffer


# Datei-Upload Widget
datei = st.file_uploader("Datei hochladen (.txt oder .pdf)", type=["txt", "pdf"])

if datei:
    if st.button("Produkte extrahieren"):
        with st.spinner("KI analysiert deine Datei..."):

            # Dateiformat erkennen
            if datei.name.endswith(".pdf"):
                text = pdf_lesen(datei)
            else:
                text = text_lesen(datei)

            produkte = produkte_extrahieren(text)

            # Vorschau in der App anzeigen
            st.success(f"{len(produkte)} Produkte gefunden")
            st.dataframe(pd.DataFrame(produkte))

            # Download Button
            excel = excel_erstellen(produkte)
            st.download_button(
                label="Excel herunterladen",
                data=excel,
                file_name="produkte.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
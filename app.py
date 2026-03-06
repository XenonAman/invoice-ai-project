import os
import pdfplumber
import pandas as pd
from flask import Flask, request, render_template, send_file
from dotenv import load_dotenv
from openai import OpenAI
import json

load_dotenv()

app = Flask(__name__)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def extract_text(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text
    return text


def extract_invoice(text):

    prompt = f"""
            Extract invoice data and return JSON.

            Fields:
            invoice_number
            invoice_date
            vendor_name
            total_amount
            tax_amount

            Invoice text:
            {text}
            """

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt
    )

    return response.output_text


@app.route("/", methods=["GET","POST"])
def index():

    data=None

    if request.method=="POST":

        file=request.files["invoice"]

        text=extract_text(file)

        result=extract_invoice(text)

        data=json.loads(result)

        df=pd.DataFrame([data])
        df.to_excel("invoice.xlsx",index=False)

    return render_template("index.html",data=data)


@app.route("/download")
def download():

    return send_file("invoice.xlsx",as_attachment=True)


if __name__=="__main__":
    app.run(debug=True)
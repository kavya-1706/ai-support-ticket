# AI Support Ticket Assistant

An end-to-end NLP and RAG application that classifies banking customer support tickets into one of 77 categories, analyzes sentiment (positive, negative, or neutral), and assigns a priority level (high, medium, or low).

The application also retrieves relevant information from public SBI Card FAQs and generates a suggested response with a source link. The trained machine learning model is exposed through a Flask REST API, and users can interact with the assistant through a Streamlit interface.

## Features

* Classifies customer support tickets into 77 banking-related categories using the Banking77 dataset.
* Uses TF-IDF for text feature extraction.
* Uses a linear SVM classifier for category classification, achieving approximately 89% accuracy on the Banking77 test set.
* Uses VADER for sentiment analysis and rule-based logic for priority assignment.
* Scrapes questions and answers from selected public SBI Card FAQ pages using Scrapy.
* Uses LangChain and sentence embeddings to retrieve a relevant FAQ.
* Uses a local Ollama model to generate a suggested response based on the retrieved FAQ.
* Displays the retrieved FAQ and its source URL alongside the response.
* Saves high-priority tickets to a local CSV file as a simulated customer service alert queue.
* Provides a Flask REST API and a Streamlit interface.

## Dataset

The classifier uses the Banking77 dataset, which contains customer queries belonging to 77 banking support categories.

The dataset is divided into:

* Training samples: 9,993
* Test samples: 3,076
* Categories: 77

## Machine Learning Approach

### 1. TF-IDF

TF-IDF (Term Frequency-Inverse Document Frequency) converts customer support text into numerical features that can be used by the machine learning model.

### 2. Linear Support Vector Machine

A linear Support Vector Machine is used to classify tickets into the 77 intent categories.

The model achieved approximately 89% accuracy on the Banking77 test dataset. This result measures ticket classification, not RAG retrieval or response quality.

### 3. Sentiment Analysis

VADER (Valence Aware Dictionary and sEntiment Reasoner) is used to classify the sentiment of each ticket as:

* Positive
* Neutral
* Negative

Sentiment is classified using the VADER compound score:

* Scores greater than or equal to `0.05` are classified as positive.
* Scores less than or equal to `-0.05` are classified as negative.
* Scores between `-0.05` and `0.05` are classified as neutral.

### 4. Priority Assignment

Priority is assigned using simple business rules:

* **High:** Queries containing urgent phrases such as `card is lost`, `stolen card`, `fraud`, or `emergency`, regardless of sentiment.
* **Medium:** Negative queries that do not match an urgent phrase.
* **Low:** Queries that do not match an urgent phrase and are classified as positive or neutral.

These rules are phrase-based and may miss urgent messages written in different ways.

## RAG-Based Support Assistant

The application uses Retrieval-Augmented Generation (RAG) to generate suggested responses using public SBI Card FAQs.

### How It Works

1. The Scrapy scraper collects questions and answers from selected SBI Card FAQ pages and saves them to `scraped_faqs.json`.
2. The user submits a query through Streamlit or the Flask API.
3. The classifier predicts the ticket category, while VADER and rule-based logic assign sentiment and priority.
4. LangChain uses sentence embeddings to retrieve the closest FAQ.
5. A local Ollama model generates a suggested response using the retrieved FAQ.
6. The application displays the response, retrieved FAQ and source URL.

The FAQ retriever and the Banking77 classifier operate independently: the predicted category does not determine which FAQ is retrieved.

### Technologies Used

* **Scrapy** — FAQ collection from SBI FAQ page
* **LangChain** — document handling, retrieval and LLM pipeline
* **Sentence Transformers** — text embeddings
* **Ollama and Gemma 3** — local response generation
* **Flask** — REST API
* **Streamlit** — web interface

## Simulated Support Alerts

High-priority queries are saved to a local CSV file as a simulated customer service alert queue.

The CSV is created at:

```text
alert_data/alerts.csv
```

The application does not send actual notifications to a real customer service team. Repeated submissions may create duplicate entries.

## Project Structure

```text
ai-support-ticket/
├── app.py                    # Flask API
├── rag.py                    # FAQ retrieval and response generation
├── scraper.py                # SBI Card FAQ scraper
├── streamlit_app.py          # Streamlit interface
├── alerts.py                 # Simulated alert queue
├── scraped_faqs.json         # Scraped FAQ data
├── requirements.txt
├── Dockerfile
├── compose.yaml
└── models/
    └── ticket_classifier.pkl
```

## Installation

Clone the repository:

```bash
git clone https://github.com/kavya-1706/ai-support-ticket.git
cd ai-support-ticket
```

Install the required Python packages:

```bash
pip install -r requirements.txt
```

Install and start [Ollama](https://ollama.com/download), then download the model:

```bash
ollama pull gemma3:1b
```

## Run Locally-

### Start the Flask API

```bash
python app.py
```

The API will be available at:

```text
http://127.0.0.1:5000
```

### Start the Streamlit Interface

Open a second terminal in the project directory:

```bash
python -m streamlit run streamlit_app.py
```

Open the local URL displayed in the terminal, usually:

```text
http://localhost:8501
```

The first request may take longer while the embedding model loads and the FAQ vector store is created.

## API Usage

### Endpoint: `POST /predict`

Classifies the query and returns the predicted category, sentiment and priority.

#### Example Request

```json
{
  "text": "I haven't received my card yet"
}
```

#### Example Response

```json
{
  "category": "card_arrival",
  "priority": "low",
  "sentiment": "neutral"
}
```

The exact prediction depends on the input and model.

### Endpoint: `POST /assist`

Returns the ticket analysis, generated response, retrieved FAQ, source URL, similarity score and simulated alert status.

#### Example Request

```json
{
  "text": "How do I apply for an SBI credit card online?"
}
```

#### Using cURL on Windows

```bash
curl.exe -X POST http://127.0.0.1:5000/assist -H "Content-Type: application/json" -d "{\"text\":\"How do I apply for an SBI credit card online?\"}"
```

## Updating the FAQ Data

Run the scraper from the project directory:

```bash
python scraper.py
```

The scraper writes to `scraped_faqs.json`. To scrape additional FAQ pages, add their URLs to `start_urls` in `scraper.py`.

Different pages may use different HTML structures. Inspect the output to confirm that questions and answers are paired correctly. Restart Flask after updating the file so the in-memory vector store is rebuilt.

## Docker

The project includes a Docker Compose setup for running Flask and Streamlit in containers while connecting to Ollama running on the host computer.

1. Start Docker Desktop.
2. Start Ollama and ensure `gemma3:1b` is downloaded.
3. From the project directory, run:

```bash
docker compose up --build
```

4. Open:

```text
http://localhost:8501
```

To stop the containers, press **Ctrl + C**, then run:

```bash
docker compose down
```

## Limitations

* This is a prototype and is not affiliated with SBI Card.
* The FAQ collection covers selected pages only, and information may change. Check the linked official source for current information.
* The retriever returns the closest FAQ even if it is not relevant. The model may produce an unsupported answer.
* The Banking77 classifier and VADER can misclassify queries.
* Phrase-based priority rules can miss urgent messages or flag non-urgent ones.
* The alert queue is a local simulation and may contain duplicate entries.
* Use fictional test queries; do not enter card numbers, passwords or other sensitive information.

## Future Improvements

* Evaluate retrieval and generated answers on a labelled set of questions.
* Improve priority detection and reduce false alerts.
* Preserve useful links within scraped FAQ answers.
* Add duplicate handling and alert status management.
* Expand the FAQ collection and compare retrieval methods.
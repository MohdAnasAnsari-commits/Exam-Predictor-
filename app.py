from flask import Flask, request, render_template_string, send_file
import PyPDF2
import nltk
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer

nltk.download('stopwords')

app = Flask(__name__)

# -----------------------------
# Extract text from PDF
# -----------------------------
def extract_text(file):
    reader = PyPDF2.PdfReader(file)
    text = ""

    for page in reader.pages:
        text += page.extract_text()

    return text


# -----------------------------
# Extract important topics
# -----------------------------
def extract_topics(text):

    # Remove numbers (like 2021, 2022, etc.)
    words = text.split()
    cleaned_words = []

    for word in words:
        if not word.isdigit():   # skip pure numbers
            cleaned_words.append(word)

    cleaned_text = " ".join(cleaned_words)

    vectorizer = TfidfVectorizer(
        stop_words='english',
        max_features=10
    )

    X = vectorizer.fit_transform([cleaned_text])
    topics = vectorizer.get_feature_names_out()

    return topics


# Simple summarizer
def summarize(text):

    sentences = text.split(".")
    summary = sentences[:5]

    return ".".join(summary)


# Home Page
@app.route('/')
def home():
    with open("index.html", encoding="utf-8") as f:
        return render_template_string(f.read())

# Serve CSS
@app.route('/style.css')
def style():
    return send_file('style.css', mimetype='text/css')

# Serve JavaScript
@app.route('/script.js')
def script():
    return send_file('script.js', mimetype='application/javascript')


# Process Files
@app.route('/analyze', methods=['POST'])
def analyze():

    syllabus = request.files['syllabus']
    notes_files = request.files.getlist('notes')
    papers_files = request.files.getlist('papers')

    text1 = extract_text(syllabus)

    text2 = ""
    text3 = ""

    # multiple notes PDFs
    for file in notes_files:
        text2 += extract_text(file)

    # multiple previous papers
    for file in papers_files:
        text3 += extract_text(file)

    combined_text = text1 + text2 + text3

    topics = extract_topics(combined_text)
    importance = topic_importance(combined_text, topics)
    questions = generate_questions(topics)
    plan = study_plan(topics)
    sentences = combined_text.split(".")
    topic_definitions = {}

    for topic in topics:
        for sentence in sentences:
            if topic.lower() in sentence.lower() and len(sentence) > 40:
              topic_definitions[topic] = sentence.strip()
              break

    summary = summarize(combined_text)

    with open("result.html", encoding="utf-8") as f:
        return render_template_string(
            f.read(),
            summary=summary,
            topics=topics,
            topic_definitions=topic_definitions,
            importance=importance,
            questions=questions,    
            plan=study_plan(topics)
        )
    

# Calculate Topic Importance
def topic_importance(text, topics):

    words = text.lower().split()
    total = len(words)

    importance = {}

    for topic in topics:
        count = words.count(topic.lower())
        percent = (count / total) * 100
        importance[topic] = round(percent * 50, 2)  # scaled for visibility

    return importance


# Generate Most Probable Questions
def generate_questions(topics):

    questions = []

    for topic in topics:

        questions.append(f"Explain {topic}.")
        questions.append(f"What are the advantages of {topic}?")
        questions.append(f"Describe the working of {topic}.")

    return questions[:6]


# Generate Study Plan
def study_plan(topics):

    plan = []

    day = 1

    for topic in topics:

        plan.append(f"Day {day} → Study {topic}")
        day += 1

    return plan

# Handle /upload (fix for form action)s
@app.route('/upload', methods=['GET','POST'])
def upload():

    if request.method == "POST":
        return analyze()   # call existing analyze function

    return home()  # if someone opens /upload manually

if __name__ == "__main__":
    app.run(debug=True)
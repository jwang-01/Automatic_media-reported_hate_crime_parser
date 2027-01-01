from groq import Groq
import json
from google.cloud import bigquery
from datetime import datetime
from newspaper import Article, Config
import pandas as pd
from news_parser import news_query
from text_parser import text_parser
from api_reader_copy import news_analyzer2
import time

total_articles = {}

main_log = {}

big_evidence = {}

id_log = {}

#while True:
    #day_1 = datetime.now().strftime("%Y-%m-%d")

gdelt_data = news_query('2026-10-01', '2026-10-31')

print("Parsed articles. \n")

text_parsed, missing_articles = text_parser("gdelt_data.json")

print("Parsed text. \n")

total_articles['2026-10'], id_log, evidence_log = news_analyzer2(text_parsed, main_log, big_evidence)

print("Analyzed Texts. Look for all articles in final_analysis.json, ID'd events in tagged_article.json, and evidence supporting ID decisions in ID_evidence.json")

with open("final_analysis.json", "w", encoding="utf-8") as f:
    json.dump(total_articles, f, indent=2, default=str)
    print("Complete analysis. \n")
    #time.sleep(24*3600)

with open("Unclassified_articles.json", "w", encoding="utf-8") as f:
    json.dump(missing_articles, f, indent=2, default=str)
    print("Saved unclassified articles. \n")

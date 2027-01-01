# Automatic_media-reported_hate_crime_parser
A hate crime (as reported by the media) dataset containing anonymized crime summary and source links. This ues newsarticle3k (parses news article text) and NVIDIA API's chatbot to analyze the details within the articles.

Oftentimes, when we look at data, we only see the datapoints but neglect the stories behind them. In Anthony Downs' Issue-Attention Cycle, he details the sociological framework of attention booming then busting due to boredom, all before the issue is ever solved. When we look at the attention on hate crimes, though the event might gain a giant wave of attention early on, it dies down. Eventually, we forget about the event, but the underlying issue of racially motivated violence still exists. Through this dataset and research, I hope to keep these stories and articles always visible so that we never forget the past we need to fix.  

**PLEASE DO NOT PUBLISH THE VICTIM'S OR THE PERPETRATOR'S PERSONAL INFORMATION AND MAKE SURE TO CHECK THE SUMMARY FOR ANY IDENTIFIABLE INFORMATION, ALTHOUGH THE LLM SHOULD HAVE STRIPPED THEM OUT; THEY DESERVE THEIR PEACE AND PRIVACY.**

# Set-Up

For Python code:

1. Use Python 3
2. Set up virtual environment
3. Download the requirements.txt and load up the packages

For SQL Query:
1. You must log into a google.cloud account to run the code
2. Download Google Cloud CLI into your local machine and follow the set-up instructions
3. Download the Google Cloud Code extension in VS Code
4. Run: ```gcloud auth login```
5. Run: ```gcloud auth application-default login```
6. Choose/create your project and now the project should be able to run

GROQ API Setup:
1. Log into NVIDIA API
2. Create a project key for this project
3. Load your project key into your environment using: ``` $env:NVIDIA_API_KEY="API_KEY" ```

# About each file:

- main_parser_code file:

   - **`requirements.txt`**: File of required libraries/modules

   - **`news_parser.py`**: This is the code for making SQL Queries
      - **`gdelt_data.json`**: This is an example of parsed GDELT data on articles related to discrimination and hate crimes from October 16th (Around the day of the Alexandros Paporakis attempted anti-Indian mass shooting)
 
   - **`text_parser.py`**: This is the code that takes the URLS from gdelt_data.json and parses the article text
      - **`articles_extracted.json`**: This is an example of unique articles extracted from lines 147 to 155, inclusive, of gdelt_data.json. I chose those lines specifically because 147-155 contains mentions of the Alexandros Paporakis case.) Only unique titles are kept because the titles of the articles are made into dictionary keys and python only keeps unique keys. 

   - **`api_reader_new.py`**: This is the code that takes the article texts, then runs them through NVIDIA API's nvidia/nemotron-3.5-lightning-30b-a3b chatbot to figure out whether or not the article was talking about a hate crime and why, the race of the perpetrator and victim, the summary of the crime (anonymized), the date of the crime, and the location of the crime. This also contains the code that IDs and categorizes events for deduplication purposes. 

   - **`main.py`**: This is the main file that takes all the news_parser.py, text_parser.py, and api_reader.py modules and combines them into one system. After iterating through the process for one day, the time module is used to force the file to wait for 24 hours before reparsing data for a new day. 
      - **`final_analysis.json`**: This is an example of the final output after the articles from articles_extracted.json is analyzed by the LLM (lines 147-155 only).
 
- archived_code: 
   - **`GDELT_data.py`**: This was the initial code for parsing data from GDELT inspired by the code shown in the GDELT website examples.
 
   - **`sorted_data.py`**: This was the original code that categorized GDELT data based on the people that were associated with each article. However, due to the exponential time complexity, this code was retired as it was inefficient and didn't work well within the context of the project. 
   
   - Themes: 
      - **`LOOKUP-GKGTHEMES.TXT`**: This is the original list of themes from GDELT Global Knowledge Graph (GKG)
      - **`themesss_new.json`**: These are themes that specifically contain ethnicities/race
      - **`theme.txt`**: These are themes that specifically contain words related to crimess/violence


# Limitations

In the **`final_analysis.json`** file, you can see that there are repeated counts of the same event. If not addressed, this will eventually lead to an overestimate of hate crimes. I have coded a tagging system by recursively comparing the current article the parser is one with ones already in the ID log. Thouogh the parser can accurately tell the difference between different events and usually groups the events accurately, it still occasionally misses when two articles detail the same event but include differing details. 

When using the summary, please make sure to check the sources attached to the event as the LLM can hallucinate and make assumptions. **PLEASE DO NOT PUBLISH THE VICTIM'S OR THE PERPETRATOR'S PERSONAL INFORMATION AND MAKE SURE TO CHECK THE SUMMARY FOR ANY IDENTIFIABLE INFORMATION, ALTHOUGH THE LLM SHOULD HAVE STRIPPED THEM OUT; THEY DESERVE THEIR PEACE AND PRIVACY.**

# Library Credits

Credits to: newspaper3k, NVIDIA API, Google Bigquery SQL
